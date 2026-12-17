import subprocess
import threading
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request, send_file

from assets import CATEGORIES, TYPES_MIME, Assets, Refus

VISIONNEUSE = Path(__file__).resolve().parent / "visionneuse"
GODOT = "D:/Godot/godot.exe"
DELAI_VIGNETTE = 60


class Visionneuse:
    def __init__(self, godot: str = GODOT, projet: Path = VISIONNEUSE, lancer=subprocess.Popen):
        self.base = [godot, "--path", str(projet)]
        self.lancer = lancer
        self.fenetre = None
        self.vignette = threading.Lock()

    def ouvrir(self, modele: Path, reglage: dict | None, reglages: Path, cle: str) -> None:
        if self.fenetre is not None and self.fenetre.poll() is None:
            raise Refus("La visionneuse est déjà ouverte : fermez sa fenêtre d'abord.")
        reglages.parent.mkdir(parents=True, exist_ok=True)
        self.fenetre = self.lancer(self.base + ["--", f"--modele={modele}", *self._reglage(reglage),
                                                f"--reglages={reglages}", f"--cle={cle}"])

    def capturer(self, modele: Path, reglage: dict | None, image: Path) -> None:
        if not self.vignette.acquire(blocking=False):
            raise Refus("Une vignette est déjà en cours.")
        try:
            image.parent.mkdir(parents=True, exist_ok=True)
            processus = self.lancer(self.base + ["--resolution", "384x288", "--", f"--modele={modele}",
                                                 *self._reglage(reglage), f"--capture={image}"])
            try:
                code = processus.wait(timeout=DELAI_VIGNETTE)
            except subprocess.TimeoutExpired:
                processus.kill()
                processus.wait()
                raise Refus("La visionneuse n'a pas rendu la vignette à temps.")
            if code != 0 or not image.is_file():
                raise Refus("Aperçu non pris en charge pour ce fichier.")
        finally:
            self.vignette.release()

    @staticmethod
    def _reglage(reglage: dict | None) -> list[str]:
        if not reglage:
            return []
        return [f"--echelle={reglage['echelle']}", "--rotation=" + ",".join(str(r) for r in reglage["rotation"])]


def brancher_assets(app: Flask, projets: dict, donnees: Path, jeux: Path, visionneuse: Visionneuse | None = None) -> None:
    assets = Assets(projets, donnees, jeux)
    visionneuse = visionneuse or Visionneuse()
    routes = Blueprint("assets", __name__)

    def projet_connu(identifiant: str) -> str:
        if identifiant not in projets:
            abort(404)
        return identifiant

    def saisie(cle: str) -> str:
        corps = request.get_json(silent=True)
        valeur = corps.get(cle) if isinstance(corps, dict) else None
        if not isinstance(valeur, str) or not valeur:
            abort(400)
        return valeur

    def executer(operation):
        try:
            return jsonify(operation())
        except Refus as erreur:
            return jsonify(erreur=str(erreur)), 409
        except OSError as erreur:
            return jsonify(erreur=f"Opération impossible : {erreur}"), 500

    @routes.get("/api/assets")
    def resume():
        return jsonify(projets=[{"id": i, "nom": p.get("nom", i)} for i, p in projets.items()],
                       destinations=assets.destinations())

    @routes.get("/api/assets/<identifiant>")
    def liste(identifiant):
        projet_connu(identifiant)
        categorie = request.args.get("categorie", "3d")
        if categorie not in CATEGORIES.values():
            abort(400)
        return executer(lambda: assets.lister(
            identifiant, categorie, request.args.get("filtre", ""), request.args.get("page", 1, type=int),
            actualiser=request.args.get("actualiser") == "1", tout=request.args.get("tout") == "1"))

    @routes.get("/api/assets/<identifiant>/fichier/<ident>")
    def media(identifiant, ident):
        projet_connu(identifiant)
        try:
            asset, fichier = assets.media(identifiant, ident)
        except Refus:
            abort(404)
        reponse = send_file(fichier.resolve(), mimetype=TYPES_MIME[asset["extension"]], conditional=True, max_age=0)
        reponse.headers["X-Content-Type-Options"] = "nosniff"
        reponse.headers["Content-Security-Policy"] = "sandbox; default-src 'none'; style-src 'unsafe-inline'"
        return reponse

    @routes.post("/api/assets/<identifiant>/planche")
    def planche(identifiant):
        projet_connu(identifiant)
        ident = saisie("id")
        corps = request.get_json()
        return executer(lambda: assets.regler_planche(identifiant, ident, corps.get("planche")))

    @routes.post("/api/assets/<identifiant>/voir")
    def voir(identifiant):
        projet_connu(identifiant)
        chemin = saisie("chemin")

        def ouvrir():
            asset, fichier = assets.trouver(identifiant, chemin)
            if not asset["apercu"]:
                raise Refus("Aperçu non pris en charge pour ce format.")
            visionneuse.ouvrir(fichier, asset["reglage"], assets.fichier_reglages(identifiant), asset["chemin"])
            return {"ok": True}
        return executer(ouvrir)

    @routes.post("/api/assets/<identifiant>/vignette")
    def creer_vignette(identifiant):
        projet_connu(identifiant)
        chemin = saisie("chemin")

        def capturer():
            asset, fichier = assets.trouver(identifiant, chemin)
            if not asset["apercu"]:
                raise Refus("Aperçu non pris en charge pour ce format.")
            if asset["contenu"]:
                raise Refus(f"Pas de vignette : {asset['contenu']}.")
            visionneuse.capturer(fichier, asset["reglage"], assets.vignette(identifiant, asset))
            return {"ok": True}
        return executer(capturer)

    @routes.get("/api/assets/<identifiant>/vignette")
    def image_vignette(identifiant):
        projet_connu(identifiant)
        try:
            asset, _ = assets.trouver(identifiant, request.args.get("chemin", ""))
        except Refus:
            abort(404)
        image = assets.vignette(identifiant, asset)
        if not image.is_file():
            abort(404)
        return send_file(image.resolve(), mimetype="image/png", max_age=0)

    @routes.post("/api/assets/<identifiant>/reglage")
    def regler(identifiant):
        projet_connu(identifiant)
        chemin = saisie("chemin")
        corps = request.get_json()
        return executer(lambda: assets.regler(identifiant, chemin, corps.get("reglage")))

    @routes.post("/api/assets/<identifiant>/import")
    def importer(identifiant):
        projet_connu(identifiant)
        chemin, jeu = saisie("chemin"), saisie("jeu")
        return executer(lambda: assets.preparer_import(identifiant, chemin, jeu))

    app.register_blueprint(routes)
