import ctypes
import json
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

FICHIER = Path(__file__).resolve().parent / "bureau.json"
IGNORES = {"explorer.exe:Program Manager", "textinputhost.exe", "applicationframehost.exe", "systemsettings.exe",
           "shellexperiencehost.exe", "searchhost.exe", "startmenuexperiencehost.exe", "lockapp.exe"}
ATTENTE = 25

user32 = ctypes.WinDLL("user32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi")


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class PLACEMENT(ctypes.Structure):
    _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT), ("showCmd", wintypes.UINT),
                ("ptMinPosition", POINT), ("ptMaxPosition", POINT), ("rcNormalPosition", wintypes.RECT)]


user32.GetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(PLACEMENT)]
user32.SetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(PLACEMENT)]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]


def processus() -> dict[int, dict]:
    script = ("Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath,CommandLine "
              "| ConvertTo-Json -Compress")
    sortie = subprocess.run(["powershell", "-NoProfile", "-Command",
                             "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + script],
                            capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    return {p["ProcessId"]: p for p in json.loads(sortie)}


def fenetres() -> list[dict]:
    trouvees = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(fenetre, _):
        if not user32.IsWindowVisible(fenetre) or user32.GetWindow(fenetre, 4):
            return True
        if user32.GetWindowLongW(fenetre, -20) & 0x80:
            return True
        masquee = wintypes.DWORD()
        dwmapi.DwmGetWindowAttribute(fenetre, 14, ctypes.byref(masquee), ctypes.sizeof(masquee))
        titre = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(fenetre, titre, 512)
        if masquee.value or not titre.value:
            return True
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(fenetre, ctypes.byref(pid))
        placement = PLACEMENT(length=ctypes.sizeof(PLACEMENT))
        user32.GetWindowPlacement(fenetre, ctypes.byref(placement))
        cadre = wintypes.RECT()
        user32.GetWindowRect(fenetre, ctypes.byref(cadre))
        normal = placement.rcNormalPosition
        trouvees.append({"hwnd": fenetre, "pid": pid.value, "titre": titre.value, "etat": placement.showCmd,
                         "normal": [normal.left, normal.top, normal.right, normal.bottom],
                         "cadre": [cadre.left, cadre.top, cadre.right, cadre.bottom]})
        return True

    user32.EnumWindows(visiter, 0)
    return trouvees


def releve() -> list[dict]:
    connus = processus()
    resultat = []
    for f in fenetres():
        p = connus.get(f["pid"], {})
        nom = (p.get("Name") or "").lower()
        if nom in IGNORES or f"{nom}:{f['titre']}" in IGNORES:
            continue
        resultat.append({**f, "programme": nom, "exe": p.get("ExecutablePath") or "",
                         "commande": p.get("CommandLine") or ""})
    return resultat


def enregistrer() -> None:
    lignes = releve()
    for ligne in lignes:
        del ligne["hwnd"], ligne["pid"]
        if "--app=http://127.0.0.1:4100" in ligne["commande"]:
            ligne["lancer"] = f'"{sys.executable}" run_studio.py'
            ligne["dossier"] = str(Path(__file__).resolve().parents[2])
    FICHIER.write_text(json.dumps(lignes, ensure_ascii=False, indent="\t"), encoding="utf-8")
    print(f"{len(lignes)} fenetres enregistrees dans {FICHIER}")
    for ligne in lignes:
        print(f"  {ligne['programme']:<22} {ligne['cadre']} {ligne['titre'][:60]}")


def cle(titre: str) -> str:
    return titre.replace("●", "").replace("*", "").strip().lower()


def chercher(voulue: dict, presentes: list[dict], prises: set[int], souple: bool = False):
    libres = [f for f in presentes if f["hwnd"] not in prises and f["programme"] == voulue["programme"]]
    exactes = [f for f in libres if cle(f["titre"]) == cle(voulue["titre"])]
    if exactes or not souple:
        return (exactes or [None])[0]
    fin = cle(voulue["titre"]).split(" - ", 1)[-1]
    proches = [f for f in libres if cle(f["titre"]).split(" - ", 1)[-1] == fin]
    return (proches or [None])[0]


def placer(fenetre: int, voulue: dict) -> None:
    if voulue["etat"] == 2:
        placement = PLACEMENT(length=ctypes.sizeof(PLACEMENT))
        user32.GetWindowPlacement(fenetre, ctypes.byref(placement))
        placement.rcNormalPosition = wintypes.RECT(*voulue["normal"])
        placement.showCmd = 2
        user32.SetWindowPlacement(fenetre, ctypes.byref(placement))
        return
    gauche, haut, droite, bas = voulue["cadre"]
    user32.ShowWindow(fenetre, 1)
    for _ in range(2):
        user32.SetWindowPos(fenetre, 0, gauche, haut, droite - gauche, bas - haut, 0x0014)
    if voulue["etat"] == 3:
        user32.ShowWindow(fenetre, 3)


def restaurer(lancer: bool = True) -> int:
    if not FICHIER.exists():
        print("Aucun bureau enregistre. Lancer d'abord : python run_bureau.py enregistrer")
        return 1
    voulues = json.loads(FICHIER.read_text(encoding="utf-8"))
    presentes, prises, manquantes = releve(), set(), []
    for souple in (False, True):
        for voulue in voulues if not souple else list(manquantes):
            trouvee = chercher(voulue, presentes, prises, souple)
            if trouvee:
                prises.add(trouvee["hwnd"])
                placer(trouvee["hwnd"], voulue)
                if souple:
                    manquantes.remove(voulue)
            elif not souple:
                manquantes.append(voulue)
    lancees = set()
    for voulue in manquantes if lancer else []:
        commande = voulue.get("lancer") or voulue["commande"]
        if commande and commande not in lancees:
            lancees.add(commande)
            try:
                subprocess.Popen(commande, cwd=voulue.get("dossier") or None)
            except OSError as erreur:
                print(f"Lancement impossible : {voulue['titre']} ({erreur})")
    fin = time.time() + (ATTENTE if lancees else 0)
    while manquantes and time.time() < fin:
        time.sleep(1)
        presentes = releve()
        for voulue in list(manquantes):
            trouvee = chercher(voulue, presentes, prises) or (
                chercher(voulue, presentes, prises, True) if time.time() > fin - ATTENTE / 2 else None)
            if trouvee:
                prises.add(trouvee["hwnd"])
                placer(trouvee["hwnd"], voulue)
                manquantes.remove(voulue)
    print(f"{len(voulues) - len(manquantes)} fenetres placees sur {len(voulues)}")
    for voulue in manquantes:
        print(f"  non retrouvee : {voulue['programme']} - {voulue['titre'][:70]}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    action = sys.argv[1] if len(sys.argv) > 1 else "restaurer"
    if action == "enregistrer":
        enregistrer()
    elif action == "voir":
        for f in releve():
            print(f"{f['programme']:<22} etat={f['etat']} {f['cadre']} {f['titre'][:70]}")
    elif action in ("restaurer", "placer"):
        sys.exit(restaurer(lancer=action == "restaurer"))
    else:
        sys.exit("usage : bureau.py enregistrer | restaurer | placer | voir")
