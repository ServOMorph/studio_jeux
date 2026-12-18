import os
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path

from groupe import Groupe

FIN_SORTIE = 8000
DELAI_TESTS = 900


class TacheEnCours(Exception):
    pass


class Taches:
    def __init__(self, dossier_sorties: Path | None = None):
        self.dossier = Path(dossier_sorties or Path(tempfile.gettempdir()) / "studio_jeux_taches")
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.taches: dict[str, dict] = {}
        self.verrou = threading.Lock()
        self.dernieres: dict[tuple[str, str], str] = {}
        self.apres_lancer = None

    def demarrer(self, projet_id: str, action: str, commande: list[str], cwd: str) -> str:
        with self.verrou:
            precedente = self.taches.get(self.dernieres.get((projet_id, action)))
            if precedente and self._active(precedente):
                raise TacheEnCours()
            identifiant = uuid.uuid4().hex
            fichier = self.dossier / f"{identifiant}.log"
            arguments = [sys.executable if a == "python" else a for a in commande]
            with fichier.open("wb") as sortie:
                processus = subprocess.Popen(
                    arguments, cwd=cwd, stdin=subprocess.DEVNULL, stdout=sortie, stderr=subprocess.STDOUT,
                    env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"},
                )
            self.taches[identifiant] = {
                "projet": projet_id, "action": action, "processus": processus,
                "groupe": Groupe(processus) if action == "lancer" else None,
                "fichier": fichier, "debut": time.monotonic(), "expiree": False,
            }
            self.dernieres[(projet_id, action)] = identifiant
        if action == "lancer" and self.apres_lancer:
            self.apres_lancer(identifiant)
        return identifiant

    def pids(self, identifiant: str) -> list[int]:
        tache = self.taches.get(identifiant)
        return tache["groupe"].pids() if tache and tache["groupe"] else []

    def active(self, identifiant: str) -> bool:
        tache = self.taches.get(identifiant)
        return bool(tache) and self._active(tache)

    @staticmethod
    def _active(tache: dict) -> bool:
        if tache["groupe"]:
            return tache["groupe"].actif()
        return tache["processus"].poll() is None

    def recentes(self) -> list[dict]:
        with self.verrou:
            identifiants = list(self.dernieres.values())
        return [self.etat(i) for i in identifiants]

    def etat(self, identifiant: str) -> dict | None:
        tache = self.taches.get(identifiant)
        if tache is None:
            return None
        processus = tache["processus"]
        code = processus.poll()
        if code is None and tache["action"] == "tester" and time.monotonic() - tache["debut"] > DELAI_TESTS:
            self._arreter(processus)
            tache["expiree"] = True
            code = processus.poll()
        active = self._active(tache)
        if not active:
            code = processus.poll()
        with tache["fichier"].open("rb") as f:
            f.seek(0, os.SEEK_END)
            taille = f.tell()
            f.seek(max(0, taille - FIN_SORTIE))
            sortie = f.read().decode("utf-8", errors="replace")
        return {
            "id": identifiant, "projet": tache["projet"], "action": tache["action"],
            "etat": "en_cours" if active else "terminee",
            "code_retour": None if active else code, "sortie": sortie,
            "tronquee": taille > FIN_SORTIE, "expiree": tache["expiree"],
        }

    @staticmethod
    def _arreter(processus: subprocess.Popen) -> None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(processus.pid), "/T", "/F"], capture_output=True, check=False)
        else:
            processus.kill()
        processus.wait(timeout=10)
