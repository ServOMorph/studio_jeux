import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SERVEUR = RACINE / "outils" / "studio" / "serveur.py"
ADRESSE = "http://127.0.0.1:4100"
TITRE = "C-Studio"
VERROU = "Local\\CStudioLanceur"
DEJA_PRIS = 183
DONNEES = SERVEUR.parent / "donnees"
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


def premier_lanceur() -> bool:
    """Le verrou nomme est rendu par Windows a la fin du processus."""
    if os.name != "nt":
        return True
    import ctypes

    noyau = ctypes.WinDLL("kernel32", use_last_error=True)
    noyau.CreateMutexW(None, False, VERROU)
    return ctypes.get_last_error() != DEJA_PRIS


def fenetres() -> set[int]:
    if os.name != "nt":
        return set()
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    trouvees = set()

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(fenetre, _):
        if user32.IsWindowVisible(fenetre):
            titre = ctypes.create_unicode_buffer(256)
            classe = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(fenetre, titre, 256)
            user32.GetClassNameW(fenetre, classe, 256)
            if titre.value == TITRE and classe.value.startswith("Chrome_WidgetWin"):
                trouvees.add(fenetre)
        return True

    user32.EnumWindows(visiter, 0)
    return trouvees


def montrer(fenetre: int) -> None:
    import ctypes

    user32 = ctypes.windll.user32
    if user32.IsIconic(fenetre):
        user32.ShowWindow(fenetre, 9)
    user32.SetForegroundWindow(fenetre)


def agrandir_fenetre(deja_la: set[int]) -> bool:
    """Agit sur la seule fenetre apparue depuis le lancement du navigateur."""
    if os.name != "nt":
        return False
    import ctypes

    user32 = ctypes.windll.user32
    for _ in range(40):
        nouvelles = fenetres() - deja_la
        if nouvelles:
            break
        time.sleep(0.25)
    for fenetre in nouvelles:
        replacer(fenetre)
    return bool(nouvelles)


def replacer(fenetre: int) -> None:
    """Sur le dernier ecran choisi dans l'application ; debranche ou jamais choisi : l'ecran principal."""
    sys.path.insert(0, str(SERVEUR.parent))
    import ecrans

    ecran = ecrans.memorise(DONNEES, ecrans.lister())
    if ecran:
        ecrans.placer(fenetre, ecran)


def main() -> int:
    premier = premier_lanceur()
    ouvertes = fenetres()
    if ouvertes or not premier:
        for _ in range(40):
            if ouvertes:
                break
            time.sleep(0.25)
            ouvertes = fenetres()
        for fenetre in ouvertes:
            montrer(fenetre)
        print("Le studio est deja ouvert.")
        return 0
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
    deja_la = fenetres()
    fenetre = subprocess.Popen([
        str(navigateur),
        "--app=" + ADRESSE,
        "--user-data-dir=" + str(PROFIL),
        "--window-position=0,0",
        "--no-first-run",
    ])
    agrandir_fenetre(deja_la)
    fenetre.wait()
    if serveur is not None:
        serveur.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
