import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
JEU = RACINE / "jeux" / "duel_clairiere"
GODOT = os.environ.get("GODOT_BIN", "D:/Godot/godot.exe")
CONSOLE = os.environ.get("GODOT_CONSOLE", "D:/Godot/godot_console.exe")
EXE = JEU / "build" / "DuelClairiere.exe"

AIDE = """Usage : python run.py [commande] [options du jeu]
  (sans commande)   lance le jeu (executable s'il existe, sinon Godot)
  dev               lance le jeu depuis Godot
  tests             tests unitaires des regles
  reseau [v] [a] [b] duel automatique hote + client sur cette machine
  export            reconstruit build/DuelClairiere.exe
  commun            recopie les addons communs dans les jeux
Options du jeu : --heberger  --rejoindre=IP  --perso=erika|paladin|maria|warrok|akai  --playtest
"""


def main() -> int:
    arguments = sys.argv[1:]
    commande = arguments[0] if arguments and not arguments[0].startswith("--") else ""
    reste = arguments[1:] if commande else arguments
    chemin = JEU.as_posix()
    if commande in ("aide", "help"):
        print(AIDE)
        return 0
    if commande == "tests":
        return subprocess.call([CONSOLE, "--headless", "--path", chemin, "--script", "tests/run_tests.gd"])
    if commande == "reseau":
        return subprocess.call([sys.executable, (JEU / "tools" / "test_reseau.py").as_posix()] + reste)
    if commande == "commun":
        return subprocess.call([sys.executable, (RACINE / "outils" / "synchroniser_commun.py").as_posix()] + reste)
    if commande == "export":
        (JEU / "build").mkdir(exist_ok=True)
        subprocess.call([CONSOLE, "--headless", "--path", chemin, "--import"])
        return subprocess.call([CONSOLE, "--headless", "--path", chemin, "--export-release", "Windows Desktop", "build/DuelClairiere.exe"])
    if commande == "dev" or not EXE.exists():
        return subprocess.call([GODOT, "--path", chemin, "--"] + reste)
    if commande == "":
        return subprocess.call([EXE.as_posix(), "--"] + reste)
    print(AIDE)
    return 1


if __name__ == "__main__":
    sys.exit(main())
