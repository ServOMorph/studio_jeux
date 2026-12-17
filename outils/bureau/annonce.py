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


def zone_active() -> tuple[int, int, int, int]:
    """Rectangle de la fenêtre au premier plan, ramené à son écran ; écran principal par défaut."""
    user32 = ctypes.windll.user32

    class INFO(ctypes.Structure):
        _fields_ = [("taille", wintypes.DWORD), ("ecran", wintypes.RECT), ("travail", wintypes.RECT), ("drapeaux", wintypes.DWORD)]

    fenetre = user32.GetForegroundWindow()
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    ecran = user32.MonitorFromWindow(wintypes.HWND(fenetre), 1)
    info = INFO(taille=ctypes.sizeof(INFO))
    user32.GetMonitorInfoW(wintypes.HANDLE(ecran), ctypes.byref(info))
    z = info.travail
    cadre = wintypes.RECT()
    if fenetre and user32.GetWindowRect(wintypes.HWND(fenetre), ctypes.byref(cadre)):
        gauche, haut = max(cadre.left, z.left), max(cadre.top, z.top)
        droite, bas = min(cadre.right, z.right), min(cadre.bottom, z.bottom)
        if droite - gauche >= 500 and bas - haut >= 300:
            return gauche, haut, droite - gauche, bas - haut
    return z.left, z.top, z.right - z.left, z.bottom - z.top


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


def main() -> None:
    texte = sys.argv[1] if len(sys.argv) > 1 else "Terminé."
    duree = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    muet = "--muet" in sys.argv
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        pass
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
        try:
            import winsound
            winsound.PlaySound(son(), winsound.SND_FILENAME | winsound.SND_ASYNC)
        except (ImportError, RuntimeError, OSError):
            pass
    racine.mainloop()


if __name__ == "__main__":
    main()
