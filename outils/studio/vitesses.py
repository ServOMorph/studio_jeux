"""Vitesse reglable par agent et par groupe, dans donnees/vitesses.json."""
import json
import math
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from orchestrateur import noms_agents
from quotas import RYTHMES, ecrire_rythme, lire_pilote, lire_quotas, lire_rythme
from stockage import ecrire_json

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

DONNEES = Path(__file__).resolve().parent / "donnees"
REPERE = "repere"
HERITE = "herite"
GENERALES = RYTHMES + (REPERE,)
CONSIGNES = GENERALES + (HERITE,)
NOM_MAX = 60
MARGE_REPERE = 2
ECART_ACCELERER = 10
DUREE_FENETRE = timedelta(hours=5)
MOIS_ANGLAIS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
GROUPES_DEFAUT = (
    ("appli", "Appli", ["codeur", "testeur", "design", "documentation"]),
    ("jeux", "Jeux", ["nuit_cendree", "ia_life"]),
    ("recherche", "Recherche", ["recherche"]),
    ("delegues", "Délégués", ["opencode", "codex"]),
)


RACINE = Path(__file__).resolve().parents[2]
AUTRES_AGENTS = {"recherche": "RECHERCHE", "opencode": "opencode", "codex": "codex",
                 "nuit_cendree": "NUIT CENDREE", "ia_life": "IA_LIFE"}


def _est_nombre(valeur) -> bool:
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur)


def rythme_repere(jauge, repere, marge: float = MARGE_REPERE) -> str:
    if not _est_nombre(jauge) or not _est_nombre(repere) or not _est_nombre(marge):
        return "ralenti"
    if jauge > repere + marge:
        return "stop"
    if jauge >= repere - marge:
        return "ralenti"
    if jauge >= repere - ECART_ACCELERER:
        return "normal"
    return "boost"


def _maintenant() -> datetime:
    return datetime.now().astimezone()


def _instant(maintenant) -> datetime | None:
    if maintenant is None:
        return _maintenant()
    if isinstance(maintenant, datetime):
        return maintenant
    if _est_nombre(maintenant):
        return datetime.fromtimestamp(float(maintenant)).astimezone()
    return None


def _offset_paris(date_naive: datetime) -> timezone:
    mars = datetime(date_naive.year, 3, 31)
    mars -= timedelta(days=(mars.weekday() + 1) % 7)
    octobre = datetime(date_naive.year, 10, 31)
    octobre -= timedelta(days=(octobre.weekday() + 1) % 7)
    ete = mars.replace(hour=1) <= date_naive < octobre.replace(hour=1)
    return timezone(timedelta(hours=2 if ete else 1))


def _localiser(date_naive: datetime, nom_zone: str | None, maintenant: datetime) -> datetime | None:
    if nom_zone:
        if ZoneInfo is not None:
            try:
                return date_naive.replace(tzinfo=ZoneInfo(nom_zone))
            except (KeyError, ValueError, OSError):
                pass
        if nom_zone == "Europe/Paris":
            return date_naive.replace(tzinfo=_offset_paris(date_naive))
        return None
    if maintenant.tzinfo is not None:
        return date_naive.replace(tzinfo=maintenant.tzinfo)
    return date_naive


def _heure_anglaise(morceau: str, maintenant: datetime) -> datetime | None:
    motif = re.compile(
        r"^(?P<mois>[A-Za-z]{3,9})\s+(?P<jour>\d{1,2}),?\s+"
        r"(?P<heure>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<ampm>am|pm)?\s*"
        r"(?:\((?P<zone>[^()]+)\))?$",
        re.IGNORECASE,
    )
    trouve = motif.match(morceau)
    if not trouve:
        return None
    mois = MOIS_ANGLAIS.get(trouve.group("mois")[:3].lower())
    if mois is None:
        return None
    heure = int(trouve.group("heure"))
    minute = int(trouve.group("minute") or 0)
    ampm = (trouve.group("ampm") or "").lower()
    if ampm:
        if not 1 <= heure <= 12:
            return None
        heure = heure % 12 + (12 if ampm == "pm" else 0)
    elif not 0 <= heure <= 23:
        return None
    if not 0 <= minute <= 59:
        return None
    try:
        naive = datetime(maintenant.year, mois, int(trouve.group("jour")), heure, minute)
    except ValueError:
        return None
    zone = trouve.group("zone")
    return _localiser(naive, zone.strip() if zone else None, maintenant)


def _heure_courte(morceau: str, maintenant: datetime) -> datetime | None:
    trouve = re.match(r"^(?P<jour>\d{1,2})/(?P<mois>\d{1,2})\s+(?P<heure>\d{1,2})[:h](?P<minute>\d{2})$", morceau)
    if not trouve:
        return None
    try:
        naive = datetime(maintenant.year, int(trouve.group("mois")), int(trouve.group("jour")),
                         int(trouve.group("heure")), int(trouve.group("minute")))
    except ValueError:
        return None
    return _localiser(naive, None, maintenant)


def _lire_remise(texte: str, maintenant: datetime) -> datetime | None:
    iso = texte[:-1] + "+00:00" if texte.endswith(("Z", "z")) else texte
    try:
        return datetime.fromisoformat(iso)
    except ValueError:
        pass
    return _heure_anglaise(texte, maintenant) or _heure_courte(texte, maintenant)


def repere_5h(remise_a_zero, maintenant=None) -> float | None:
    if not isinstance(remise_a_zero, str) or not remise_a_zero.strip():
        return None
    instant = _instant(maintenant)
    if instant is None:
        return None
    fin = _lire_remise(remise_a_zero.strip(), instant)
    if fin is None:
        return None
    if fin.tzinfo is None and instant.tzinfo is not None:
        fin = fin.replace(tzinfo=instant.tzinfo)
    elif fin.tzinfo is not None and instant.tzinfo is None:
        instant = instant.replace(tzinfo=fin.tzinfo)
    debut = fin - DUREE_FENETRE
    if instant <= debut:
        return 0.0
    if instant >= fin:
        return 100.0
    secondes = (instant - debut).total_seconds()
    return round(secondes / DUREE_FENETRE.total_seconds() * 100, 2)


def _service_quotas(quotas, nom: str) -> dict | None:
    if not isinstance(quotas, dict):
        return None
    services = quotas.get("services")
    if isinstance(services, list):
        for service in services:
            if isinstance(service, dict) and service.get("nom") == nom:
                return service
        return None
    if isinstance(services, dict):
        service = services.get(nom)
        return service if isinstance(service, dict) else None
    return None


def infos_repere5h(quotas=None, maintenant=None) -> dict:
    if quotas is None:
        quotas = lire_quotas()
    service = _service_quotas(quotas, "claude")
    mesures = service.get("mesures") if isinstance(service, dict) else None
    mesure = mesures.get("5h") if isinstance(mesures, dict) else None
    mesure = mesure if isinstance(mesure, dict) else {}
    jauge = mesure.get("pourcent")
    jauge = jauge if _est_nombre(jauge) else None
    repere = repere_5h(mesure.get("remise_a_zero"), maintenant)
    frais = isinstance(quotas, dict) and not bool(quotas.get("perime"))
    ecart = round(jauge - repere, 2) if jauge is not None and repere is not None else None
    rythme = rythme_repere(jauge if frais else None, repere)
    return {"jauge": jauge, "repere": repere, "ecart": ecart, "rythme": rythme, "frais": frais}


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
    admises = CONSIGNES if avec_herite else GENERALES
    if not isinstance(valeur, str) or valeur not in admises:
        raise ValueError("Consigne de vitesse inconnue.")
    return valeur


def _nom(valeur) -> str:
    if not isinstance(valeur, str) or not valeur.strip() or len(valeur.strip()) > NOM_MAX:
        raise ValueError("Nom de groupe invalide.")
    return " ".join(valeur.split())


def _normaliser(valeur, donnees: Path) -> dict:
    general = lire_rythme(donnees)
    pilote = lire_pilote() is not None
    if not isinstance(valeur, dict):
        return {"general": general, "groupes": _groupes_defaut(), "agents": {}, "pilote": pilote}
    if not pilote and isinstance(valeur.get("general"), str) and valeur["general"] in GENERALES:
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
            if isinstance(alias, str) and isinstance(consigne, str) and consigne in GENERALES:
                agents[alias] = consigne
    return {"general": general, "groupes": groupes, "agents": agents, "pilote": pilote}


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
    ecrire_json(chemin_vitesses(dossier), {cle: valeur[cle] for cle in ("general", "groupes", "agents")})
    if valeur["general"] in RYTHMES:
        ecrire_rythme(dossier, valeur["general"])


def consigne_effective(configuration: dict, alias: str, connus: dict, contexte_repere=None) -> tuple[str, str]:
    general = configuration["general"]
    if general == "stop":
        return "stop", "general"
    if alias not in connus:
        retenue, origine = general, "general"
    else:
        propre = configuration["agents"].get(alias)
        if propre in GENERALES:
            retenue, origine = propre, "agent"
        else:
            retenue, origine = general, "general"
            for groupe in configuration["groupes"]:
                if alias in groupe["agents"] and groupe["consigne"] in GENERALES:
                    retenue, origine = groupe["consigne"], "groupe"
                    break
    if retenue == REPERE:
        infos = contexte_repere if isinstance(contexte_repere, dict) else infos_repere5h()
        retenue = infos["rythme"]
    if configuration.get("pilote") and general in RYTHMES and retenue in RYTHMES \
            and RYTHMES.index(retenue) > RYTHMES.index(general):
        return general, "general"
    return retenue, origine


def lire_vitesse(donnees: Path | str, alias: str) -> str:
    return consigne_effective(lire_donnees(donnees), alias, reglables(donnees))[0]


def _connus(agents: list[str], connus: dict) -> list[str]:
    return [alias for alias in agents if alias in connus]


def vue(donnees: Path | str = DONNEES, quotas=None, maintenant=None) -> dict:
    configuration = lire_donnees(donnees)
    connus = reglables(donnees)
    infos = infos_repere5h(quotas, maintenant)
    groupes = [{"id": g["id"], "nom": g["nom"], "agents": _connus(g["agents"], connus), "consigne": g["consigne"]}
               for g in configuration["groupes"]]
    fiches = []
    for alias, nom in connus.items():
        consigne, origine = consigne_effective(configuration, alias, connus, infos)
        groupe = next((g["id"] for g in configuration["groupes"] if alias in g["agents"]), None)
        fiches.append({"alias": alias, "nom": nom, "consigne": consigne, "origine": origine,
                       "propre": configuration["agents"].get(alias, HERITE), "groupe": groupe})
    return {"general": configuration["general"], "groupes": groupes, "agents": fiches, "repere5h": infos,
            "pilote": lire_pilote()}


def regler_general(donnees: Path | str, valeur: str) -> None:
    configuration = lire_donnees(donnees)
    if configuration["pilote"]:
        raise PermissionError("Le rythme général est donné par Tableau de bord.")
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
        except PermissionError as erreur:
            return jsonify(erreur=str(erreur)), 409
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
