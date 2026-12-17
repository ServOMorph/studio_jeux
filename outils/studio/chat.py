import json
import os
import shutil
import subprocess
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

from captures import dossier_captures
from stockage import ecrire_json
from taches import Taches

DELAI = 300
PRESENCE = 60
ABANDON = 900
ACCUEIL = {"id": "jeux", "titre": "Jeux"}


class ReponseEnCours(Exception):
    pass


def ecran_de(message: dict) -> dict:
    return message.get("ecran") or ACCUEIL


def commande_claude() -> list[str]:
    return [shutil.which("claude") or "claude", "-p", "--output-format", "json", "--model", "sonnet",
            "--tools", "Read,Glob,Grep", "--strict-mcp-config", "--permission-prompts", "none"]


class Chat:
    def __init__(self, donnees: Path, dossier: Path, commande: list[str] | None = None, delai: float = DELAI):
        self.fichier = Path(donnees) / "chat.json"
        self.dossier = Path(dossier)
        self.captures = dossier_captures(donnees)
        self.commande = commande or commande_claude()
        self.delai = delai
        self.verrou = threading.Lock()
        self.vu = None
        try:
            self.historique = json.loads(self.fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.historique = {"session_id": None, "messages": []}
        for message in self.historique["messages"]:
            if message.get("etat") == "en_cours":
                message.update(etat="erreur", texte="Réponse interrompue par l'arrêt du studio.")

    def lire(self) -> list[dict]:
        with self.verrou:
            return [dict(m) for m in self.historique["messages"]]

    def reponse(self, identifiant: str) -> dict | None:
        return next((m for m in self.lire() if m.get("id") == identifiant), None)

    def _absence(self) -> float:
        return float("inf") if self.vu is None else time.monotonic() - self.vu

    def _abandonner(self) -> None:
        for m in self.historique["messages"]:
            if m.get("etat") == "en_cours" and m.get("via") == "session" and self._absence() > ABANDON:
                m.update(etat="erreur", texte="La session Claude Code n'a pas répondu.", lu=False)

    def attente(self) -> list[dict]:
        with self.verrou:
            self.vu = time.monotonic()
            messages = self.historique["messages"]
            return [{"id": m["id"], "date": m["date"], "texte": messages[i - 1]["texte"], "ecran": ecran_de(m),
                     "captures": [str(self.captures / nom) for nom in messages[i - 1].get("captures", [])]}
                    for i, m in enumerate(messages)
                    if m.get("etat") == "en_cours" and m.get("via") == "session"]

    def repondre_session(self, identifiant: str, texte: str) -> bool:
        with self.verrou:
            for m in self.historique["messages"]:
                if m.get("id") == identifiant and m.get("etat") == "en_cours" and m.get("via") == "session":
                    self.vu = time.monotonic()
                    m.update(texte=texte, etat="terminee", lu=False)
                    ecrire_json(self.fichier, self.historique)
                    return True
        return False

    def _en_cours(self, ecran: str) -> bool:
        return any(m.get("etat") == "en_cours" and ecran_de(m)["id"] == ecran for m in self.historique["messages"])

    def ecrire(self, ecran: dict, texte: str) -> str:
        """Message de la session sans demande en attente."""
        with self.verrou:
            self.vu = time.monotonic()
            identifiant = uuid.uuid4().hex
            self.historique["messages"].append(
                {"role": "assistant", "id": identifiant, "date": datetime.now().isoformat(timespec="seconds"),
                 "texte": texte, "etat": "terminee", "via": "session", "ecran": ecran, "lu": False})
            ecrire_json(self.fichier, self.historique)
        return identifiant

    def marquer_lu(self, ecran: str) -> None:
        with self.verrou:
            nouveaux = [m for m in self.historique["messages"] if m.get("lu") is False and ecran_de(m)["id"] == ecran]
            if nouveaux:
                for m in nouveaux:
                    m["lu"] = True
                ecrire_json(self.fichier, self.historique)

    def envoyer(self, message: str, ecran: dict | None = None, captures: list[str] = ()) -> str:
        with self.verrou:
            self._abandonner()
            cle = (ecran or ACCUEIL)["id"]
            if self._en_cours(cle):
                raise ReponseEnCours()
            maintenant = datetime.now().isoformat(timespec="seconds")
            identifiant = uuid.uuid4().hex
            demande = {"role": "user", "date": maintenant, "texte": message}
            reponse = {"role": "assistant", "id": identifiant, "date": maintenant, "texte": "", "etat": "en_cours"}
            if ecran:
                demande["ecran"] = reponse["ecran"] = ecran
            if captures:
                demande["captures"] = list(captures)
            self.historique["messages"] += [demande, reponse]
            session = self._absence() < PRESENCE
            if session:
                self.historique["messages"][-1]["via"] = "session"
            ecrire_json(self.fichier, self.historique)
        if not session:
            entete = [f"[Écran : {ecran['titre']} ({ecran['id']})]"] if ecran else []
            if captures:
                entete.append(f"[Captures jointes, à lire : {', '.join(str(self.captures / n) for n in captures)}]")
            texte = "\n".join(entete) + "\n\n" + message if entete else message
            threading.Thread(target=self._repondre, args=(identifiant, texte, cle), daemon=True).start()
        return identifiant

    # La session de l'accueil reste sous "session_id" : l'historique deja enregistre la garde.
    def _session(self, ecran: str) -> str | None:
        if ecran == ACCUEIL["id"]:
            return self.historique.get("session_id")
        return self.historique.get("sessions", {}).get(ecran)

    def _noter_session(self, ecran: str, session: str | None) -> None:
        if ecran == ACCUEIL["id"]:
            self.historique["session_id"] = session
        else:
            self.historique.setdefault("sessions", {})[ecran] = session

    def nouvelle(self, ecran: str = ACCUEIL["id"]) -> None:
        with self.verrou:
            self._abandonner()
            if self._en_cours(ecran):
                raise ReponseEnCours()
            anciens = [m for m in self.historique["messages"] if ecran_de(m)["id"] == ecran]
            if anciens:
                archive = self.fichier.parent / "chat_archives" / f"chat_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
                ecrire_json(archive, {"session_id": self._session(ecran), "ecran": ecran, "messages": anciens})
            self.historique["messages"] = [m for m in self.historique["messages"] if ecran_de(m)["id"] != ecran]
            self._noter_session(ecran, None)
            ecrire_json(self.fichier, self.historique)

    def _repondre(self, identifiant: str, message: str, ecran: str) -> None:
        with self.verrou:
            session = self._session(ecran)
        try:
            texte, etat, session = self._appeler(message, session)
        except Exception as erreur:
            texte, etat = f"Réponse impossible : {erreur}", "erreur"
        with self.verrou:
            self._noter_session(ecran, session)
            for m in self.historique["messages"]:
                if m.get("id") == identifiant:
                    m.update(texte=texte, etat=etat, lu=False)
            ecrire_json(self.fichier, self.historique)

    def _appeler(self, message: str, session: str | None):
        commande = self.commande + (["--resume", session] if session else [])
        environnement = {c: v for c, v in os.environ.items() if c != "CLAUDECODE"}
        processus = subprocess.Popen(
            commande, cwd=self.dossier, env=environnement, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
        )
        try:
            sortie, erreurs = processus.communicate(message, timeout=self.delai)
        except subprocess.TimeoutExpired:
            Taches._arreter(processus)
            processus.communicate()
            return "Pas de réponse dans le délai imparti.", "erreur", session
        try:
            resultat = json.loads(sortie)
            if isinstance(resultat, list):
                resultat = next(r for r in reversed(resultat) if r.get("type") == "result")
            texte = str(resultat.get("result") or resultat.get("subtype") or "")
            rate = bool(resultat.get("is_error")) or processus.returncode != 0
            suite = resultat.get("session_id") or session
        except (ValueError, StopIteration, AttributeError):
            texte = (erreurs or sortie).strip()[-2000:] or f"Code de retour {processus.returncode}"
            rate, suite = True, None
        return texte, "erreur" if rate else "terminee", suite
