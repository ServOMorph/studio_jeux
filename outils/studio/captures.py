import os
import re
import uuid
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request, send_from_directory

CAPTURE_MAX = 10 * 1024 * 1024
PAR_MESSAGE = 4
SIGNATURE = b"\x89PNG\r\n\x1a\n"
NOM = re.compile(r"[0-9a-f]{32}\.png")


def dossier_captures(donnees: Path) -> Path:
    return Path(donnees).resolve() / "captures"


def existe(dossier: Path, nom) -> bool:
    return isinstance(nom, str) and bool(NOM.fullmatch(nom)) and (dossier / nom).is_file()


def brancher_captures(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("captures", __name__)
    dossier = dossier_captures(donnees)

    @routes.post("/api/capture/ouvrir")
    def ouvrir():
        try:
            os.startfile("ms-screenclip:")
        except (OSError, AttributeError):
            return jsonify(erreur="La sélection de zone de Windows ne s'ouvre pas."), 500
        return jsonify(ok=True)

    @routes.post("/api/captures")
    def recevoir():
        request.max_content_length = CAPTURE_MAX
        if request.mimetype != "image/png":
            abort(415)
        image = request.get_data()
        if not image.startswith(SIGNATURE):
            abort(400)
        nom = f"{uuid.uuid4().hex}.png"
        try:
            dossier.mkdir(parents=True, exist_ok=True)
            (dossier / nom).write_bytes(image)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(nom=nom), 201

    @routes.get("/api/captures/<nom>")
    def servir(nom):
        if not existe(dossier, nom):
            abort(404)
        return send_from_directory(dossier, nom, mimetype="image/png")

    app.register_blueprint(routes)
