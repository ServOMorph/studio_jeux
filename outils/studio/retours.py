import json
import os
import shutil
import threading
import time
from datetime import datetime
from pathlib import Path

from stockage import ecrire_json

STATUTS = {"new": "nouveau", "in_analysis": "en analyse", "waiting_validation": "à valider",
           "resolved": "résolu", "blocked": "bloqué"}
LONGUEUR_TITRE = 64


class FichierIllisible(Exception):
    pass


class RetourInconnu(Exception):
    pass


class Retours:
    def __init__(self, donnees: Path):
        self.donnees = Path(donnees)
        self.sauvegardes: set[Path] = set()
        self.verrou = threading.Lock()

    def chemin(self, projet: dict) -> Path:
        externe = projet.get("retours")
        if externe:
            return Path(os.path.expandvars(externe))
        return self.donnees / "retours" / f"{projet['id']}.json"

    @staticmethod
    def _charger(chemin: Path) -> list:
        if not chemin.exists():
            return []
        try:
            notes = json.loads(chemin.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as erreur:
            raise FichierIllisible(str(chemin)) from erreur
        if not isinstance(notes, list):
            raise FichierIllisible(str(chemin))
        return notes

    def lister(self, projet: dict) -> list[dict]:
        resultat = []
        for index, note in enumerate(self._charger(self.chemin(projet))):
            if not isinstance(note, dict):
                continue
            contenu = str(note.get("content", "")).strip()
            if not contenu:
                continue
            statut = note.get("status") if note.get("status") in STATUTS else "new"
            messages = note.get("messages") if isinstance(note.get("messages"), list) else []
            resultat.append({
                "id": str(note.get("id") or f"ancien_{index}"),
                "titre": str(note.get("title") or contenu[:LONGUEUR_TITRE]),
                "texte": contenu,
                "date": str(note.get("created_at", "")),
                "statut": STATUTS[statut],
                "statut_code": statut,
                "reponses": [{"role": str(m.get("role", "")), "date": str(m.get("created_at", "")),
                              "texte": str(m.get("content", ""))} for m in messages[1:] if isinstance(m, dict)],
            })
        return resultat

    def ajouter(self, projet: dict, titre: str, texte: str) -> str:
        texte = texte.strip()
        titre = titre.strip() or texte
        with self.verrou:
            chemin = self.chemin(projet)
            notes = self._charger(chemin)
            self._sauvegarder(projet, chemin)
            maintenant = datetime.now().isoformat(timespec="seconds")
            existants = {n.get("id") for n in notes if isinstance(n, dict)}
            numero = len(notes)
            while (identifiant := f"retour_{int(time.time())}_{numero}") in existants:
                numero += 1
            notes.append({
                "id": identifiant, "created_at": maintenant, "content": texte,
                "title": titre[:LONGUEUR_TITRE], "status": "new",
                "messages": [{"role": "user", "created_at": maintenant, "content": texte}],
            })
            ecrire_json(chemin, notes)
            return identifiant

    def changer_statut(self, projet: dict, identifiant: str, statut: str) -> None:
        self._modifier(projet, identifiant, lambda note: note.update(status=statut))

    def repondre(self, projet: dict, identifiant: str, texte: str) -> None:
        def ajouter_message(note: dict) -> None:
            if not isinstance(note.get("messages"), list) or not note["messages"]:
                note["messages"] = [{"role": "user", "created_at": note.get("created_at", ""),
                                     "content": str(note.get("content", "")).strip()}]
            note["messages"].append({"role": "user", "created_at": datetime.now().isoformat(timespec="seconds"),
                                     "content": texte.strip()})
        self._modifier(projet, identifiant, ajouter_message)

    def _modifier(self, projet: dict, identifiant: str, changement) -> None:
        with self.verrou:
            chemin = self.chemin(projet)
            notes = self._charger(chemin)
            for index, note in enumerate(notes):
                if isinstance(note, dict) and str(note.get("id") or f"ancien_{index}") == identifiant:
                    self._sauvegarder(projet, chemin)
                    changement(note)
                    ecrire_json(chemin, notes)
                    return
            raise RetourInconnu(identifiant)

    def _sauvegarder(self, projet: dict, chemin: Path) -> None:
        if not projet.get("retours") or chemin in self.sauvegardes:
            return
        if chemin.exists():
            dossier = self.donnees / "sauvegardes"
            dossier.mkdir(parents=True, exist_ok=True)
            horodatage = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            shutil.copy2(chemin, dossier / f"{projet['id']}_retours_{horodatage}.json")
        self.sauvegardes.add(chemin)
