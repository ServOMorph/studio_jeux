"""Guidage pas a pas des tests manuels : un verdict par controle, garde dans donnees/guidage_tests.json."""
import json
import threading
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from etat import etat_projet, lire, sections as lire_sections
from stockage import ecrire_json

VERDICTS = ("ok", "bloque", "passe")
HORS_JEUX = "c_studio"
NOTE_MAX = 2000


class FichierIllisible(Exception):
    pass


class Guidage:
    def __init__(self, donnees: Path):
        self.chemin = Path(donnees) / "guidage_tests.json"
        self.verrou = threading.Lock()

    def _lire(self) -> dict:
        if not self.chemin.is_file():
            return {}
        try:
            valeur = json.loads(self.chemin.read_text(encoding="utf-8"))
        except (OSError, ValueError) as erreur:
            raise FichierIllisible from erreur
        if not isinstance(valeur, dict):
            raise FichierIllisible
        return valeur

    def controles(self, identifiant: str, sections: list[dict]) -> list[dict]:
        verdicts = self._lire().get(identifiant, {})
        resultat = []
        for section in sections:
            note = verdicts.get(section["titre"], {})
            resultat.append({"titre": section["titre"], "texte": section["texte"],
                             "verdict": note.get("verdict", ""), "note": note.get("note", ""),
                             "date": note.get("date", "")})
        return resultat

    def noter(self, identifiant: str, sections: list[dict], titre: str, verdict: str, note: str) -> None:
        titres = {s["titre"] for s in sections}
        if titre not in titres:
            raise KeyError(titre)
        with self.verrou:
            tout = self._lire()
            anciens = tout.get(identifiant, {})
            gardes = {t: v for t, v in anciens.items() if t in titres}
            gardes[titre] = {"verdict": verdict, "note": note,
                             "date": datetime.now().isoformat(timespec="seconds")}
            tout[identifiant] = gardes
            ecrire_json(self.chemin, tout)


def hors_jeux(racine: Path, projets: dict) -> list[dict]:
    """Sections du fichier de la racine qu'aucun projet du registre ne reprend."""
    fichier = (Path(racine) / "tests_manuels.md").resolve()
    filtres, tout_pris = [], False
    for projet in projets.values():
        nom = projet.get("etat", {}).get("tests_manuels", "")
        if nom and (Path(projet["dossier"]) / nom).resolve() == fichier:
            filtre = projet["etat"].get("filtre_tests_manuels", "").lower()
            tout_pris = tout_pris or not filtre
            filtres.append(filtre)
    if tout_pris:
        return []
    return [s for s in lire_sections(lire(fichier)) if not any(f in s["titre"].lower() for f in filtres)]


def brancher_guidage(app: Flask, donnees: Path, projets: dict, racine: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("guidage", __name__, url_prefix="/api/projets/<identifiant>/guidage")
    guidage = Guidage(donnees)

    def sections(identifiant: str) -> list[dict]:
        if identifiant == HORS_JEUX and HORS_JEUX not in projets:
            return hors_jeux(racine, projets)
        projet = projets.get(identifiant)
        if projet is None:
            abort(404)
        return etat_projet(projet, avec_commit=False)["tests_manuels"]

    @routes.get("")
    def liste(identifiant):
        try:
            return jsonify(guidage.controles(identifiant, sections(identifiant)))
        except FichierIllisible:
            return jsonify(erreur="Le fichier du guidage est illisible."), 409

    @routes.post("")
    def noter(identifiant):
        corps = request.get_json(silent=True)
        if not isinstance(corps, dict):
            abort(400)
        titre, verdict, note = corps.get("titre"), corps.get("verdict"), corps.get("note", "")
        if not isinstance(titre, str) or not isinstance(note, str) or verdict not in VERDICTS:
            abort(400)
        note = note.strip()
        if len(note) > NOTE_MAX or (verdict == "bloque" and not note):
            abort(400)
        try:
            guidage.noter(identifiant, sections(identifiant), titre, verdict, note)
        except KeyError:
            abort(404)
        except FichierIllisible:
            return jsonify(erreur="Le fichier du guidage est illisible : rien n'a été écrit."), 409
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True)

    app.register_blueprint(routes)
