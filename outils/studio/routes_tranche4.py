from flask import Blueprint, Flask, Response, abort, jsonify, request

from phases import charger, modes_projet
from voix import TEXTE_MAX, Portail, VoixIndisponible, VoixOccupee, lisible

SON_MAX = 10 * 1024 * 1024
LECTURE_MAX = 64 * 1024


def brancher(app: Flask, projets: dict, portail: Portail | None = None) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    portail = portail or Portail()
    routes = Blueprint("tranche4", __name__)

    def executer(operation):
        try:
            return operation()
        except VoixOccupee as erreur:
            return jsonify(erreur=str(erreur)), 409
        except VoixIndisponible as erreur:
            return jsonify(erreur=lisible(str(erreur))), 503

    @routes.get("/api/voix/etat")
    def etat_voix():
        return jsonify(portail.etat())

    @routes.post("/api/voix/transcrire")
    def transcrire():
        request.max_content_length = SON_MAX
        if request.mimetype != "audio/wav":
            abort(415)
        son = request.get_data()
        if len(son) < 44 or son[:4] != b"RIFF" or son[8:12] != b"WAVE":
            abort(400)
        return executer(lambda: jsonify(texte=portail.transcrire(son)))

    @routes.post("/api/voix/lire")
    def lire():
        request.max_content_length = LECTURE_MAX
        corps = request.get_json(silent=True)
        texte = corps.get("texte") if isinstance(corps, dict) else None
        if not isinstance(texte, str) or not texte.strip():
            abort(400)
        return executer(lambda: Response(portail.synthetiser(texte[:TEXTE_MAX * 4]), mimetype="audio/wav"))

    @routes.get("/api/studio")
    def studio():
        donnees = charger()
        jeux = [{"id": i, "nom": p.get("nom", i), "modes": modes_projet(p, donnees)} for i, p in projets.items()]
        return jsonify(**donnees, jeux=jeux)

    app.register_blueprint(routes)
