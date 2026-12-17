import posixpath
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request, send_file

from documents import IMAGES, TEXTES, WEB, Documents, Introuvable, references

DESIGN = "design"


def brancher_documents(app: Flask, projets: dict, racine: Path) -> None:
    racines = {identifiant: p["dossier"] for identifiant, p in projets.items()}
    racines[DESIGN] = Path(racine) / "DESIGN"
    documents = Documents(racines, {DESIGN: set(IMAGES) | {".html"}})
    routes = Blueprint("documents", __name__)

    def connu(identifiant: str) -> str:
        if identifiant not in racines:
            abort(404)
        return identifiant

    def envoyer(chemin: Path, mimetype: str, politique: str):
        reponse = send_file(chemin.resolve(), mimetype=mimetype, max_age=0)
        reponse.headers["X-Content-Type-Options"] = "nosniff"
        reponse.headers["Content-Security-Policy"] = politique
        return reponse

    @routes.get("/api/documents/<projet>")
    def arborescence(projet):
        return jsonify(documents.arborescence(connu(projet), request.args.get("actualiser") == "1",
                                              request.args.get("tout") == "1"))

    @routes.get("/api/documents/<projet>/recherche")
    def recherche(projet):
        return jsonify(documents.rechercher(connu(projet), request.args.get("q", "")[:200],
                                            request.args.get("tout") == "1"))

    @routes.get("/api/documents/<projet>/fiche")
    def fiche(projet):
        """Identifiants des documents vers lesquels la fiche d'un jeu peut renvoyer."""
        if projet not in projets:
            abort(404)
        etat = projets[projet].get("etat", {})
        signals, tests = etat.get("signals", ""), etat.get("tests_manuels", "")

        def document(chemin: str) -> dict | None:
            for base in ("", posixpath.dirname(signals)):
                element = documents.par_chemin(projet, posixpath.join(base, chemin))
                if element and element["extension"] in TEXTES:
                    return {"id": element["id"], "chemin": element["chemin"]}
            return None

        element = documents.par_chemin(projet, signals) if signals else None
        try:
            texte = documents.lire_brut(projet, element["id"]) if element else ""
        except (Introuvable, OSError):
            texte = ""
        refs = [[d for d in map(document, chemins) if d] for chemins in references(texte)]
        manuel = document(tests) if tests else None
        return jsonify(tests=manuel["id"] if manuel else "", actions=refs)

    @routes.get("/api/documents/<projet>/<identifiant>")
    def lire(projet, identifiant):
        try:
            return jsonify(documents.lire(connu(projet), identifiant))
        except (Introuvable, OSError):
            abort(404)

    @routes.get("/api/documents/<projet>/<identifiant>/image")
    def image(projet, identifiant):
        try:
            element, chemin = documents.fichier(connu(projet), identifiant)
        except Introuvable:
            abort(404)
        if element["extension"] not in IMAGES:
            abort(404)
        return envoyer(chemin, IMAGES[element["extension"]],
                       "sandbox; default-src 'none'; style-src 'unsafe-inline'")

    @routes.get("/api/documents/design/maquette/<identifiant>/")
    @routes.get("/api/documents/design/maquette/<identifiant>/<path:relatif>")
    def maquette(identifiant, relatif=""):
        """Le chemin relatif demande par la maquette ne sert que de cle dans l'inventaire de DESIGN."""
        try:
            element, chemin = documents.fichier(DESIGN, identifiant)
            if element["extension"] != ".html":
                abort(404)
            if relatif:
                base = posixpath.dirname(element["chemin"])
                voisin = documents.par_chemin(DESIGN, posixpath.join(base, relatif))
                if voisin is None:
                    abort(404)
                element, chemin = documents.fichier(DESIGN, voisin["id"])
        except Introuvable:
            abort(404)
        types = {**IMAGES, **WEB}
        if element["extension"] not in types:
            abort(404)
        hote = request.host_url.rstrip("/")
        politique = (f"sandbox allow-scripts; default-src 'none'; img-src {hote} data:; "
                     f"style-src {hote} 'unsafe-inline'; script-src {hote} 'unsafe-inline'")
        return envoyer(chemin, types[element["extension"]], politique)

    app.register_blueprint(routes)
