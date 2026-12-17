import ctypes
import math
import struct
import sys
import tempfile
import tkinter as tk
import wave
from ctypes import wintypes
from pathlib import Path

FOND, OR, ROUGE, BLANC = "#0b1026", "#ffc531", "#ff2b3a", "#ffffff"

STYLE = {
    "fond": "#011a37",
    "texte": "#fadba4",
    "accent": "#f8b521",
    "police": "Georgia",
    "filet": 3,
    "marge": 28,
    "rayon": 18,
}


class INFO(ctypes.Structure):
    _fields_ = [("taille", wintypes.DWORD), ("ecran", wintypes.RECT), ("travail", wintypes.RECT), ("drapeaux", wintypes.DWORD)]


def _zone_ecran(ecran) -> tuple[int, int, int, int]:
    user32 = ctypes.windll.user32
    info = INFO(taille=ctypes.sizeof(INFO))
    user32.GetMonitorInfoW(wintypes.HANDLE(ecran), ctypes.byref(info))
    z = info.travail
    return z.left, z.top, z.right - z.left, z.bottom - z.top


def zone_active() -> tuple[int, int, int, int]:
    """Rectangle de la fenêtre au premier plan, ramené à son écran ; écran principal par défaut."""
    user32 = ctypes.windll.user32
    fenetre = user32.GetForegroundWindow()
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    ecran = user32.MonitorFromWindow(wintypes.HWND(fenetre), 1)
    z = _zone_ecran(ecran)
    cadre = wintypes.RECT()
    if fenetre and user32.GetWindowRect(wintypes.HWND(fenetre), ctypes.byref(cadre)):
        gauche, haut = max(cadre.left, z[0]), max(cadre.top, z[1])
        droite, bas = min(cadre.right, z[0] + z[2]), min(cadre.bottom, z[1] + z[3])
        if droite - gauche >= 500 and bas - haut >= 300:
            return gauche, haut, droite - gauche, bas - haut
    return z


def zone_principale() -> tuple[int, int, int, int]:
    """Rectangle de travail du moniteur principal."""
    user32 = ctypes.windll.user32
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    ecran = user32.MonitorFromWindow(wintypes.HWND(0), 1)
    return _zone_ecran(ecran)


def son() -> str:
    """Accord de guitare saturé, court, fabriqué sur place."""
    chemin = Path(tempfile.gettempdir()) / "annonce_studio.wav"
    debit, duree = 22050, 0.9
    echantillons = []
    for i in range(int(debit * duree)):
        t = i / debit
        coups = (0.0, 0.16, 0.32)
        valeur = 0.0
        for depart, base in zip(coups, (82.4, 82.4, 110.0)):
            if t >= depart:
                age = t - depart
                onde = sum(math.sin(2 * math.pi * base * h * age) / h for h in (1, 1.5, 2, 3, 4))
                valeur += math.tanh(onde * 3.5) * math.exp(-age * (9 if depart < 0.3 else 3.2))
        echantillons.append(int(max(-1, min(1, valeur * 0.55)) * 32000))
    with wave.open(str(chemin), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(debit)
        f.writeframes(struct.pack(f"<{len(echantillons)}h", *echantillons))
    return str(chemin)


def jouer_son() -> None:
    try:
        import winsound
        winsound.PlaySound(son(), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (ImportError, RuntimeError, OSError):
        pass


def _arrondir(racine: tk.Tk, largeur: int, hauteur: int) -> None:
    if not sys.platform.startswith("win"):
        return
    try:
        gdi32 = ctypes.windll.gdi32
        user32 = ctypes.windll.user32
        gdi32.CreateRoundRectRgn.restype = ctypes.c_void_p
        user32.SetWindowRgn.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.BOOL]
        region = gdi32.CreateRoundRectRgn(0, 0, largeur + 1, hauteur + 1, STYLE["rayon"], STYLE["rayon"])
        if not region:
            return
        if not user32.SetWindowRgn(int(racine.wm_frame(), 16), region, True):
            gdi32.DeleteObject(region)
    except (AttributeError, ValueError, OSError, tk.TclError):
        pass


def _disparaitre(racine: tk.Tk) -> None:
    try:
        alpha = float(racine.attributes("-alpha")) - 0.1
    except (tk.TclError, ValueError):
        return
    try:
        if alpha <= 0:
            racine.destroy()
        else:
            racine.attributes("-alpha", alpha)
            racine.after(20, _disparaitre, racine)
    except tk.TclError:
        pass


PILULE = {"fond": "#0a1f44", "bord": "#f8b521", "titre": "#fff3d6", "ligne": "#f1c35a",
          "coche": "#0a1f44", "cle": "#010203", "centre_x": 0.612, "centre_y": 78 / 1080,
          "largeur_max": (1608 - 743) / 1920, "hauteur": 64, "corps_titre": 22, "corps_ligne": 17}


def zone_appli():
    """Rectangle écran (gauche, haut, largeur, hauteur) de la page de C-Studio, ou None."""
    try:
        user32 = ctypes.windll.user32
        fenetres = []
        rappel = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def visiter(fenetre, _):
            if user32.IsWindowVisible(fenetre) and not user32.IsIconic(fenetre):
                longueur = user32.GetWindowTextLengthW(fenetre)
                tampon = ctypes.create_unicode_buffer(longueur + 1)
                user32.GetWindowTextW(fenetre, tampon, longueur + 1)
                if tampon.value.strip() == "C-Studio":
                    fenetres.append(fenetre)
            return True

        user32.EnumWindows(rappel(visiter), 0)
        user32.FindWindowExW.restype = wintypes.HWND
        user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
        for fenetre in fenetres:
            page = user32.FindWindowExW(fenetre, None, "Chrome_RenderWidgetHostHWND", None)
            cadre = wintypes.RECT()
            if user32.GetWindowRect(wintypes.HWND(page or fenetre), ctypes.byref(cadre)):
                largeur, hauteur = cadre.right - cadre.left, cadre.bottom - cadre.top
                if largeur >= 600 and hauteur >= 400:
                    return cadre.left, cadre.top, largeur, hauteur
    except (AttributeError, OSError, ValueError):
        pass
    return None


def titre_et_ligne(texte: str) -> tuple[str, str]:
    for separateur in ("\n", " : ", " | "):
        if separateur in texte:
            titre, ligne = texte.split(separateur, 1)
            return titre.strip(), " ".join(ligne.split())
    return texte.strip(), ""


def _afficher_principal(texte: str, duree: int, muet: bool,
                        valider: bool = False, attente: int = 120) -> bool:
    import tkinter.font as polices

    zone = zone_appli()
    if zone:
        gauche, haut, largeur, hauteur = zone
        echelle = max(0.6, hauteur / 1080)
        centre_x = gauche + largeur * PILULE["centre_x"]
        centre_y = haut + hauteur * PILULE["centre_y"]
        largeur_max = int(largeur * PILULE["largeur_max"] - 24 * echelle)
    else:
        gauche, haut, largeur, hauteur = zone_principale()
        echelle = max(0.6, hauteur / 1080)
        centre_x = gauche + largeur / 2
        centre_y = haut + 78 * echelle
        largeur_max = int(largeur * 0.6)
    titre, ligne = titre_et_ligne(texte)
    racine = tk.Tk()
    racine.overrideredirect(True)
    racine.attributes("-topmost", True)
    racine.configure(bg=PILULE["cle"])
    try:
        racine.attributes("-transparentcolor", PILULE["cle"])
    except tk.TclError:
        pass
    h = max(44, round(PILULE["hauteur"] * echelle))
    bord = max(2, round(2 * echelle))
    icone = h
    marge = round(18 * echelle)
    facteur = 1.0
    while True:
        police_titre = polices.Font(family=STYLE["police"], size=-max(11, round(PILULE["corps_titre"] * echelle * facteur)), weight="bold")
        police_ligne = polices.Font(family=STYLE["police"], size=-max(10, round(PILULE["corps_ligne"] * echelle * facteur)), slant="italic")
        large_texte = max(police_titre.measure(titre), police_ligne.measure(ligne) if ligne else 0)
        if icone + large_texte + marge * 2 <= largeur_max or facteur <= 0.7:
            break
        facteur -= 0.1
    place = largeur_max - icone - marge * 2

    def raccourcir(valeur: str, police) -> str:
        if police.measure(valeur) <= place:
            return valeur
        while valeur and police.measure(valeur + "…") > place:
            valeur = valeur[:-1]
        return valeur.rstrip() + "…"

    titre, ligne = raccourcir(titre, police_titre), raccourcir(ligne, police_ligne) if ligne else ""
    large_texte = max(police_titre.measure(titre), police_ligne.measure(ligne) if ligne else 0)
    w = max(round(280 * echelle), icone + large_texte + marge * 2)
    toile = tk.Canvas(racine, width=w, height=h, bg=PILULE["cle"], highlightthickness=0, bd=0)
    toile.pack()

    def pilule(retrait: int, couleur: str) -> None:
        a, b, c, d = retrait, retrait, w - retrait, h - retrait
        rayon = (d - b)
        toile.create_oval(a, b, a + rayon, d, fill=couleur, outline=couleur)
        toile.create_oval(c - rayon, b, c, d, fill=couleur, outline=couleur)
        toile.create_rectangle(a + rayon // 2, b, c - rayon // 2, d, fill=couleur, outline=couleur)

    pilule(0, PILULE["bord"])
    pilule(bord, PILULE["fond"])
    r = round(h * 0.29)
    cx, cy = round(h * 0.55), h // 2
    toile.create_oval(cx - r, cy - r, cx + r, cy + r, fill=PILULE["bord"], outline=PILULE["bord"])
    toile.create_line(cx - r * 0.45, cy + r * 0.02, cx - r * 0.1, cy + r * 0.38, cx + r * 0.5, cy - r * 0.35,
                      fill=PILULE["coche"], width=max(2, round(3 * echelle)), capstyle="round", joinstyle="round")
    x_texte = icone + round(4 * echelle)
    if ligne:
        toile.create_text(x_texte, h * 0.34, text=titre, anchor="w", fill=PILULE["titre"], font=police_titre)
        toile.create_text(x_texte, h * 0.69, text=ligne, anchor="w", fill=PILULE["ligne"], font=police_ligne)
    else:
        toile.create_text(x_texte, h * 0.5, text=titre, anchor="w", fill=PILULE["titre"], font=police_titre)
    racine.geometry(f"{w}x{h}+{round(centre_x - w / 2)}+{round(centre_y - h / 2)}")
    racine.update_idletasks()
    racine.attributes("-alpha", 0.0)
    etat = {"ferme": False, "valide": False}

    def fermer(_=None) -> None:
        if etat["ferme"]:
            return
        etat["ferme"] = True
        _disparaitre(racine)

    def valider_action(_=None) -> None:
        if etat["ferme"]:
            return
        etat["valide"] = True
        fermer()

    def entree(pas: int = 0) -> None:
        if etat["ferme"]:
            return
        pas += 1
        racine.attributes("-alpha", min(1.0, pas / 12))
        if pas < 12:
            racine.after(16, entree, pas)

    toile.configure(cursor="hand2")
    if valider:
        racine.bind_all("<Button-1>", valider_action)
        racine.bind_all("<Return>", valider_action)
        racine.bind_all("<space>", valider_action)
        racine.bind_all("<Escape>", fermer)
        racine.after(max(0, int(attente) * 1000 - 400), fermer)
    else:
        racine.bind_all("<Button-1>", fermer)
        racine.bind_all("<Escape>", fermer)
        racine.after(max(0, duree * 1000 - 400), fermer)
    entree()
    if not muet:
        jouer_son()
    racine.mainloop()
    return etat["valide"]


def _afficher_actif(texte: str, duree: int, muet: bool) -> None:
    gauche, haut, largeur, hauteur = zone_active()
    l = max(420, min(int(largeur * 0.62), 1100))
    corps = max(16, min(34, l // 30))

    racine = tk.Tk()
    racine.overrideredirect(True)
    racine.attributes("-topmost", True)
    racine.configure(bg=OR)
    cadre = tk.Frame(racine, bg=FOND)
    cadre.pack(padx=8, pady=8, fill="both", expand=True)
    tk.Label(cadre, text="C-STUDIO", bg=FOND, fg=ROUGE, font=("Impact", corps + 6), pady=10).pack()
    tk.Label(cadre, text=texte, bg=FOND, fg=OR, font=("Segoe UI", corps, "bold"), padx=36, pady=6,
             wraplength=l - 90, justify="center").pack()
    tk.Label(cadre, text="Cliquer ou Échap pour fermer", bg=FOND, fg=BLANC, font=("Segoe UI", max(10, corps // 2)), pady=12).pack()
    racine.update_idletasks()
    h = racine.winfo_reqheight()
    x, y = gauche + (largeur - l) // 2, haut + (hauteur - h) // 2

    def animer(pas: int = 0) -> None:
        if pas <= 10:
            echelle = 0.55 + 0.45 * (1 - (1 - pas / 10) ** 3)
            lw, lh = int(l * echelle), int(h * echelle)
            racine.geometry(f"{lw}x{lh}+{gauche + (largeur - lw) // 2}+{haut + (hauteur - lh) // 2}")
            racine.attributes("-alpha", min(1.0, 0.3 + pas / 8))
        else:
            racine.geometry(f"{l}x{h}+{x}+{y}")
            racine.configure(bg=OR if (pas // 6) % 2 == 0 else ROUGE)
        if pas < 10 or pas < 90:
            racine.after(30 if pas < 10 else 90, animer, pas + 1)
        else:
            racine.configure(bg=OR)

    fermer = lambda _=None: racine.destroy()
    racine.bind_all("<Button-1>", fermer)
    racine.bind_all("<Escape>", fermer)
    racine.after(duree * 1000, fermer)
    racine.attributes("-alpha", 0.0)
    animer()
    if not muet:
        jouer_son()
    racine.mainloop()


def afficher(texte: str, duree: int, muet: bool, principal: bool = False,
             valider: bool = False, attente: int = 120) -> bool:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        pass
    if principal or valider:
        return _afficher_principal(texte, duree, muet, valider, attente)
    _afficher_actif(texte, duree, muet)
    return False


def main() -> int:
    arguments = list(sys.argv[1:])
    positionnels = []
    muet = principal = valider = False
    attente = 120
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--muet":
            muet = True
        elif argument == "--principal":
            principal = True
        elif argument == "--valider":
            valider = True
        elif argument == "--attente":
            if index + 1 < len(arguments):
                index += 1
                try:
                    attente = int(arguments[index])
                except ValueError:
                    attente = 120
        elif not argument.startswith("--"):
            positionnels.append(argument)
        index += 1
    attente = max(10, min(28800, attente))
    texte = positionnels[0] if positionnels else "Terminé."
    try:
        duree = int(positionnels[1]) if len(positionnels) > 1 else 20
    except ValueError:
        duree = 20
    resultat = afficher(texte, duree, muet, principal, valider, attente)
    return 0 if (not valider or resultat) else 1


if __name__ == "__main__":
    sys.exit(main())
