import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def main():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    interpreteur = str(pythonw) if pythonw.exists() else sys.executable
    subprocess.Popen([interpreteur, str(ICI / "playtest_ui.py"), "--lancer", *sys.argv[1:]], cwd=str(ICI))
    print("Fenetre de partie commentee ouverte : le jeu demarre ; cliquer sur le bouton de transcription quand il devient actif.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
