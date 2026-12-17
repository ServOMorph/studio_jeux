"""Demandes relayees par le Claude rapide : file persistante et rangement dans la roadmap."""
import json
import os
import re
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

from stockage import ecrire_json

URGENT = re.compile(r"\burgen(?:t|te|ts|tes|ce|ces)\b", re.IGNORECASE)
SECTION = "## Boîte d'entrée"
LARGEUR = 300
_ROADMAP = threading.Lock()


def urgente(texte: str) -> bool:
    return bool(URGENT.search(texte))


def ligne_boite(titre_ecran: str, texte: str, jour: str | None = None) -> str:
    propre = " ".join(texte.split()) or "(capture seule)"
    if len(propre) > LARGEUR:
        propre = propre[:LARGEUR - 3] + "..."
    jour = jour or datetime.now().strftime("%Y-%m-%d")
    return f"- {jour} · moi (chat, écran {' '.join(titre_ecran.split())}) · {propre} · à trier"


def inserer(contenu: str, ligne: str) -> str | None:
    """La ligne a la fin de la section « Boîte d'entrée », rien d'autre ne change ; None sans la section."""
    lignes = contenu.splitlines(keepends=True)
    debut = next((i for i, x in enumerate(lignes) if x.strip() == SECTION), None)
    if debut is None:
        return None
    fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].startswith("## ")), len(lignes))
    while fin > debut + 1 and not lignes[fin - 1].strip():
        fin -= 1
    saut = "\r\n" if "\r\n" in contenu else "\n"
    if not lignes[fin - 1].endswith(("\r", "\n")):
        lignes[fin - 1] += saut
    lignes.insert(fin, ligne + saut)
    return "".join(lignes)


def ranger(roadmap: Path, ligne: str) -> bool:
    """Ecriture atomique ; le fichier est relu juste avant, et encore s'il a change entre-temps."""
    with _ROADMAP:
        for _ in range(5):
            temporaire = None
            try:
                avant = roadmap.stat().st_mtime_ns
                nouveau = inserer(roadmap.read_bytes().decode("utf-8"), ligne)
                if nouveau is None:
                    return False
                descripteur, temporaire = tempfile.mkstemp(dir=roadmap.parent, prefix=roadmap.name, suffix=".tmp")
                with os.fdopen(descripteur, "wb") as f:
                    f.write(nouveau.encode("utf-8"))
                if roadmap.stat().st_mtime_ns == avant:
                    os.replace(temporaire, roadmap)
                    return True
            except (OSError, UnicodeDecodeError):
                time.sleep(0.1)
            finally:
                if temporaire and os.path.exists(temporaire):
                    os.remove(temporaire)
    return False


class Demandes:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "demandes.json"
        self.verrou = threading.Lock()

    def _lire(self) -> list[dict]:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        return [d for d in valeur if isinstance(d, dict) and d.get("id")] if isinstance(valeur, list) else []

    def ajouter(self, demande: dict) -> None:
        with self.verrou:
            ecrire_json(self.fichier, self._lire() + [demande])

    def toutes(self) -> list[dict]:
        with self.verrou:
            return self._lire()

    def en_attente(self) -> list[dict]:
        with self.verrou:
            return [d for d in self._lire() if not d.get("repondue")]

    def a_remettre(self) -> list[dict]:
        """Urgentes, et celles qui n'ont pas pu etre rangees dans la roadmap."""
        return [d for d in self.en_attente() if not d.get("rangee")]

    def clore(self, identifiant: str) -> dict | None:
        with self.verrou:
            demandes = self._lire()
            for d in demandes:
                if d["id"] == identifiant and not d.get("repondue"):
                    d["repondue"] = datetime.now().isoformat(timespec="seconds")
                    ecrire_json(self.fichier, demandes)
                    return d
        return None
