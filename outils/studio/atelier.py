"""Atelier d'assets : recherche filtree, fichiers pour la visionneuse de la page, variantes et copies 2D.

Les fichiers des projets sont lus seulement ; tout ce qui est produit va dans les donnees du studio.
"""
import json
import math
import re
import threading
import time
import uuid
from pathlib import Path
from urllib.parse import unquote

from flask import Blueprint, Flask, abort, jsonify, request, send_file

from assets import CATEGORIES, Assets, Refus
from stockage import ecrire_json

MODELES = {"glb": "model/gltf-binary", "gltf": "model/gltf+json"}
PAR_PAGE_MAX = 60
COTE_MAX = 4096
TEINTE = re.compile(r"#[0-9a-fA-F]{6}")
IDENT = re.compile(r"[0-9a-f]{12}")


def _nombre(valeur, mini, maxi, nom):
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not math.isfinite(valeur) or not mini <= valeur <= maxi:
        raise Refus(f"Valeur de « {nom} » attendue entre {mini} et {maxi}.")
    return valeur


def _teinte(valeur):
    if not isinstance(valeur, str) or not TEINTE.fullmatch(valeur):
        raise Refus("Teinte attendue au format #rrggbb.")
    return valeur.lower()


def valider_3d(r: dict) -> dict:
    rotation = r.get("rotation")
    if not isinstance(rotation, list) or len(rotation) != 3:
        raise Refus("Rotation attendue sur trois axes.")
    animation = r.get("animation", "")
    if not isinstance(animation, str) or len(animation) > 200:
        raise Refus("Animation illisible.")
    return {
        "teinte": _teinte(r.get("teinte")),
        "echelle": _nombre(r.get("echelle"), 0.01, 100, "échelle"),
        "rotation": [_nombre(v, -360, 360, "rotation") for v in rotation],
        "animation": animation,
        "vitesse": _nombre(r.get("vitesse", 1), 0, 4, "vitesse"),
    }


def valider_2d(r: dict) -> dict:
    cadre = r.get("recadrage")
    if not isinstance(cadre, dict):
        raise Refus("Recadrage illisible.")
    propre = {}
    for cle, mini in (("x", 0), ("y", 0), ("l", 1), ("h", 1)):
        propre[cle] = int(_nombre(cadre.get(cle), mini, 100000, cle))
    return {
        "recadrage": propre,
        "teinte": _teinte(r.get("teinte")),
        "largeur": int(_nombre(r.get("largeur"), 1, COTE_MAX, "largeur")),
        "hauteur": int(_nombre(r.get("hauteur"), 1, COTE_MAX, "hauteur")),
    }


def produire_copie(source: Path, reglage: dict, cible: Path) -> None:
    """Recadre, teinte (multiplication) et redimensionne vers un PNG neuf."""
    from PIL import Image, ImageChops

    try:
        with Image.open(source) as image:
            image = image.convert("RGBA")
            c = reglage["recadrage"]
            if c["x"] + c["l"] > image.width or c["y"] + c["h"] > image.height:
                raise Refus("Le recadrage sort de l'image.")
            image = image.crop((c["x"], c["y"], c["x"] + c["l"], c["y"] + c["h"]))
            couleur = tuple(int(reglage["teinte"][i:i + 2], 16) for i in (1, 3, 5))
            image = ImageChops.multiply(image, Image.new("RGBA", image.size, couleur + (255,)))
            image = image.resize((reglage["largeur"], reglage["hauteur"]), Image.Resampling.NEAREST
                                 if reglage["largeur"] >= image.width else Image.Resampling.LANCZOS)
            cible.parent.mkdir(parents=True, exist_ok=True)
            image.save(cible, "PNG")
    except Refus:
        raise
    except (OSError, ValueError, Image.DecompressionBombError) as erreur:
        raise Refus("Cette image ne peut pas être exportée.") from erreur


def dependances(fichier: Path) -> list[str]:
    try:
        document = json.loads(fichier.read_text(encoding="utf-8"))
        return [e["uri"] for cle in ("buffers", "images") for e in document.get(cle, [])
                if "uri" in e and not e["uri"].startswith("data:")]
    except (OSError, ValueError, TypeError, AttributeError):
        return []


class Atelier:
    def __init__(self, projets: dict, donnees: Path):
        self.projets = projets
        self.donnees = Path(donnees) / "atelier"
        self.assets = Assets(projets, donnees, Path(donnees))
        self.verrou = threading.Lock()

    def lister(self, projet: str, categorie: str, texte: str = "", licence: str = "", dossier: str = "",
               extension: str = "", page: int = 1, par_page: int = 8, tout: bool = False,
               actualiser: bool = False) -> dict:
        complet = self.assets.inventaire(projet, actualiser)
        visibles = [a for a in complet if tout or not a["masque"]]
        rubrique = [a for a in visibles if a["categorie"] == categorie]
        mots = texte.lower().split()

        def convient(a):
            return (all(m in a["chemin"].lower() for m in mots)
                    and (not licence or a["licence"]["statut"] == licence)
                    and (not dossier or a["dossier"] == dossier)
                    and (not extension or a["extension"] == extension))

        # Les modeles affichables dans la page passent devant les autres formats.
        trouves = sorted((a for a in rubrique if convient(a)),
                         key=lambda a: categorie == "3d" and a["extension"] not in MODELES)
        par_page = min(max(1, par_page), PAR_PAGE_MAX)
        pages = max(1, -(-len(trouves) // par_page))
        page = min(max(1, page), pages)
        return {
            "total": len(trouves), "page": page, "pages": pages,
            "comptes": {c: sum(a["categorie"] == c for a in visibles) for c in ("3d", "2d", "son")},
            "dossiers": sorted({a["dossier"] for a in rubrique}, key=str.lower),
            "formats": sorted({a["extension"] for a in rubrique}),
            "elements": [self._complet(projet, a) for a in trouves[(page - 1) * par_page:page * par_page]],
        }

    def _complet(self, projet: str, asset: dict) -> dict:
        return {**asset, "reglage": self.assets.reglages(projet).get(asset["chemin"]),
                "vignette": asset["categorie"] == "3d" and self.assets.vignette(projet, asset).is_file()}

    def asset(self, projet: str, identifiant: str) -> tuple[dict, Path]:
        racine = Path(self.projets[projet]["dossier"])
        for a in self.assets.inventaire(projet):
            if a["id"] == identifiant:
                fichier = racine / a["chemin"]
                if fichier.is_file() and racine.resolve() in fichier.resolve().parents:
                    return self._complet(projet, a), fichier
        raise Refus("Fichier absent de l'inventaire.")

    def dependance(self, projet: str, identifiant: str, uri: str) -> Path:
        asset, fichier = self.asset(projet, identifiant)
        if asset["extension"] != "gltf" or uri not in dependances(fichier):
            raise Refus("Dépendance inconnue.")
        cible = fichier.parent / unquote(uri)
        if not cible.is_file() or Path(self.projets[projet]["dossier"]).resolve() not in cible.resolve().parents:
            raise Refus("Dépendance introuvable.")
        return cible

    def _fichier(self, projet: str) -> Path:
        return self.donnees / f"{projet}.json"

    def variantes(self, projet: str) -> list[dict]:
        try:
            valeur = json.loads(self._fichier(projet).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        return [v for v in valeur if isinstance(v, dict)] if isinstance(valeur, list) else []

    def copie(self, projet: str, variante: str) -> Path:
        if not IDENT.fullmatch(variante):
            raise Refus("Variante inconnue.")
        return self.donnees / "copies" / projet / f"{variante}.png"

    def enregistrer(self, projet: str, identifiant: str, nom, reglage, variante: str = "") -> dict:
        asset, fichier = self.asset(projet, identifiant)
        nom = " ".join(nom.split()) if isinstance(nom, str) else ""
        if not 1 <= len(nom) <= 60:
            raise Refus("Nom attendu : de 1 à 60 caractères.")
        if asset["categorie"] not in ("2d", "3d") or not isinstance(reglage, dict):
            raise Refus("Réglage illisible.")
        propre = (valider_3d if asset["categorie"] == "3d" else valider_2d)(reglage)
        with self.verrou:
            toutes = self.variantes(projet)
            ancienne = next((v for v in toutes if v["id"] == variante and v["chemin"] == asset["chemin"]), None)
            nouvelle = {"id": ancienne["id"] if ancienne else uuid.uuid4().hex[:12], "nom": nom,
                        "categorie": asset["categorie"], "asset": asset["id"], "chemin": asset["chemin"],
                        "reglage": propre, "date": int(time.time()), "copie": False}
            if asset["categorie"] == "2d":
                produire_copie(fichier, propre, self.copie(projet, nouvelle["id"]))
                nouvelle["copie"] = True
            ecrire_json(self._fichier(projet), [nouvelle] + [v for v in toutes if v["id"] != nouvelle["id"]])
        return nouvelle

    def supprimer(self, projet: str, variante: str) -> dict:
        with self.verrou:
            toutes = self.variantes(projet)
            if not any(v["id"] == variante for v in toutes):
                raise Refus("Variante inconnue.")
            ecrire_json(self._fichier(projet), [v for v in toutes if v["id"] != variante])
            self.copie(projet, variante).unlink(missing_ok=True)
        return {"ok": True}


def brancher_atelier(app: Flask, projets: dict, donnees: Path, precharger: bool = False) -> None:
    atelier = Atelier(projets, donnees)
    if precharger:
        threading.Thread(target=atelier.assets.precharger, daemon=True).start()
    routes = Blueprint("atelier", __name__, url_prefix="/api/atelier/<projet>")

    @routes.url_value_preprocessor
    def projet_connu(_, valeurs):
        if valeurs["projet"] not in projets:
            abort(404)

    def executer(operation):
        try:
            return operation()
        except Refus as erreur:
            return jsonify(erreur=str(erreur)), 409
        except OSError as erreur:
            return jsonify(erreur=f"Opération impossible : {erreur}"), 500

    def servir(fichier: Path, mime: str, **options):
        reponse = send_file(fichier.resolve(), mimetype=mime, conditional=True, max_age=0, **options)
        reponse.headers["X-Content-Type-Options"] = "nosniff"
        reponse.headers["Content-Security-Policy"] = "sandbox; default-src 'none'"
        return reponse

    @routes.get("")
    def liste(projet):
        a = request.args
        categorie = a.get("categorie", "3d")
        if categorie not in CATEGORIES.values():
            abort(400)
        return executer(lambda: jsonify(atelier.lister(
            projet, categorie, a.get("texte", ""), a.get("licence", ""), a.get("dossier", ""), a.get("format", ""),
            a.get("page", 1, type=int), a.get("par_page", 8, type=int), a.get("tout") == "1",
            a.get("actualiser") == "1")))

    @routes.get("/asset/<identifiant>")
    def un_asset(projet, identifiant):
        return executer(lambda: jsonify(atelier.asset(projet, identifiant)[0]))

    @routes.get("/modele/<identifiant>")
    def modele(projet, identifiant):
        def lire():
            asset, fichier = atelier.asset(projet, identifiant)
            if asset["extension"] not in MODELES:
                abort(404)
            return servir(fichier, MODELES[asset["extension"]])
        return executer(lire)

    @routes.get("/modele/<identifiant>/dependance")
    def dependance(projet, identifiant):
        return executer(lambda: servir(atelier.dependance(projet, identifiant, request.args.get("uri", "")),
                                       "application/octet-stream"))

    @routes.get("/variantes")
    def variantes(projet):
        return jsonify(variantes=atelier.variantes(projet))

    @routes.post("/variantes")
    def enregistrer(projet):
        corps = request.get_json(silent=True)
        if not isinstance(corps, dict) or not isinstance(corps.get("asset"), str):
            abort(400)
        return executer(lambda: jsonify(atelier.enregistrer(
            projet, corps["asset"], corps.get("nom"), corps.get("reglage"), str(corps.get("variante") or ""))))

    @routes.delete("/variantes/<variante>")
    def supprimer(projet, variante):
        return executer(lambda: jsonify(atelier.supprimer(projet, variante)))

    @routes.get("/variantes/<variante>/copie")
    def copie(projet, variante):
        def lire():
            trouvee = next((v for v in atelier.variantes(projet) if v["id"] == variante and v.get("copie")), None)
            if trouvee is None or not atelier.copie(projet, variante).is_file():
                abort(404)
            nom = re.sub(r"[^\w-]+", "_", trouvee["nom"]).strip("_") or variante
            return servir(atelier.copie(projet, variante), "image/png",
                          as_attachment=request.args.get("telecharger") == "1", download_name=f"{nom}.png")
        return executer(lire)

    app.register_blueprint(routes)
