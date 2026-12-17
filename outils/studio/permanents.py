"""Agents permanents : registre relu a chaque appel, etat repris de l'activite declaree."""
import json
from datetime import datetime, timedelta
from pathlib import Path

from flask import Blueprint, Flask, jsonify

from equipe import activites
from monde import ETATS as ETATS_ACTIVITE, SYNONYMES, sans_accent
from stockage import ecrire_json
from vitesses import lire_vitesse

RACINE = Path(__file__).resolve().parents[2]
REGISTRE = Path("_docs") / "agents_permanents.json"
MEMOIRE = "permanents.json"
DELAI_MUET = timedelta(minutes=10)
SIGNAL_MUET = "ne répond pas"


def _texte(valeur) -> str:
    return valeur.strip() if isinstance(valeur, str) else ""


def registre(racine: Path) -> tuple[list[dict], str | None]:
    try:
        texte = (Path(racine) / REGISTRE).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return [], "Registre des agents permanents introuvable."
    except OSError:
        return [], "Registre des agents permanents illisible."
    try:
        valeur = json.loads(texte)
    except ValueError:
        return [], "Registre des agents permanents illisible."
    agents = valeur.get("agents") if isinstance(valeur, dict) else None
    if not isinstance(agents, list):
        return [], "Registre des agents permanents illisible."
    retenus = []
    for entree in agents:
        if not isinstance(entree, dict):
            continue
        identifiant = entree.get("id")
        if not isinstance(identifiant, str) or not identifiant.strip():
            continue
        retenus.append({
            "id": identifiant.strip(),
            "nom": _texte(entree.get("nom")),
            "role": _texte(entree.get("role")),
            "dossier": _texte(entree.get("dossier")),
            "modele": _texte(entree.get("modele")),
            "actif": entree.get("actif") is True,
        })
    return retenus, None


def _lire_memoire(donnees: Path) -> dict[str, str]:
    try:
        valeur = json.loads((Path(donnees) / MEMOIRE).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    if not isinstance(valeur, dict):
        return {}
    return {cle: val for cle, val in valeur.items() if isinstance(cle, str) and isinstance(val, str)}


def _instant(texte, defaut):
    try:
        return datetime.fromisoformat(texte)
    except (TypeError, ValueError):
        return defaut


def liste(racine: Path, donnees: Path, maintenant: datetime | None = None) -> dict:
    maintenant = maintenant or datetime.now()
    agents, message = registre(racine)
    declarees = activites(donnees)
    memoire = _lire_memoire(donnees)
    change = False
    resultat = []
    for agent in agents:
        alias = agent["id"].lower()
        activite = declarees.get(SYNONYMES.get(alias, alias))
        activite = activite if isinstance(activite, dict) else {}
        declare = sans_accent(str(activite.get("etat", "")))
        etat = ETATS_ACTIVITE.get(declare, "inconnu") if agent["actif"] else "en réserve"
        depuis = _texte(activite.get("depuis")) or None
        tache = _texte(activite.get("tache")) or None
        signal = None
        if etat == "inconnu":
            debut = _instant(memoire.get(agent["id"]), None)
            if debut is None:
                debut = maintenant
                memoire[agent["id"]] = maintenant.isoformat(timespec="seconds")
                change = True
            if maintenant - debut >= DELAI_MUET:
                signal = SIGNAL_MUET
        elif agent["id"] in memoire:
            memoire.pop(agent["id"])
            change = True
        resultat.append({
            "id": agent["id"],
            "nom": agent["nom"],
            "role": agent["role"],
            "dossier": agent["dossier"],
            "modele": agent["modele"],
            "actif": agent["actif"],
            "etat": etat,
            "depuis": depuis,
            "tache": tache,
            "vitesse": lire_vitesse(donnees, agent["id"]),
            "signal": signal,
        })
    if change:
        try:
            ecrire_json(Path(donnees) / MEMOIRE, memoire)
        except OSError:
            pass
    return {"agents": resultat, "message": message}


def brancher_permanents(app: Flask, donnees: Path, racine: Path | None = None) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("permanents", __name__, url_prefix="/api/permanents")
    donnees = Path(donnees)
    racine = RACINE if racine is None else Path(racine)

    @routes.get("")
    def lire_permanents():
        return jsonify(liste(racine, donnees))

    app.register_blueprint(routes)
