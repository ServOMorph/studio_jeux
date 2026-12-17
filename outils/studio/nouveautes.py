"""Reperes rouges des nouveautes : registre et etat vu."""
import json
import threading
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from stockage import ecrire_json

REGISTRE = "nouveautes.json"
VUES = "nouveautes_vues.json"
verrou = threading.Lock()


def registre(donnees: Path) -> list[dict]:
    try:
        valeur = json.loads((Path(donnees) / REGISTRE).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    if not isinstance(valeur, list):
        return []
    entrees = []
    for element in valeur:
        if not isinstance(element, dict):
            continue
        identifiant = element.get("id")
        chemin = element.get("chemin")
        if not isinstance(identifiant, str) or not identifiant.strip():
            continue
        if not isinstance(chemin, list) or not chemin or not all(isinstance(x, str) and x for x in chemin):
            continue
        entrees.append({
            "id": identifiant,
            "titre": str(element.get("titre", "")),
            "date": str(element.get("date", "")),
            "chemin": chemin,
        })
    return entrees


def charger_vues(donnees: Path) -> set[str]:
    try:
        valeur = json.loads((Path(donnees) / VUES).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return set()
    if isinstance(valeur, dict):
        valeur = valeur.get("vues", valeur.get("vus", []))
    if isinstance(valeur, dict):
        valeur = list(valeur)
    if not isinstance(valeur, list):
        return set()
    return {x for x in valeur if isinstance(x, str) and x}


def enregistrer_vue(donnees: Path, identifiant: str) -> None:
    with verrou:
        vues = charger_vues(donnees)
        if identifiant not in vues:
            vues.add(identifiant)
            ecrire_json(Path(donnees) / VUES, sorted(vues))


def non_vues(donnees: Path) -> list[dict]:
    vues = charger_vues(donnees)
    return [entree for entree in registre(donnees) if entree["id"] not in vues]


def brancher_nouveautes(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("nouveautes", __name__, url_prefix="/api/nouveautes")
    donnees = Path(donnees)

    @routes.get("")
    def liste():
        return jsonify(non_vues(donnees))

    @routes.post("/vu")
    def vu():
        corps = request.get_json(silent=True)
        identifiant = corps.get("id") if isinstance(corps, dict) else None
        if not isinstance(identifiant, str) or not identifiant.strip():
            abort(400)
        identifiant = identifiant.strip()
        if identifiant not in {entree["id"] for entree in registre(donnees)}:
            abort(404)
        try:
            enregistrer_vue(donnees, identifiant)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True)

    app.register_blueprint(routes)
