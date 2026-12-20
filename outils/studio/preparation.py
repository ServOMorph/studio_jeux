"""Preparation du lancement d'un jeu : memoire vive, controles, fenetre sur l'ecran principal."""
import os
import shutil
import threading
import time
from pathlib import Path

RAM_MIN_GO = 2.0
DELAI_FENETRE = 60
PERIODE_FENETRE = 0.5
TAILLE_MIN = (320, 200)
CONSOLES = ("ConsoleWindowClass", "PseudoConsoleWindow", "CASCADIA_HOSTING_WINDOW_CLASS")

if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    class _Memoire(ctypes.Structure):
        _fields_ = [("taille", wintypes.DWORD), ("charge", wintypes.DWORD)] + [
            (nom, ctypes.c_ulonglong) for nom in ("total", "libre", "total_page", "libre_page", "total_virtuel",
                                                  "libre_virtuel", "libre_etendu")]

    _noyau = ctypes.WinDLL("kernel32", use_last_error=True)
    _noyau.OpenProcess.restype = wintypes.HANDLE
    _noyau.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _noyau.CloseHandle.argtypes = [wintypes.HANDLE]
    _noyau.K32EmptyWorkingSet.argtypes = [wintypes.HANDLE]
    _noyau.K32EnumProcesses.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    _ecran = ctypes.WinDLL("user32", use_last_error=True)
    _ecran.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _ecran.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
    _ecran.GetWindow.restype = wintypes.HWND
    _ecran.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _ecran.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
    _ecran.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    _ecran.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    _ecran.SetWindowLongPtrW.restype = ctypes.c_ssize_t
    _ecran.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, wintypes.UINT]
    _ecran.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _ecran.SetForegroundWindow.argtypes = [wintypes.HWND]
    _ecran.IsWindowVisible.argtypes = [wintypes.HWND]
    _ecran.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
    _ecran.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p


def memoire() -> dict | None:
    """Memoire vive totale et libre, en Mio."""
    if os.name != "nt":
        return None
    etat = _Memoire(taille=ctypes.sizeof(_Memoire))
    if not _noyau.GlobalMemoryStatusEx(ctypes.byref(etat)):
        return None
    return {"total": etat.total // 2**20, "libre": etat.libre // 2**20}


def optimiser_ram() -> dict | None:
    """Vide la memoire de travail des processus accessibles ; rend la memoire libre avant et apres, en Mio."""
    avant = memoire()
    if avant is None:
        return None
    identifiants = (wintypes.DWORD * 8192)()
    octets = wintypes.DWORD()
    if not _noyau.K32EnumProcesses(identifiants, ctypes.sizeof(identifiants), ctypes.byref(octets)):
        return None
    moi = os.getpid()
    for identifiant in identifiants[:octets.value // ctypes.sizeof(wintypes.DWORD)]:
        if identifiant in (0, moi):
            continue
        processus = _noyau.OpenProcess(0x1000 | 0x0100, False, identifiant)
        if processus:
            _noyau.K32EmptyWorkingSet(processus)
            _noyau.CloseHandle(processus)
    apres = memoire() or avant
    return {"avant": avant["libre"], "apres": apres["libre"], "liberes": max(0, apres["libre"] - avant["libre"])}


def verifier(projet: dict, libre=memoire) -> list[str]:
    """Ce qui empeche le lancement ; liste vide quand tout est pret."""
    problemes = []
    commande = projet.get("lancer") or []
    dossier = Path(projet.get("dossier", ""))
    if not commande:
        return ["aucune commande de lancement enregistrée"]
    if not dossier.is_dir():
        problemes.append(f"dossier du jeu introuvable ({dossier})")
    elif commande[0] == "python":
        script = next((a for a in commande[1:] if a.endswith(".py")), None)
        if script and not (dossier / script).is_file():
            problemes.append(f"script de lancement introuvable ({script})")
    elif not (Path(commande[0]).is_file() or shutil.which(commande[0])):
        problemes.append(f"programme de lancement introuvable ({commande[0]})")
    minimum = float(projet.get("ram_go", RAM_MIN_GO))
    mesure = libre()
    if mesure is not None and mesure["libre"] < minimum * 1024:
        problemes.append(f"mémoire vive insuffisante ({mesure['libre'] / 1024:.1f} Go libres, {minimum:g} Go demandés)")
    return problemes


def fenetres_de(pids: set[int]) -> list[tuple[int, int]]:
    """Fenetres principales visibles de ces processus : (poignee, surface), la plus grande d'abord."""
    trouvees = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(fenetre, _):
        pid = wintypes.DWORD()
        _ecran.GetWindowThreadProcessId(fenetre, ctypes.byref(pid))
        if pid.value in pids and _ecran.IsWindowVisible(fenetre) and not _ecran.GetWindow(fenetre, 4):
            classe = ctypes.create_unicode_buffer(256)
            _ecran.GetClassNameW(fenetre, classe, 256)
            cadre = wintypes.RECT()
            _ecran.GetWindowRect(fenetre, ctypes.byref(cadre))
            largeur, hauteur = cadre.right - cadre.left, cadre.bottom - cadre.top
            if classe.value not in CONSOLES and largeur >= TAILLE_MIN[0] and hauteur >= TAILLE_MIN[1]:
                trouvees.append((fenetre, largeur * hauteur))
        return True

    _ecran.EnumWindows(visiter, 0)
    return sorted(trouvees, key=lambda f: -f[1])


def cadre_de(fenetre: int) -> tuple[int, int, int, int]:
    cadre = wintypes.RECT()
    _ecran.GetWindowRect(fenetre, ctypes.byref(cadre))
    return cadre.left, cadre.top, cadre.right - cadre.left, cadre.bottom - cadre.top


def plein_ecran_fenetre(fenetre: int, ecran: dict) -> None:
    """Sans bordure, a la taille exacte de l'ecran, au premier plan."""
    voulu = (ecran["x"], ecran["y"], ecran["largeur"], ecran["hauteur"])
    style = _ecran.GetWindowLongPtrW(fenetre, -16)
    sans_bordure = style & ~(0x00C00000 | 0x00040000)
    if cadre_de(fenetre) != voulu or style != sans_bordure:
        _ecran.ShowWindow(fenetre, 9)
        _ecran.SetWindowLongPtrW(fenetre, -16, sans_bordure)
        _ecran.SetWindowPos(fenetre, None, *voulu, 0x0020 | 0x0004 | 0x0040)
    _ecran.SetForegroundWindow(fenetre)


def ecran_principal() -> dict | None:
    from ecrans import moniteurs
    return next((e for e in moniteurs() if e["principal"]), None)


ECRAN_JEUX_X = 1920


def ecran_jeux() -> dict | None:
    """Ecran 3 (coin gauche a x=1920) s'il est branche, sinon l'ecran principal."""
    from ecrans import moniteurs
    liste = moniteurs()
    return next((e for e in liste if e["x"] == ECRAN_JEUX_X and not e["principal"]), None) or \
        next((e for e in liste if e["principal"]), None)


def placer_le_jeu(pids, actif, ecran=None, delai: float = DELAI_FENETRE, periode: float = PERIODE_FENETRE,
                  passes: int = 3) -> bool:
    """Attend la fenetre du jeu puis la met en plein ecran fenetre sur l'ecran principal."""
    if os.name != "nt":
        return False
    _ecran.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
    fin = time.monotonic() + delai
    faites = 0
    while time.monotonic() < fin and actif() and faites < passes:
        candidates = fenetres_de(set(pids()))
        cible = ecran or ecran_jeux()
        if candidates and cible:
            time.sleep(periode * 2)
            plein_ecran_fenetre(candidates[0][0], cible)
            faites += 1
        time.sleep(periode)
    return faites > 0


def placer_en_fond(pids, actif) -> None:
    threading.Thread(target=placer_le_jeu, args=(pids, actif), daemon=True).start()
