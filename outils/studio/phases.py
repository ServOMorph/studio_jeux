import json
from pathlib import Path

FICHIER = Path(__file__).resolve().parent / "phases.json"
A_DEFINIR = "à définir"


def charger(fichier: Path = FICHIER) -> dict:
    return json.loads(Path(fichier).read_text(encoding="utf-8"))


def modes_projet(projet: dict, donnees: dict | None = None) -> list[dict]:
    donnees = donnees or charger()
    declares = projet.get("modes") or {}
    return [{"id": m["id"], "nom": m["nom"], "valeur": str(declares.get(m["id"]) or A_DEFINIR)}
            for m in donnees["modes"]]
