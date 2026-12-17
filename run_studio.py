import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SERVEUR = RACINE / "outils" / "studio" / "serveur.py"
ADRESSE = "http://127.0.0.1:4100"
TITRE = "Studio Jeux"
NAVIGATEURS = [
    Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
    Path(os.environ.get("ProgramFiles", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
    Path(os.environ.get("ProgramFiles", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
]
PROFIL = Path(os.environ.get("LOCALAPPDATA", str(RACINE))) / "StudioJeux" / "profil_fenetre"


def repond() -> bool:
    try:
        with urllib.request.urlopen(ADRESSE + "/api/projets", timeout=2) as reponse:
            return reponse.status == 200
    except OSError:
        return False


def agrandir_fenetre() -> bool:
    if os.name != "nt":
        return False
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    trouvees = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(fenetre, _):
        if user32.IsWindowVisible(fenetre):
            titre = ctypes.create_unicode_buffer(256)
            classe = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(fenetre, titre, 256)
            user32.GetClassNameW(fenetre, classe, 256)
            if titre.value == TITRE and classe.value.startswith("Chrome_WidgetWin"):
                trouvees.append(fenetre)
        return True

    for _ in range(40):
        user32.EnumWindows(visiter, 0)
        if trouvees:
            break
        time.sleep(0.25)
    for fenetre in trouvees:
        user32.SetWindowPos(fenetre, 0, 0, 0, 1280, 800, 0x0004)
        user32.ShowWindow(fenetre, 3)
    return bool(trouvees)


def main() -> int:
    serveur = None
    if not repond():
        serveur = subprocess.Popen([sys.executable, str(SERVEUR)], cwd=str(SERVEUR.parent))
        for _ in range(40):
            if repond():
                break
            if serveur.poll() is not None:
                print("Le serveur du studio s'est arrete au demarrage.")
                return 1
            time.sleep(0.5)
        else:
            print("Le serveur du studio ne repond pas sur " + ADRESSE)
            serveur.terminate()
            return 1
    navigateur = next((n for n in NAVIGATEURS if n.exists()), None)
    if navigateur is None:
        print("Aucun navigateur trouve. Ouvrir " + ADRESSE)
        return serveur.wait() if serveur else 0
    PROFIL.mkdir(parents=True, exist_ok=True)
    fenetre = subprocess.Popen([
        str(navigateur),
        "--app=" + ADRESSE,
        "--user-data-dir=" + str(PROFIL),
        "--window-position=0,0",
        "--no-first-run",
    ])
    agrandir_fenetre()
    fenetre.wait()
    if serveur is not None:
        serveur.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
