"""Ecrans branches et deplacement de la seule fenetre C-Studio (ctypes Win32)."""
import json
import os
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from stockage import ecrire_json

TITRE = "C-Studio"


def moniteurs() -> list[dict]:
    """Un dictionnaire par ecran (poignee, rectangle, zone de travail, principal)."""
    if os.name != "nt":
        return []
    import ctypes
    from ctypes import wintypes

    class Infos(ctypes.Structure):
        _fields_ = [("taille", wintypes.DWORD), ("ecran", wintypes.RECT), ("travail", wintypes.RECT),
                    ("drapeaux", wintypes.DWORD)]

    user32 = ctypes.WinDLL("user32")
    user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(Infos)]
    trouves = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
    def visiter(poignee, _contexte, _rectangle, _donnee):
        infos = Infos(taille=ctypes.sizeof(Infos))
        if user32.GetMonitorInfoW(poignee, ctypes.byref(infos)):
            r, t = infos.ecran, infos.travail
            trouves.append({"poignee": poignee, "x": r.left, "y": r.top, "largeur": r.right - r.left,
                            "hauteur": r.bottom - r.top, "travail": (t.left, t.top), "principal": bool(infos.drapeaux & 1)})
        return True

    user32.EnumDisplayMonitors(None, None, visiter, 0)
    return trouves


def fenetres() -> list[int]:
    if os.name != "nt":
        return []
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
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

    user32.EnumWindows(visiter, 0)
    return trouvees


def ecran_de_fenetre(fenetre: int) -> int | None:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    user32.MonitorFromWindow.restype = wintypes.HMONITOR
    return user32.MonitorFromWindow(fenetre, 2)


def placer(fenetre: int, ecran: dict) -> None:
    """Restaure, deplace sur l'ecran, puis maximise."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, wintypes.UINT]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow(fenetre, 9)
    x, y = ecran["travail"]
    user32.SetWindowPos(fenetre, None, x, y, 1280, 800, 0x0004)
    user32.ShowWindow(fenetre, 3)


def lister() -> list[dict]:
    """De gauche a droite ; numero a partir de 1."""
    return [{**e, "numero": i} for i, e in enumerate(sorted(moniteurs(), key=lambda e: (e["x"], e["y"])), 1)]


def memorise(donnees: Path, ecrans: list[dict]) -> dict | None:
    """Le dernier ecran choisi s'il est toujours branche, sinon l'ecran principal."""
    try:
        voulu = json.loads((Path(donnees) / "ecran.json").read_text(encoding="utf-8"))
        position = (voulu["x"], voulu["y"])
    except (OSError, ValueError, KeyError, TypeError):
        position = None
    return next((e for e in ecrans if (e["x"], e["y"]) == position),
                next((e for e in ecrans if e["principal"]), None))


def exposer(ecrans: list[dict], donnees: Path) -> list[dict]:
    ouvertes = fenetres()
    if ouvertes:
        poignee = ecran_de_fenetre(ouvertes[0])
        courant = next((e for e in ecrans if e["poignee"] == poignee), None)
    else:
        courant = memorise(donnees, ecrans)
    champs = ("numero", "x", "y", "largeur", "hauteur", "principal")
    return [{**{c: e[c] for c in champs}, "courant": e is courant} for e in ecrans]


def brancher_ecrans(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("ecrans", __name__)

    @routes.get("/api/ecrans")
    def liste():
        return jsonify(exposer(lister(), donnees))

    @routes.post("/api/ecrans")
    def choisir():
        corps = request.get_json(silent=True)
        numero = corps.get("ecran") if isinstance(corps, dict) else None
        ecrans = lister()
        ecran = next((e for e in ecrans if type(numero) is int and e["numero"] == numero), None)
        if ecran is None:
            abort(400)
        ouvertes = fenetres()
        if not ouvertes:
            return jsonify(erreur="Fenêtre C-Studio introuvable."), 409
        placer(ouvertes[0], ecran)
        try:
            ecrire_json(Path(donnees) / "ecran.json", {"x": ecran["x"], "y": ecran["y"]})
        except OSError as erreur:
            return jsonify(erreur=f"Choix non mémorisé : {erreur}"), 500
        return jsonify(ok=True)

    app.register_blueprint(routes)
