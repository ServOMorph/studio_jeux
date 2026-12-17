"""Agent Consoles : parcours de connexion guides, etapes et schemas."""
import copy
import json
import re
import threading
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from stockage import ecrire_json

RESULTATS = ("a_faire", "ok", "bloque")
IDENTIFIANT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
NOTE_MAX = 500
TEXTE_MAX = 2000
TITRE_MAX = 120
FLECHE_MAX = 120
BOITES_MAX = 32
ETAPES_MAX = 64
COLONNES = 12
LIGNES = 6

DEFAUT = {'consoles': [{'id': 'playstation-3',
               'nom': 'PlayStation 3',
               'etat': 'a_configurer',
               'parcours': [{'id': 'zombies-a-deux',
                             'titre': 'Jouer à deux aux zombies',
                             'objectif': "La version PS3 de Black Ops III n'a pas d'écran partagé (page d'aide "
                                         'Activision) : choisir une autre solution.',
                             'etapes': [{'id': 'jeu',
                                         'titre': 'Lire la jaquette',
                                         'consigne': 'Est-ce Black Ops III, et la console est-elle une PS3 ? '
                                                     "Sinon, ce parcours ne s'applique pas.",
                                         'resultat': 'a_faire',
                                         'note': ''},
                                        {'id': 'verdict',
                                         'titre': 'Écran partagé impossible',
                                         'consigne': 'Arrêtez les essais de manette et de profil : aucun réglage '
                                                     'ne change ce résultat. La version PS3 ne propose que le '
                                                     "multijoueur et les zombies, et l'écran partagé est réservé à "
                                                     'la PS4, la Xbox One et le PC.',
                                         'schema': {'boites': [{'id': 'jeu',
                                                                'texte': 'Black Ops III sur PS3 ?',
                                                                'x': 0,
                                                                'y': 2},
                                                               {'id': 'non',
                                                                'texte': "Pas d'écran partagé",
                                                                'x': 4,
                                                                'y': 2},
                                                               {'id': 'ps4',
                                                                'texte': 'Version PS4',
                                                                'x': 9,
                                                                'y': 0},
                                                               {'id': 'autre',
                                                                'texte': 'Autre jeu PS3',
                                                                'x': 9,
                                                                'y': 2},
                                                               {'id': 'ligne',
                                                                'texte': 'Deux consoles en ligne',
                                                                'x': 9,
                                                                'y': 4}],
                                                    'fleches': [{'de': 'jeu', 'vers': 'non', 'texte': 'oui'},
                                                                {'de': 'non', 'vers': 'ps4', 'texte': ''},
                                                                {'de': 'non', 'vers': 'autre', 'texte': ''},
                                                                {'de': 'non', 'vers': 'ligne', 'texte': ''}]},
                                         'resultat': 'a_faire',
                                         'note': ''},
                                        {'id': 'ps4',
                                         'titre': 'Solution : version PS4',
                                         'consigne': "Black Ops III sur PS4 : la page Activision y réserve l'écran "
                                                     'partagé (avec Xbox One et PC).',
                                         'resultat': 'a_faire',
                                         'note': ''},
                                        {'id': 'autre-jeu',
                                         'titre': 'Solution : autre Call of Duty PS3',
                                         'consigne': 'Non vérifié à la source : World at War annonce une '
                                                     'coopération locale à deux ; Advanced Warfare (Exo Zombies) '
                                                     'un écran partagé avec le DLC Havoc. À confirmer avant tout '
                                                     'achat.',
                                         'resultat': 'a_faire',
                                         'note': ''},
                                        {'id': 'en-ligne',
                                         'titre': 'Solution : deux consoles en ligne',
                                         'consigne': 'Chacun sa console et son jeu. Hypothèse non vérifiée : '
                                                     'comptes PSN nécessaires, état des serveurs inconnu.',
                                         'resultat': 'a_faire',
                                         'note': ''}]}]}]}


def _texte(valeur, maximum: int, obligatoire: bool = True) -> str:
    if not isinstance(valeur, str):
        raise ValueError("Texte attendu.")
    texte = valeur.strip()
    if obligatoire and not texte:
        raise ValueError("Texte vide.")
    if len(texte) > maximum:
        raise ValueError("Texte trop long.")
    return texte


def _identifiant(valeur) -> str:
    if not isinstance(valeur, str) or not IDENTIFIANT.fullmatch(valeur):
        raise ValueError("Identifiant invalide.")
    return valeur


def _entier(valeur, minimum: int, maximum: int) -> int:
    if not isinstance(valeur, int) or isinstance(valeur, bool) or not minimum <= valeur <= maximum:
        raise ValueError("Position invalide.")
    return valeur


def schema_valide(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Schéma invalide.")
    boites_v, fleches_v = valeur.get("boites", []), valeur.get("fleches", [])
    if not isinstance(boites_v, list) or not isinstance(fleches_v, list):
        raise ValueError("Schéma invalide.")
    if len(boites_v) > BOITES_MAX or len(fleches_v) > BOITES_MAX:
        raise ValueError("Schéma trop grand.")
    boites, connus = [], set()
    for boite in boites_v:
        if not isinstance(boite, dict):
            raise ValueError("Boîte invalide.")
        identifiant = _identifiant(boite.get("id"))
        if identifiant in connus:
            raise ValueError("Boîte en double.")
        connus.add(identifiant)
        boites.append({"id": identifiant, "texte": _texte(boite.get("texte"), TITRE_MAX),
                       "x": _entier(boite.get("x"), 0, COLONNES - 1),
                       "y": _entier(boite.get("y"), 0, LIGNES - 1)})
    fleches = []
    for fleche in fleches_v:
        if not isinstance(fleche, dict):
            raise ValueError("Flèche invalide.")
        depart, arrivee = _identifiant(fleche.get("de")), _identifiant(fleche.get("vers"))
        if depart not in connus or arrivee not in connus:
            raise ValueError("Flèche vers une boîte inconnue.")
        fleches.append({"de": depart, "vers": arrivee,
                        "texte": _texte(fleche.get("texte", ""), FLECHE_MAX, obligatoire=False)})
    return {"boites": boites, "fleches": fleches}


def etape_valide(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Étape invalide.")
    resultat = valeur.get("resultat", "a_faire")
    if resultat not in RESULTATS:
        raise ValueError("Résultat invalide.")
    propre = {"id": _identifiant(valeur.get("id")),
              "titre": _texte(valeur.get("titre"), TITRE_MAX),
              "consigne": _texte(valeur.get("consigne"), TEXTE_MAX)}
    if valeur.get("schema") is not None:
        propre["schema"] = schema_valide(valeur.get("schema"))
    propre["resultat"] = resultat
    propre["note"] = _texte(valeur.get("note", ""), NOTE_MAX, obligatoire=False)
    return propre


def parcours_valide(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Parcours invalide.")
    etapes_v = valeur.get("etapes")
    if not isinstance(etapes_v, list) or not etapes_v or len(etapes_v) > ETAPES_MAX:
        raise ValueError("Étapes invalides.")
    etapes, vus = [], set()
    for brute in etapes_v:
        etape = etape_valide(brute)
        if etape["id"] in vus:
            raise ValueError("Étape en double.")
        vus.add(etape["id"])
        etapes.append(etape)
    return {"id": _identifiant(valeur.get("id")),
            "titre": _texte(valeur.get("titre"), TITRE_MAX),
            "objectif": _texte(valeur.get("objectif", ""), TEXTE_MAX, obligatoire=False),
            "etapes": etapes}


def console_valide(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Console invalide.")
    parcours_v = valeur.get("parcours", [])
    if not isinstance(parcours_v, list):
        raise ValueError("Parcours invalides.")
    parcours, vus = [], set()
    for brute in parcours_v:
        propre = parcours_valide(brute)
        if propre["id"] in vus:
            raise ValueError("Parcours en double.")
        vus.add(propre["id"])
        parcours.append(propre)
    return {"id": _identifiant(valeur.get("id")),
            "nom": _texte(valeur.get("nom"), TITRE_MAX),
            "etat": _texte(valeur.get("etat", "a_configurer"), 60, obligatoire=False) or "a_configurer",
            "parcours": parcours}


def normaliser(valeur) -> dict | None:
    if not isinstance(valeur, dict) or not isinstance(valeur.get("consoles"), list):
        return None
    consoles, vus = [], set()
    for brute in valeur["consoles"]:
        try:
            propre = console_valide(brute)
        except ValueError:
            continue
        if propre["id"] in vus:
            continue
        vus.add(propre["id"])
        consoles.append(propre)
    return {"consoles": consoles}


class Consoles:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "consoles.json"
        self.verrou = threading.Lock()

    def _lire(self) -> dict:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return copy.deepcopy(DEFAUT)
        propre = normaliser(valeur)
        return propre if propre is not None else copy.deepcopy(DEFAUT)

    def liste(self) -> dict:
        with self.verrou:
            return self._lire()

    def changer_etape(self, console: str, parcours: str, etape: str, resultat: str, note) -> dict | None:
        console, parcours, etape = _identifiant(console), _identifiant(parcours), _identifiant(etape)
        if resultat not in RESULTATS:
            raise ValueError("Résultat invalide.")
        propre_note = _texte(note if note is not None else "", NOTE_MAX, obligatoire=False)
        with self.verrou:
            donnees = self._lire()
            cible = next((c for c in donnees["consoles"] if c["id"] == console), None)
            if cible is None:
                return None
            chemin = next((p for p in cible["parcours"] if p["id"] == parcours), None)
            if chemin is None:
                return None
            pas = next((e for e in chemin["etapes"] if e["id"] == etape), None)
            if pas is None:
                return None
            pas["resultat"], pas["note"] = resultat, propre_note
            ecrire_json(self.fichier, donnees)
            return dict(pas)

    def deposer_parcours(self, console: str, valeur) -> dict | None:
        console = _identifiant(console)
        propre = parcours_valide(valeur)
        with self.verrou:
            donnees = self._lire()
            cible = next((c for c in donnees["consoles"] if c["id"] == console), None)
            if cible is None:
                return None
            cible["parcours"] = [p for p in cible["parcours"] if p["id"] != propre["id"]] + [propre]
            ecrire_json(self.fichier, donnees)
            return dict(propre)


def brancher_consoles(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("consoles", __name__, url_prefix="/api/consoles")
    jeu = Consoles(donnees)

    def corps() -> dict:
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            abort(400)
        return valeur

    @routes.get("")
    def lire():
        return jsonify(jeu.liste())

    @routes.post("/etape")
    def etape():
        valeur = corps()
        try:
            pas = jeu.changer_etape(valeur.get("console"), valeur.get("parcours"), valeur.get("etape"),
                                    valeur.get("resultat"), valeur.get("note"))
        except ValueError:
            abort(400)
        if pas is None:
            abort(404)
        return jsonify(ok=True, etape=pas)

    @routes.post("/parcours")
    def parcours():
        valeur = corps()
        try:
            depose = jeu.deposer_parcours(valeur.get("console"), valeur.get("parcours"))
        except ValueError:
            abort(400)
        if depose is None:
            abort(404)
        return jsonify(ok=True, parcours=depose), 201

    app.register_blueprint(routes)
