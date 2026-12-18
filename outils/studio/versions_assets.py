"""Versions successives d'un meme asset (apercu, date, modele), lues dans le releve tenu par DESIGN."""
import json
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, send_file

IMAGES = {".png", ".jpg", ".jpeg", ".webp"}


def lire_versions(fichier: Path) -> dict[str, list[dict]]:
    try:
        brut = json.loads(Path(fichier).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    if not isinstance(brut, dict):
        return {}
    return {nom: [v for v in versions if isinstance(v, dict)]
            for nom, versions in brut.items() if isinstance(nom, str) and isinstance(versions, list)}


def image_de(version: dict) -> Path | None:
    chemin = version.get("apercu")
    if not isinstance(chemin, str) or Path(chemin).suffix.lower() not in IMAGES:
        return None
    image = Path(chemin)
    return image if image.is_file() else None


def resume(fichier: Path) -> dict:
    assets = []
    for nom, versions in lire_versions(fichier).items():
        fiches = [{"date": v.get("date") if isinstance(v.get("date"), str) else "",
                   "modele": v.get("modele") if isinstance(v.get("modele"), str) and v.get("modele") else "inconnu",
                   "source": Path(str(v.get("dossier") or "")).name, "apercu": image_de(v) is not None,
                   "indice": i} for i, v in enumerate(versions)]
        if fiches:
            assets.append({"nom": nom, "versions": sorted(fiches, key=lambda f: f["date"])})
    assets.sort(key=lambda a: (-len(a["versions"]), a["nom"].lower()))
    try:
        releve = Path(fichier).stat().st_mtime
    except OSError:
        releve = None
    return {"assets": assets, "releve": releve}


def brancher_versions(app: Flask, fichier: Path) -> None:
    routes = Blueprint("versions_assets", __name__)

    @routes.get("/api/versions-assets")
    def liste():
        return jsonify(resume(fichier))

    @routes.get("/api/versions-assets/<nom>/<int:indice>/apercu")
    def apercu(nom, indice):
        versions = lire_versions(fichier).get(nom, [])
        image = image_de(versions[indice]) if indice < len(versions) else None
        if image is None:
            abort(404)
        return send_file(image, max_age=300)

    app.register_blueprint(routes)
