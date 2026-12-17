"""Videos promo : les .mp4 d'un seul dossier, en lecture."""
import struct
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, send_from_directory

SOUS_DOSSIER = Path("outils") / "promo" / "sortie"


def boite(f, fin: int, nom: bytes) -> tuple[int, int] | None:
    """Debut et fin du contenu de la premiere boite MP4 de ce nom avant la position fin."""
    while f.tell() + 8 <= fin:
        debut = f.tell()
        taille, lu = struct.unpack(">I4s", f.read(8))
        if taille == 1:
            taille = struct.unpack(">Q", f.read(8))[0]
        elif taille == 0:
            taille = fin - debut
        if taille < f.tell() - debut:
            return None
        if lu == nom:
            return f.tell(), min(fin, debut + taille)
        f.seek(debut + taille)
    return None


def duree(chemin: Path) -> float | None:
    """Duree en secondes d'apres moov/mvhd ; None si le fichier ne la donne pas."""
    try:
        with chemin.open("rb") as f:
            moov = boite(f, chemin.stat().st_size, b"moov")
            if not moov:
                return None
            f.seek(moov[0])
            if not boite(f, moov[1], b"mvhd"):
                return None
            version = f.read(4)[0]
            if version == 1:
                _, _, echelle, longueur = struct.unpack(">QQIQ", f.read(28))
            else:
                _, _, echelle, longueur = struct.unpack(">IIII", f.read(16))
    except (OSError, struct.error, IndexError, OverflowError, ValueError):
        return None
    return round(longueur / echelle, 1) if echelle and longueur else None


def lister(dossier: Path) -> list[dict]:
    """Les .mp4 du dossier, le plus recent en haut."""
    videos = []
    try:
        chemins = list(Path(dossier).iterdir())
    except OSError:
        return []
    for chemin in chemins:
        try:
            if chemin.suffix.lower() != ".mp4" or not chemin.is_file():
                continue
            infos = chemin.stat()
        except OSError:
            continue
        videos.append((infos.st_mtime, {
            "nom": chemin.name, "date": datetime.fromtimestamp(infos.st_mtime).isoformat(timespec="minutes"),
            "taille": infos.st_size, "duree": duree(chemin),
        }))
    return [v for _, v in sorted(videos, key=lambda x: (x[0], x[1]["nom"]), reverse=True)]


def brancher_videos(app: Flask, racine: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("videos", __name__)
    dossier = Path(racine).resolve() / SOUS_DOSSIER

    @routes.get("/api/videos")
    def liste():
        return jsonify(lister(dossier))

    # Seul un nom present dans la liste est servi ; conditional donne les lectures par plages (206).
    @routes.get("/api/videos/<nom>")
    def fichier(nom):
        if nom not in {v["nom"] for v in lister(dossier)}:
            abort(404)
        return send_from_directory(dossier, nom, mimetype="video/mp4", conditional=True, max_age=0)

    app.register_blueprint(routes)
