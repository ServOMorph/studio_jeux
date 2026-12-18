"""Quotas des services et consigne de rythme du studio."""
import http.client
import json
import math
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from flask import Blueprint, Flask, abort, jsonify, request

from stockage import ecrire_json

SOURCE = "http://127.0.0.1:4000/api/quotas"
CHEMIN_ETAT = Path.home() / ".codex" / "quotas_etat.json"
ETAT_RYTHME = Path.home() / ".codex" / "etat_rythme.json"
NIVEAUX = {"ACCELERER": "boost", "NORMAL": "normal", "RALENTIR": "ralenti", "ARRETER": "stop", "RESERVE": "stop"}
VALIDITE_PILOTE = 1200
DONNEES = Path(__file__).resolve().parent / "donnees"
DELAI = 1.5
FRAICHEUR = 20 * 60
TAILLE_MAX = 512 * 1024
SERVICES = ("claude", "opencode", "codex", "agy")
MESURES = ("5h", "semaine", "fable", "mois")
RYTHMES = ("stop", "ralenti", "normal", "boost")
RYTHME_DEFAUT = "normal"
INCONNU = "inconnu"
HOTES_LOCAUX = {"127.0.0.1", "localhost", "::1"}


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _url_locale(url) -> bool:
    if not isinstance(url, str) or not url:
        return False
    try:
        morceaux = urlsplit(url)
        morceaux.port
    except ValueError:
        return False
    return morceaux.scheme in ("http", "https") and morceaux.hostname in HOTES_LOCAUX


def _lire_source(url: str, delai: float) -> dict | None:
    if not _url_locale(url):
        return None
    ouvreur = urllib.request.build_opener(urllib.request.ProxyHandler({}), _SansRedirection())
    requete = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    try:
        with ouvreur.open(requete, timeout=delai) as reponse:
            if getattr(reponse, "status", 200) != 200:
                return None
            brut = reponse.read(TAILLE_MAX + 1)
    except (OSError, ValueError, http.client.HTTPException, urllib.error.URLError):
        return None
    if len(brut) > TAILLE_MAX:
        return None
    try:
        valeur = json.loads(brut.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        return None
    return valeur if isinstance(valeur, dict) else None


def _lire_fichier(chemin: Path) -> tuple[dict | None, float | None]:
    try:
        stat = chemin.stat()
        texte = chemin.read_text(encoding="utf-8-sig")
    except OSError:
        return None, None
    try:
        valeur = json.loads(texte)
    except ValueError:
        return None, None
    return (valeur if isinstance(valeur, dict) else None), stat.st_mtime


def _nombre(valeur) -> float | int | None:
    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur):
        return valeur
    return None


def _texte(valeur) -> str | None:
    if isinstance(valeur, str) and valeur.strip():
        return valeur
    return None


def _services_bruts(donnees: dict | None) -> dict[str, dict]:
    if not isinstance(donnees, dict):
        return {}
    source = donnees.get("services")
    trouves: dict[str, dict] = {}
    if isinstance(source, list):
        for element in source:
            if not isinstance(element, dict):
                continue
            nom = element.get("nom")
            if isinstance(nom, str) and nom.strip().lower() in SERVICES:
                trouves.setdefault(nom.strip().lower(), element)
    else:
        table = source if isinstance(source, dict) else donnees
        for nom, element in table.items():
            if isinstance(nom, str) and nom.strip().lower() in SERVICES and isinstance(element, dict):
                trouves.setdefault(nom.strip().lower(), element)
    return trouves


def _normaliser_service(nom: str, element: dict | None) -> dict:
    if not isinstance(element, dict):
        return {"nom": nom, "niveau": INCONNU, "erreur": None,
                "mesures": {cle: {"pourcent": None, "remise_a_zero": None} for cle in MESURES}}
    niveau = _texte(element.get("niveau"))
    niveau = niveau.strip() if niveau else INCONNU
    erreur = _texte(element.get("erreur"))
    if niveau.upper() == "ECHEC":
        return {"nom": nom, "niveau": niveau, "erreur": erreur or INCONNU, "mesures": {}}
    mesures = element.get("mesures") if isinstance(element.get("mesures"), dict) else {}
    normalisees = {}
    for cle in MESURES:
        mesure = mesures.get(cle)
        if isinstance(mesure, dict):
            normalisees[cle] = {"pourcent": _nombre(mesure.get("pourcent")),
                                "remise_a_zero": _texte(mesure.get("remise_a_zero"))}
        else:
            normalisees[cle] = {"pourcent": None, "remise_a_zero": None}
    return {"nom": nom, "niveau": niveau, "erreur": erreur, "mesures": normalisees}


def _age_releve(releve, instant: float) -> float | None:
    if isinstance(releve, (int, float)) and not isinstance(releve, bool) and math.isfinite(releve):
        horodatage = float(releve) / 1000 if abs(releve) > 1e12 else float(releve)
        return max(0.0, instant - horodatage)
    if isinstance(releve, str) and releve.strip():
        texte = releve.strip()
        if texte.endswith("Z"):
            texte = texte[:-1] + "+00:00"
        try:
            date = datetime.fromisoformat(texte)
        except ValueError:
            return None
        try:
            horodatage = date.timestamp()
        except (OSError, OverflowError, ValueError):
            return None
        return max(0.0, instant - horodatage)
    return None


def lire_quotas(url: str | None = None, chemin_etat: Path | str | None = None,
                delai: float | None = None, maintenant: float | None = None) -> dict:
    source = SOURCE if url is None else url
    chemin = CHEMIN_ETAT if chemin_etat is None else Path(chemin_etat)
    attente = DELAI if delai is None else delai
    instant = time.time() if maintenant is None else float(maintenant)
    donnees = _lire_source(source, attente)
    mtime = None
    if donnees is None:
        donnees, mtime = _lire_fichier(chemin)
    bruts = _services_bruts(donnees)
    releve = None
    age = None
    if donnees is not None:
        brut_releve = donnees.get("releve")
        if isinstance(brut_releve, (str, int, float)) and not isinstance(brut_releve, bool):
            releve = brut_releve
        age = _nombre(donnees.get("ageSecondes"))
        if age is not None:
            age = max(0.0, float(age))
        else:
            age = _age_releve(releve, instant)
        if age is None and mtime is not None:
            age = max(0.0, instant - mtime)
    perime = age is not None and age > FRAICHEUR
    return {
        "services": [_normaliser_service(nom, bruts.get(nom)) for nom in SERVICES],
        "releve": releve,
        "ageSecondes": age,
        "perime": perime,
    }


def lire_pilote(chemin: Path | str | None = None, maintenant: float | None = None) -> dict | None:
    """Niveau Claude donne par Tableau de bord ; None si le pilotage est coupe. Releve absent ou perime : RESERVE."""
    chemin = ETAT_RYTHME if chemin is None else chemin
    if chemin is None:
        return None
    instant = time.time() if maintenant is None else float(maintenant)
    donnees, _ = _lire_fichier(Path(chemin))
    niveau, releve, perime = "RESERVE", None, True
    if isinstance(donnees, dict):
        releve = _texte(donnees.get("releve"))
        valide = _nombre(donnees.get("valide_s")) or VALIDITE_PILOTE
        age = _age_releve(releve, instant)
        lu = donnees.get("niveaux", {}).get("claude") if isinstance(donnees.get("niveaux"), dict) else None
        if age is not None and age <= valide and lu in NIVEAUX:
            niveau, perime = lu, False
    return {"niveau": niveau, "consigne": NIVEAUX[niveau], "releve": releve, "perime": perime}


def chemin_rythme(donnees: Path | str) -> Path:
    return Path(donnees) / "rythme.json"


def lire_rythme(donnees: Path | str = DONNEES) -> str:
    pilote = lire_pilote()
    if pilote is not None:
        return pilote["consigne"]
    try:
        valeur = json.loads(chemin_rythme(donnees).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return RYTHME_DEFAUT
    if isinstance(valeur, dict):
        valeur = valeur.get("consigne")
    return valeur if isinstance(valeur, str) and valeur in RYTHMES else RYTHME_DEFAUT


def ecrire_rythme(donnees: Path | str, valeur: str) -> None:
    if not isinstance(valeur, str) or valeur not in RYTHMES:
        raise ValueError("Consigne de rythme inconnue.")
    ecrire_json(chemin_rythme(donnees), {"consigne": valeur})


def brancher_quotas(app: Flask, donnees: Path, url: str | None = None,
                    chemin_etat: Path | str | None = None, delai: float | None = None) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("quotas", __name__)

    @routes.get("/api/quotas")
    def quotas():
        return jsonify(lire_quotas(url, chemin_etat, delai))

    @routes.get("/api/rythme")
    def rythme_lu():
        pilote = lire_pilote()
        return jsonify(consigne=lire_rythme(donnees), **({"pilote": pilote} if pilote else {}))

    @routes.post("/api/rythme")
    def rythme_ecrit():
        corps = request.get_json(silent=True)
        if isinstance(corps, str):
            valeur = corps
        elif isinstance(corps, dict):
            valeur = corps.get("consigne", corps.get("rythme"))
        else:
            valeur = None
        if not isinstance(valeur, str) or valeur not in RYTHMES:
            abort(400)
        if lire_pilote() is not None:
            return jsonify(erreur="Le rythme général est donné par Tableau de bord."), 409
        try:
            ecrire_rythme(donnees, valeur)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, consigne=valeur)

    app.register_blueprint(routes)
