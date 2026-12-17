import sys
from datetime import datetime
from pathlib import Path

from equipe import activites
from stockage import ecrire_json

ETATS = ("en cours", "en attente", "termine")
DONNEES = Path(__file__).resolve().parent / "donnees"


def declarer(agent: str, etat: str, tache: str, donnees: Path = DONNEES) -> None:
    if etat not in ETATS:
        raise ValueError(f"Etat inconnu : {etat} (attendu : {', '.join(ETATS)})")
    valeur = activites(donnees)
    valeur[agent.lower()] = {"tache": tache, "depuis": datetime.now().strftime("%Y-%m-%d %H:%M"), "etat": etat}
    ecrire_json(Path(donnees) / "activite.json", valeur)


def main() -> int:
    if len(sys.argv) != 4:
        print('Usage : python activite.py <agent> <etat> "<tache>"')
        return 2
    try:
        declarer(*sys.argv[1:])
    except ValueError as erreur:
        print(erreur)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
