import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
JEU = RACINE / "jeux" / "coredive_3d"
GODOT = os.environ.get("GODOT_BIN", "D:/Godot/godot.exe")
CONSOLE = os.environ.get("GODOT_CONSOLE", "D:/Godot/godot_console.exe")
EXE = JEU / "build" / "CoreDive3D.exe"
ROBOT = ["--robot=run_complet", "--sans-sauvegarde", "--dev-infini", "--dev-degats=6", "--mort-forcee", "--vitesse=4", "--limite=1800"]

AIDE = """Usage : python run_coredive.py [commande] [options du jeu]
  (sans commande)   lance le jeu (executable s'il existe, sinon Godot)
  dev               lance le jeu depuis Godot
  tests             tests des regles et de l'interface
  robot [options]   parcours automatique complet sans fenetre (Godot)
  robot-exe         meme parcours rejoue par l'executable
  captures [dossier] une capture par lieu (fenetre visible)
  export            reconstruit build/CoreDive3D.exe
Options du jeu : --lieu=hub|biome1..4|voile|miroir  --vitesse=N  --dev-infini  --dev-degats=N  --sans-sauvegarde
"""


def godot(*arguments: str) -> int:
    return subprocess.call([CONSOLE, "--path", JEU.as_posix(), *arguments])


def main() -> int:
    arguments = sys.argv[1:]
    commande = arguments[0] if arguments and not arguments[0].startswith("--") else ""
    reste = arguments[1:] if commande else arguments
    if commande in ("aide", "help"):
        print(AIDE)
        return 0
    if commande == "tests":
        code = godot("--headless", "--script", "tests/run_tests.gd")
        if (JEU / "tests" / "test_interface.gd").exists():
            code = godot("--headless", "--script", "tests/test_interface.gd") or code
        return code
    if commande == "robot":
        return godot("--headless", "--", *(reste or ROBOT))
    if commande == "robot-exe":
        if not EXE.exists():
            print("Executable absent : python run_coredive.py export")
            return 1
        console = EXE.with_name("CoreDive3D.console.exe")
        binaire = console if console.exists() else EXE
        return subprocess.call([binaire.as_posix(), "--headless", "--", *(reste or ROBOT)])
    if commande == "captures":
        libre = bool(reste) and not reste[0].startswith("--")
        dossier = Path(reste[0]).resolve().as_posix() if libre else (RACINE / "_docs" / "captures_coredive_3d").as_posix()
        reste = reste[1:] if libre else reste
        Path(dossier).mkdir(parents=True, exist_ok=True)
        return subprocess.call([GODOT, "--path", JEU.as_posix(), "--", "--robot=captures", "--sans-sauvegarde", "--capture=" + dossier, *reste])
    if commande == "export":
        (JEU / "build").mkdir(exist_ok=True)
        godot("--headless", "--import")
        return godot("--headless", "--export-release", "Windows Desktop", "build/CoreDive3D.exe")
    if commande == "dev" or (commande == "" and not EXE.exists()):
        return subprocess.call([GODOT, "--path", JEU.as_posix(), "--", *reste])
    if commande == "":
        return subprocess.call([EXE.as_posix(), "--", *reste])
    print(AIDE)
    return 1


if __name__ == "__main__":
    sys.exit(main())
