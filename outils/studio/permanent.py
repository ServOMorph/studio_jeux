"""Processus Claude garde ouvert, un par conversation, echange en stream-json."""
import collections
import json
import os
import queue
import subprocess
import threading
import time

from groupe import Groupe
from taches import Taches

INACTIVITE = 600
VIVANTES = 3
USAGE = {"entree": "input_tokens", "cache_cree": "cache_creation_input_tokens",
         "cache_lu": "cache_read_input_tokens", "sortie": "output_tokens"}


class ProcessusMort(Exception):
    pass


class DelaiDepasse(Exception):
    pass


class Conversation:
    def __init__(self, commande: list[str], dossier, session: str | None):
        environnement = {c: v for c, v in os.environ.items() if c != "CLAUDECODE"}
        self.session = session
        self.processus = subprocess.Popen(
            commande + (["--resume", session] if session else []), cwd=dossier, env=environnement,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace",
        )
        self.groupe = Groupe(self.processus, tuer=True)
        self.evenements: queue.Queue = queue.Queue()
        self.erreurs = collections.deque(maxlen=20)
        self.occupee = False
        self.usee = time.monotonic()
        threading.Thread(target=self._lire, daemon=True).start()
        self.lecteur_erreurs = threading.Thread(target=self._lire_erreurs, daemon=True)
        self.lecteur_erreurs.start()

    def _lire(self) -> None:
        for ligne in self.processus.stdout:
            try:
                evenement = json.loads(ligne)
            except ValueError:
                continue
            if isinstance(evenement, dict):
                self.evenements.put(evenement)
        self.evenements.put(None)

    def _lire_erreurs(self) -> None:
        for ligne in self.processus.stderr:
            self.erreurs.append(ligne)

    def vivante(self) -> bool:
        return self.processus.poll() is None

    def demander(self, texte: str, delai: float, suivi) -> dict:
        debut = time.monotonic()
        premier, parties = None, []
        try:
            entree = {"type": "user", "message": {"role": "user", "content": texte}}
            self.processus.stdin.write(json.dumps(entree, ensure_ascii=False) + "\n")
            self.processus.stdin.flush()
        except (OSError, ValueError):
            raise ProcessusMort()
        while True:
            try:
                evenement = self.evenements.get(timeout=max(0.01, debut + delai - time.monotonic()))
            except queue.Empty:
                raise DelaiDepasse()
            if evenement is None:
                raise ProcessusMort()
            self.session = evenement.get("session_id") or self.session
            if evenement.get("type") == "stream_event":
                flux = evenement.get("event", {})
                if flux.get("type") == "content_block_start" and flux.get("content_block", {}).get("type") == "text" and parties:
                    parties.append("\n\n")
                morceau = flux.get("delta", {}).get("text") if flux.get("type") == "content_block_delta" else None
                if morceau:
                    if premier is None:
                        premier = time.monotonic() - debut
                    parties.append(morceau)
                    suivi("".join(parties))
            elif evenement.get("type") == "result":
                usage = evenement.get("usage") or {}
                duree = time.monotonic() - debut
                return {
                    "texte": "".join(parties).strip() or str(evenement.get("result") or evenement.get("subtype") or ""),
                    "rate": bool(evenement.get("is_error")),
                    "mesure": {"premier_mot": None if premier is None else round(premier, 2), "duree": round(duree, 2),
                               **{cle: usage.get(nom) for cle, nom in USAGE.items()}},
                }

    def derniere_erreur(self) -> str:
        self.lecteur_erreurs.join(timeout=2)
        return "".join(self.erreurs).strip()[-2000:] or f"Code de retour {self.processus.poll()}"

    def arreter(self) -> None:
        try:
            self.processus.stdin.close()
            self.processus.wait(timeout=3)
        except (OSError, subprocess.TimeoutExpired):
            Taches._arreter(self.processus)
        self.groupe.fermer()


class Permanents:
    def __init__(self, commande: list[str], dossier, delai: float,
                 inactivite: float = INACTIVITE, maximum: int = VIVANTES):
        self.commande, self.dossier, self.delai = commande, dossier, delai
        self.inactivite, self.maximum = inactivite, maximum
        self.vivantes: dict[str, Conversation] = {}
        self.place = threading.Condition()
        self.veille = None
        self.ferme = False

    def _obtenir(self, cle: str, session: str | None) -> Conversation:
        arretees = []
        with self.place:
            conversation = self.vivantes.get(cle)
            if conversation and not conversation.vivante():
                arretees.append(self.vivantes.pop(cle))
                session, conversation = conversation.session, None
            while conversation is None and len(self.vivantes) >= self.maximum:
                libres = [(c.usee, k) for k, c in self.vivantes.items() if not c.occupee]
                if libres:
                    arretees.append(self.vivantes.pop(min(libres)[1]))
                else:
                    self.place.wait()
            if self.ferme:
                raise ProcessusMort()
            if conversation is None:
                conversation = self.vivantes[cle] = Conversation(self.commande, self.dossier, session)
            conversation.occupee = True
            if self.veille is None:
                self.veille = threading.Thread(target=self._veiller, daemon=True)
                self.veille.start()
        for ancienne in arretees:
            ancienne.arreter()
        return conversation

    def _veiller(self) -> None:
        while not self.ferme:
            time.sleep(min(30, self.inactivite / 4))
            with self.place:
                limite = time.monotonic() - self.inactivite
                expirees = [k for k, c in self.vivantes.items() if not c.occupee and c.usee < limite]
                anciennes = [self.vivantes.pop(k) for k in expirees]
                self.place.notify_all()
            for conversation in anciennes:
                conversation.arreter()

    def demander(self, cle: str, texte: str, session: str | None, suivi) -> tuple[str, bool, str | None, dict]:
        """Relance avec --resume un processus mort, puis sans reprise si la session est perdue."""
        erreur = ""
        for essai in range(3):
            conversation = self._obtenir(cle, session if essai < 2 else None)
            try:
                resultat = conversation.demander(texte, self.delai, suivi)
                return resultat["texte"], resultat["rate"], conversation.session, resultat["mesure"]
            except DelaiDepasse:
                self.fermer(cle)
                return "Pas de réponse dans le délai imparti.", True, conversation.session, {}
            except ProcessusMort:
                erreur = conversation.derniere_erreur()
                session = conversation.session
                self.fermer(cle)
                if self.ferme:
                    break
            finally:
                with self.place:
                    conversation.occupee = False
                    conversation.usee = time.monotonic()
                    self.place.notify_all()
        return f"Réponse impossible : {erreur}", True, None, {}

    def fermer(self, cle: str) -> None:
        with self.place:
            conversation = self.vivantes.pop(cle, None)
            self.place.notify_all()
        if conversation:
            conversation.arreter()

    def arreter(self) -> None:
        with self.place:
            self.ferme = True
            anciennes = list(self.vivantes.values())
            self.vivantes.clear()
            self.place.notify_all()
        for conversation in anciennes:
            conversation.arreter()
