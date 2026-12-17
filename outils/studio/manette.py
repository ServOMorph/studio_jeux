"""Profils de boutons appris, par identifiant de manette, dans donnees/manette.json."""
import json
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from stockage import ecrire_json

EMPLACEMENTS = {"face_bas", "face_droite", "face_gauche", "face_haut", "epaule_g", "epaule_d", "gachette_g",
                "gachette_d", "start", "select", "croix_haut", "croix_bas", "croix_gauche", "croix_droite",
                "stick_g_droite", "stick_g_bas", "stick_d_droite", "stick_d_bas"}
IDENTIFIANT_MAX = 200
PROFILS_MAX = 20


def nombre(valeur, bas: float, haut: float) -> bool:
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and bas <= valeur <= haut


def controle_valide(controle) -> dict | None:
    if not isinstance(controle, dict):
        return None
    genre, index = controle.get("type"), controle.get("index")
    if not (isinstance(index, int) and not isinstance(index, bool) and 0 <= index < 64):
        return None
    if genre == "b":
        return {"type": "b", "index": index}
    if genre == "h" and nombre(controle.get("valeur"), -1.05, 1.05):
        return {"type": "h", "index": index, "valeur": controle["valeur"]}
    if genre == "a" and controle.get("sens") in (1, -1) and controle.get("repos") in (-1, 0, 1):
        return {"type": "a", "index": index, "sens": controle["sens"], "repos": controle["repos"]}
    return None


def profils(donnees: Path) -> dict:
    try:
        valeur = json.loads((Path(donnees) / "manette.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, RecursionError):
        return {}
    if not isinstance(valeur, dict):
        return {}
    lus = {}
    for identifiant, table in valeur.items():
        if isinstance(table, dict):
            lus[identifiant] = {r: c for r, x in table.items() if r in EMPLACEMENTS and (c := controle_valide(x))}
    return lus


def brancher_manette(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("manette", __name__)

    @routes.get("/api/manette")
    def lire():
        return jsonify(profils=profils(donnees))

    @routes.post("/api/manette")
    def enregistrer():
        try:
            corps = request.get_json(silent=True)
        except RecursionError:
            abort(400)
        if not isinstance(corps, dict):
            abort(400)
        identifiant, table = corps.get("id"), corps.get("controles")
        if not isinstance(identifiant, str) or not identifiant.strip() or len(identifiant) > IDENTIFIANT_MAX:
            abort(400)
        try:
            identifiant.encode("utf-8")
        except UnicodeEncodeError:
            abort(400)
        connus = profils(donnees)
        if table is None:
            connus.pop(identifiant, None)
        else:
            if not isinstance(table, dict) or not table or not set(table) <= EMPLACEMENTS:
                abort(400)
            propres = {role: controle_valide(c) for role, c in table.items()}
            if not all(propres.values()) or (identifiant not in connus and len(connus) >= PROFILS_MAX):
                abort(400)
            connus[identifiant] = propres
        try:
            ecrire_json(Path(donnees) / "manette.json", connus)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True)

    app.register_blueprint(routes)
