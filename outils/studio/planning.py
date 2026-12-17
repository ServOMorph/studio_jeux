"""Onglet Planning : lecture seule de la roadmap dynamique dans C-Studio."""
import re
import unicodedata
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, jsonify

PLAFOND = 150


def _cle(titre: str) -> str:
    normalise = unicodedata.normalize("NFD", titre)
    sans_accent = "".join(c for c in normalise if not unicodedata.combining(c))
    cle = re.sub(r"[^a-z0-9]+", "-", sans_accent.lower()).strip("-")
    return cle or "section"


def lire_roadmap(chemin: Path) -> dict:
    chemin = Path(chemin)
    try:
        texte = chemin.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return {"sections": [], "erreur": "roadmap absente"}
    try:
        modifie = datetime.fromtimestamp(chemin.stat().st_mtime).astimezone().isoformat(timespec="seconds")
    except OSError:
        modifie = ""
    lignes = texte.splitlines()
    sections = []
    courante = None
    for brute in lignes:
        ligne = brute.rstrip("\r\n").lstrip("\ufeff")
        if ligne.startswith("## "):
            titre = ligne[3:].strip()
            courante = {"titre": titre, "cle": _cle(titre), "elements": [], "texte": []}
            sections.append(courante)
            continue
        if courante is None:
            continue
        if ligne.startswith("- "):
            courante["elements"].append(ligne[2:].strip())
        elif ligne.strip():
            courante["texte"].append(ligne.strip())
    for section in sections:
        section["texte"] = "\n".join(section["texte"])
    return {
        "modifie": modifie,
        "lignes": len(lignes),
        "plafond": PLAFOND,
        "sections": sections,
    }


def brancher_planning(app: Flask, racine: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("planning", __name__)
    roadmap = Path(racine) / "roadmap_dynamique.md"

    @routes.get("/api/planning")
    def planning():
        return jsonify(lire_roadmap(roadmap))

    app.register_blueprint(routes)
