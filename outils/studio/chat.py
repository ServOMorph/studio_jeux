import json
import os
import shutil
import subprocess
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

from stockage import ecrire_json
from taches import Taches

DELAI = 300
PRESENCE = 60
ABANDON = 900


class ReponseEnCours(Exception):
    pass


def commande_claude() -> list[str]:
    return [shutil.which("claude") or "claude", "-p", "--output-format", "json", "--model", "sonnet",
            "--tools", "Read,Glob,Grep", "--strict-mcp-config", "--permission-prompts", "none"]


class Chat:
    def __init__(self, donnees: Path, dossier: Path, commande: list[str] | None = None, delai: float = DELAI):
        self.fichier = Path(donnees) / "chat.json"
        self.dossier = Path(dossier)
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
                m.update(etat="erreur", texte="La session Claude Code n'a pas répondu.")

    def attente(self) -> list[dict]:
        with self.verrou:
            self.vu = time.monotonic()
            messages = self.historique["messages"]
            return [{"id": m["id"], "date": m["date"], "texte": messages[i - 1]["texte"]}
                    for i, m in enumerate(messages)
                    if m.get("etat") == "en_cours" and m.get("via") == "session"]

    def repondre_session(self, identifiant: str, texte: str) -> bool:
        with self.verrou:
            for m in self.historique["messages"]:
                if m.get("id") == identifiant and m.get("etat") == "en_cours" and m.get("via") == "session":
                    self.vu = time.monotonic()
                    m.update(texte=texte, etat="terminee")
                    ecrire_json(self.fichier, self.historique)
                    return True
        return False

    def envoyer(self, message: str) -> str:
        with self.verrou:
            self._abandonner()
            if any(m.get("etat") == "en_cours" for m in self.historique["messages"]):
                raise ReponseEnCours()
            maintenant = datetime.now().isoformat(timespec="seconds")
            identifiant = uuid.uuid4().hex
            self.historique["messages"] += [
                {"role": "user", "date": maintenant, "texte": message},
                {"role": "assistant", "id": identifiant, "date": maintenant, "texte": "", "etat": "en_cours"},
            ]
            session = self._absence() < PRESENCE
            if session:
                self.historique["messages"][-1]["via"] = "session"
            ecrire_json(self.fichier, self.historique)
        if not session:
            threading.Thread(target=self._repondre, args=(identifiant, message), daemon=True).start()
        return identifiant

    def nouvelle(self) -> None:
        with self.verrou:
            self._abandonner()
            if any(m.get("etat") == "en_cours" for m in self.historique["messages"]):
                raise ReponseEnCours()
            if self.historique["messages"] and self.fichier.exists():
                archives = self.fichier.parent / "chat_archives"
                archives.mkdir(parents=True, exist_ok=True)
                os.replace(self.fichier, archives / f"chat_{datetime.now():%Y%m%d_%H%M%S_%f}.json")
            self.historique = {"session_id": None, "messages": []}
            ecrire_json(self.fichier, self.historique)

    def _repondre(self, identifiant: str, message: str) -> None:
        session = self.historique.get("session_id")
        try:
            texte, etat, session = self._appeler(message, session)
        except Exception as erreur:
            texte, etat = f"Réponse impossible : {erreur}", "erreur"
        with self.verrou:
            self.historique["session_id"] = session
            for m in self.historique["messages"]:
                if m.get("id") == identifiant:
                    m.update(texte=texte, etat=etat)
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
