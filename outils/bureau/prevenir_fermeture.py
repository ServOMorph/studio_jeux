"""Bandeau cliquable en haut de l'écran de C-Studio avant de fermer l'application.

Code de sortie : 0 = l'utilisateur accepte la fermeture, 1 = il la reporte, 2 = pas de réponse dans le délai.
Usage : python prevenir_fermeture.py "<raison>" [délai en secondes, 600 par défaut]
"""
import ctypes
import sys
import tkinter as tk
from ctypes import wintypes

TITRE = "C-Studio"
FOND, OR, ROUGE, BLANC = "#0b1026", "#ffc531", "#ff2b3a", "#ffffff"


def ecran_de_l_appli() -> tuple[int, int, int, int]:
    user32 = ctypes.windll.user32
    trouvee = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(fenetre, _):
        titre = ctypes.create_unicode_buffer(256)
        classe = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(fenetre, titre, 256)
        user32.GetClassNameW(fenetre, classe, 256)
        if user32.IsWindowVisible(fenetre) and titre.value == TITRE and classe.value.startswith("Chrome_WidgetWin"):
            trouvee.append(fenetre)
        return True

    user32.EnumWindows(visiter, 0)

    class INFO(ctypes.Structure):
        _fields_ = [("taille", wintypes.DWORD), ("ecran", wintypes.RECT), ("travail", wintypes.RECT), ("drapeaux", wintypes.DWORD)]

    user32.MonitorFromWindow.restype = wintypes.HANDLE
    ecran = user32.MonitorFromWindow(wintypes.HWND(trouvee[0] if trouvee else 0), 1)
    info = INFO(taille=ctypes.sizeof(INFO))
    user32.GetMonitorInfoW(wintypes.HANDLE(ecran), ctypes.byref(info))
    z = info.travail
    return z.left, z.top, z.right - z.left, z.bottom - z.top


def main() -> int:
    raison = sys.argv[1] if len(sys.argv) > 1 else "mise à jour"
    delai = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        pass
    gauche, haut, largeur, _ = ecran_de_l_appli()
    reponse = {"code": 2}

    racine = tk.Tk()
    racine.overrideredirect(True)
    racine.attributes("-topmost", True)
    racine.configure(bg=OR)
    cadre = tk.Frame(racine, bg=FOND)
    cadre.pack(padx=5, pady=5, fill="both", expand=True)
    tk.Label(cadre, text=f"C-Studio doit se fermer et se rouvrir : {raison}", bg=FOND, fg=OR,
             font=("Segoe UI", 15, "bold"), padx=20, pady=12).pack(side="left")

    def choisir(code: int) -> None:
        reponse["code"] = code
        racine.destroy()

    tk.Button(cadre, text="Plus tard", command=lambda: choisir(1), bg=FOND, fg=BLANC, activebackground=FOND,
              font=("Segoe UI", 13, "bold"), relief="flat", padx=16, cursor="hand2").pack(side="right", padx=(6, 14), pady=8)
    tk.Button(cadre, text="Fermer maintenant", command=lambda: choisir(0), bg=OR, fg="#000000", activebackground=ROUGE,
              font=("Segoe UI", 13, "bold"), relief="flat", padx=16, cursor="hand2").pack(side="right", padx=6, pady=8)
    racine.update_idletasks()
    l = min(largeur - 40, max(racine.winfo_reqwidth(), 900))
    racine.geometry(f"{l}x{racine.winfo_reqheight()}+{gauche + (largeur - l) // 2}+{haut + 8}")

    def clignoter(pas: int = 0) -> None:
        racine.configure(bg=OR if pas % 2 == 0 else ROUGE)
        racine.after(500, clignoter, pas + 1)

    clignoter()
    racine.after(delai * 1000, racine.destroy)
    racine.mainloop()
    return reponse["code"]


if __name__ == "__main__":
    sys.exit(main())
