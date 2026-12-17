"""Vitesse reglable par agent et par groupe, dans donnees/vitesses.json."""
import json
import re
import unicodedata
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from orchestrateur import noms_agents
from quotas import RYTHMES, ecrire_rythme, lire_rythme
from stockage import ecrire_json

DONNEES = Path(__file__).resolve().parent / "donnees"
HERITE = "herite"
CONSIGNES = RYTHMES + (HERITE,)
NOM_MAX = 60
GROUPES_DEFAUT = (
    ("appli", "Appli", ["codeur", "testeur", "design", "documentation"]),
    ("jeux", "Jeux", ["nuit_cendree", "ia_life"]),
    ("recherche", "Recherche", ["recherche"]),
    ("delegues", "Délégués", ["opencode", "codex"]),
)


RACINE = Path(__file__).resolve().parents[2]
AUTRES_AGENTS = {"recherche": "RECHERCHE", "opencode": "opencode", "codex": "codex",
                 "nuit_cendree": "NUIT CENDREE", "ia_life": "IA_LIFE"}


def reglables(donnees: Path | str = DONNEES) -> dict[str, str]:
    noms = noms_agents(RACINE, Path(donnees))
    for alias, nom in AUTRES_AGENTS.items():
        noms.setdefault(alias, nom)
    return noms


def chemin_vitesses(donnees: Path | str) -> Path:
    return Path(donnees) / "vitesses.json"


def _groupes_defaut() -> list[dict]:
    return [{"id": identifiant, "nom": nom, "agents": list(agents), "consigne": HERITE}
            for identifiant, nom, agents in GROUPES_DEFAUT]


def _consigne(valeur, avec_herite: bool = True) -> str:
    if isinstance(valeur, str) and valeur == "hérite":
        valeur = HERITE
    admises = CONSIGNES if avec_herite else RYTHMES
    if not isinstance(valeur, str) or valeur not in admises:
        raise ValueError("Consigne de vitesse inconnue.")
    return valeur


def _nom(valeur) -> str:
    if not isinstance(valeur, str) or not valeur.strip() or len(valeur.strip()) > NOM_MAX:
        raise ValueError("Nom de groupe invalide.")
    return " ".join(valeur.split())


def _normaliser(valeur, donnees: Path) -> dict:
    general = lire_rythme(donnees)
    if not isinstance(valeur, dict):
        return {"general": general, "groupes": _groupes_defaut(), "agents": {}}
    if isinstance(valeur.get("general"), str) and valeur["general"] in RYTHMES:
        general = valeur["general"]
    groupes = []
    if isinstance(valeur.get("groupes"), list):
        vus = set()
        for groupe in valeur["groupes"]:
            if not isinstance(groupe, dict):
                continue
            identifiant, nom = groupe.get("id"), groupe.get("nom")
            if not isinstance(identifiant, str) or not identifiant.strip() or identifiant in vus:
                continue
            if not isinstance(nom, str) or not nom.strip():
                continue
            vus.add(identifiant)
            agents = groupe.get("agents")
            agents = list(dict.fromkeys(a for a in agents if isinstance(a, str) and a)) if isinstance(agents, list) else []
            consigne = groupe.get("consigne") if groupe.get("consigne") in CONSIGNES else HERITE
            groupes.append({"id": identifiant, "nom": nom.strip(), "agents": agents, "consigne": consigne})
    else:
        groupes = _groupes_defaut()
    agents = {}
    if isinstance(valeur.get("agents"), dict):
        for alias, consigne in valeur["agents"].items():
            if isinstance(alias, str) and isinstance(consigne, str) and consigne in RYTHMES:
                agents[alias] = consigne
    return {"general": general, "groupes": groupes, "agents": agents}


def lire_donnees(donnees: Path | str = DONNEES) -> dict:
    dossier = Path(donnees)
    try:
        valeur = json.loads(chemin_vitesses(dossier).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        valeur = None
    return _normaliser(valeur, dossier)


def ecrire_donnees(donnees: Path | str, valeur: dict) -> None:
    dossier = Path(donnees)
    _consigne(valeur.get("general"), avec_herite=False)
    ecrire_json(chemin_vitesses(dossier), valeur)
    ecrire_rythme(dossier, valeur["general"])


def consigne_effective(configuration: dict, alias: str, connus: dict) -> tuple[str, str]:
    general = configuration["general"]
    if general == "stop":
        return "stop", "general"
    if alias not in connus:
        return general, "general"
    propre = configuration["agents"].get(alias)
    if propre in RYTHMES:
        return propre, "agent"
    for groupe in configuration["groupes"]:
        if alias in groupe["agents"] and groupe["consigne"] in RYTHMES:
            return groupe["consigne"], "groupe"
    return general, "general"


def lire_vitesse(donnees: Path | str, alias: str) -> str:
    return consigne_effective(lire_donnees(donnees), alias, reglables(donnees))[0]


def _connus(agents: list[str], connus: dict) -> list[str]:
    return [alias for alias in agents if alias in connus]


def vue(donnees: Path | str = DONNEES) -> dict:
    configuration = lire_donnees(donnees)
    connus = reglables(donnees)
    groupes = [{"id": g["id"], "nom": g["nom"], "agents": _connus(g["agents"], connus), "consigne": g["consigne"]}
               for g in configuration["groupes"]]
    fiches = []
    for alias, nom in connus.items():
        consigne, origine = consigne_effective(configuration, alias, connus)
        groupe = next((g["id"] for g in configuration["groupes"] if alias in g["agents"]), None)
        fiches.append({"alias": alias, "nom": nom, "consigne": consigne, "origine": origine,
                       "propre": configuration["agents"].get(alias, HERITE), "groupe": groupe})
    return {"general": configuration["general"], "groupes": groupes, "agents": fiches}


def regler_general(donnees: Path | str, valeur: str) -> None:
    configuration = lire_donnees(donnees)
    configuration["general"] = _consigne(valeur, avec_herite=False)
    ecrire_donnees(donnees, configuration)


def _trouver_groupe(configuration: dict, identifiant: str) -> dict:
    groupe = next((g for g in configuration["groupes"] if g["id"] == identifiant), None)
    if groupe is None:
        raise KeyError(identifiant)
    return groupe


def regler_groupe(donnees: Path | str, identifiant: str, valeur: str) -> None:
    configuration = lire_donnees(donnees)
    consigne = _consigne(valeur)
    _trouver_groupe(configuration, identifiant)["consigne"] = consigne
    ecrire_donnees(donnees, configuration)


def _alias(alias, donnees) -> str:
    if not isinstance(alias, str) or alias not in reglables(donnees):
        raise ValueError("Agent inconnu.")
    return alias


def regler_agent(donnees: Path | str, alias: str, valeur: str) -> None:
    alias = _alias(alias, donnees)
    configuration = lire_donnees(donnees)
    consigne = _consigne(valeur)
    if consigne == HERITE:
        configuration["agents"].pop(alias, None)
    else:
        configuration["agents"][alias] = consigne
    ecrire_donnees(donnees, configuration)


def _identifiant_libre(configuration: dict, nom: str) -> str:
    base = unicodedata.normalize("NFD", nom).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-") or "groupe"
    pris = {g["id"] for g in configuration["groupes"]}
    identifiant = base
    numero = 2
    while identifiant in pris:
        identifiant = f"{base}-{numero}"
        numero += 1
    return identifiant


def creer_groupe(donnees: Path | str, nom: str, agents=None) -> dict:
    configuration = lire_donnees(donnees)
    nom = _nom(nom)
    if agents is None:
        liste = []
    elif isinstance(agents, list) and all(isinstance(a, str) for a in agents):
        liste = _connus(list(dict.fromkeys(agents)), reglables(donnees))
    else:
        raise ValueError("Liste d'agents invalide.")
    groupe = {"id": _identifiant_libre(configuration, nom), "nom": nom, "agents": liste, "consigne": HERITE}
    configuration["groupes"].append(groupe)
    ecrire_donnees(donnees, configuration)
    return groupe


def renommer_groupe(donnees: Path | str, identifiant: str, nom: str) -> None:
    configuration = lire_donnees(donnees)
    groupe = _trouver_groupe(configuration, identifiant)
    groupe["nom"] = _nom(nom)
    ecrire_donnees(donnees, configuration)


def supprimer_groupe(donnees: Path | str, identifiant: str) -> None:
    configuration = lire_donnees(donnees)
    _trouver_groupe(configuration, identifiant)
    configuration["groupes"] = [g for g in configuration["groupes"] if g["id"] != identifiant]
    ecrire_donnees(donnees, configuration)


def deplacer_agent(donnees: Path | str, alias: str, identifiant: str | None) -> None:
    alias = _alias(alias, donnees)
    configuration = lire_donnees(donnees)
    cible = None
    if identifiant is not None:
        cible = _trouver_groupe(configuration, identifiant)
    for groupe in configuration["groupes"]:
        groupe["agents"] = [a for a in groupe["agents"] if a != alias]
    if cible is not None:
        cible["agents"].append(alias)
    ecrire_donnees(donnees, configuration)


def brancher_vitesses(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("vitesses", __name__, url_prefix="/api/vitesses")
    donnees = Path(donnees)

    def corps() -> dict:
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            abort(400)
        return valeur

    def enregistrer(operation):
        try:
            resultat = operation()
        except (ValueError, KeyError):
            abort(400)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, **({} if resultat is None else resultat))

    @routes.get("")
    def lire():
        return jsonify(vue(donnees))

    @routes.post("/general")
    def general():
        valeur = corps().get("consigne")
        return enregistrer(lambda: regler_general(donnees, valeur))

    @routes.post("/groupes")
    def creer():
        valeur = corps()
        return enregistrer(lambda: {"groupe": creer_groupe(donnees, valeur.get("nom"), valeur.get("agents"))})

    @routes.post("/groupes/<identifiant>/consigne")
    def consigne_groupe(identifiant):
        valeur = corps().get("consigne")
        return enregistrer(lambda: regler_groupe(donnees, identifiant, valeur))

    @routes.post("/groupes/<identifiant>/renommer")
    def renommer(identifiant):
        valeur = corps().get("nom")
        return enregistrer(lambda: renommer_groupe(donnees, identifiant, valeur))

    @routes.post("/groupes/<identifiant>/supprimer")
    def supprimer(identifiant):
        return enregistrer(lambda: supprimer_groupe(donnees, identifiant))

    @routes.post("/groupes/<identifiant>/agents")
    def ajouter_agent(identifiant):
        valeur = corps().get("agent")
        return enregistrer(lambda: deplacer_agent(donnees, valeur, identifiant))

    @routes.post("/agents/<alias>")
    def consigne_agent(alias):
        valeur = corps().get("consigne")
        return enregistrer(lambda: regler_agent(donnees, alias, valeur))

    @routes.post("/agents/<alias>/groupe")
    def groupe_agent(alias):
        valeur = corps().get("groupe")
        if valeur is not None and not isinstance(valeur, str):
            abort(400)
        return enregistrer(lambda: deplacer_agent(donnees, alias, valeur))

    app.register_blueprint(routes)
