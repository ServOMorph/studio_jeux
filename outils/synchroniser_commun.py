import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "commun" / "godot" / "addons"


def synchroniser(jeu: Path) -> int:
    copies = 0
    for addon in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
        cible = jeu / "addons" / addon.name
        if cible.exists():
            shutil.rmtree(cible)
        shutil.copytree(addon, cible, ignore=shutil.ignore_patterns("*.uid", "__pycache__"))
        copies += 1
        print("copie : " + addon.name + " -> " + str(cible))
    return copies


def main() -> int:
    jeux = [RACINE / "jeux" / nom for nom in sys.argv[1:]] or sorted(p for p in (RACINE / "jeux").iterdir() if (p / "project.godot").exists())
    for jeu in jeux:
        if not (jeu / "project.godot").exists():
            print("projet Godot introuvable : " + str(jeu))
            return 1
        synchroniser(jeu)
    return 0


if __name__ == "__main__":
    sys.exit(main())
