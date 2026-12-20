"""Onglet Mise en page : catalogue des objets editables, reglages par ecran et leurs routes."""
import json
import re
import threading
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, jsonify, request

from stockage import ecrire_json

ECRANS = {"jeux": "Jeux", "tests": "Tests", "equipe": "Équipe", "studio": "Studio", "assets": "Assets",
          "design": "Design", "videos": "Vidéos", "radio": "Radio", "orchestrateur": "Orchestrateur", "rd": "R&D",
          "consoles": "Consoles", "titrage": "Titrage", "prompts": "Prompts", "planning": "Planning",
          "manette": "Manette"}


ENTETE = "entete"
EDITABLES = {ENTETE: "Header", **ECRANS}
OBJETS_ENTETE = ("entete", "logo", "titre", "ecrans")


def _objet(nom: str, visuel: bool) -> dict:
    return {"nom": nom, "visuel": visuel}


COMMUNS = {
    "entete": _objet("En-tête", True),
    "logo": _objet("Logo", False),
    "titre": _objet("Titre de l'onglet", True),
    "ecrans": _objet("Sélecteur d'écran", True),
    "barre": _objet("Barre d'icônes", True),
    "sous-onglets": _objet("Barre de sous-onglets", True),
    "contenu": _objet("Cadre de contenu", False),
    "version": _objet("Version", True),
    "chat": _objet("Chat", True),
    "chat-boutons": _objet("Boutons du chat", True),
}
PROPRES = {
    "jeux": {
        "filtre": _objet("Filtre « En cours de dev »", True),
        "cartes": _objet("Grille des cartes", False),
    },
    "orchestrateur": {
        "monde": _objet("Panneau Monde des agents", True),
        "monde-barre": _objet("Barre du monde", True),
        "monde-plan": _objet("Plan des agents", False),
        "monde-cote": _objet("Répertoire et fiche", True),
        "orc-panneau": _objet("Panneau vue classique", True),
        "orc-colonnes": _objet("Colonnes agents / tranches", False),
    },
    "tests": {
        "panneau": _objet("Panneau Tests", True),
    },
    "equipe": {
        "panneau": _objet("Panneau Équipe", True),
        "colonnes": _objet("Colonnes des agents", False),
    },
    "studio": {
        "panneau": _objet("Panneau Studio", True),
    },
    "assets": {
        "panneau": _objet("Panneau Assets", True),
    },
    "design": {
        "panneau": _objet("Panneau Design", True),
    },
    "videos": {
        "panneau": _objet("Panneau Vidéos", True),
        "videos-liste": _objet("Liste des clips", True),
        "videos-lecteur": _objet("Lecteur", False),
    },
    "radio": {
        "panneau": _objet("Panneau Radio", True),
        "radio-liste": _objet("Liste des pistes", True),
        "radio-poste": _objet("Poste de radio", False),
    },
    "rd": {
        "panneau": _objet("Panneau R&D", True),
        "rd-file": _objet("File R&D", True),
        "rd-messages": _objet("Chat direct", True),
    },
    "consoles": {
        "panneau": _objet("Panneau Consoles", True),
        "consoles-liste": _objet("Vos consoles", True),
        "consoles-parcours": _objet("Parcours", True),
    },
    "titrage": {
        "panneau": _objet("Panneau Titrage", True),
    },
    "prompts": {
        "panneau": _objet("Panneau Prompts", True),
    },
    "planning": {
        "panneau": _objet("Panneau Planning", True),
    },
    "manette": {
        "panneau": _objet("Panneau Manette", True),
    },
}
BORNES = {
    "x": (-1, 1, 4),
    "y": (-1, 1, 4),
    "largeur": (0.01, 1, 4),
    "hauteur": (0.01, 1, 4),
    "pile": (1, 50, 0),
    "texte": (10, 96, 1),
    "marge": (0, 80, 1),
    "coins": (0, 80, 1),
    "opacite": (0.1, 1, 2),
}
VISUELS = ("texte", "marge", "coins", "opacite")
COULEURS = ("creme", "encre", "or")
COULEUR = re.compile(r"#[0-9a-fA-F]{6}")
POLICES = ("Georgia", "Arial", "Verdana", "Trebuchet MS", "Times New Roman", "Palatino Linotype")
PORTEES = ("objet", "ecran", "tout")
PROFILS_MAX = 20
NOM_PROFIL_MAX = 60


class Inconnu(Exception):
    pass


class Illisible(Exception):
    pass


def _nom_profil(valeur) -> str:
    if not isinstance(valeur, str) or not valeur.strip():
        raise ValueError("Nom de profil vide.")
    if len(valeur) > NOM_PROFIL_MAX:
        raise ValueError(f"Nom de profil : {NOM_PROFIL_MAX} caractères au plus.")
    if any(ord(caractere) < 32 or ord(caractere) == 127 for caractere in valeur):
        raise ValueError("Nom de profil : caractère de contrôle interdit.")
    return valeur


def _corps_nom(corps) -> str:
    if not isinstance(corps, dict) or set(corps) != {"nom"}:
        raise ValueError("Demande invalide.")
    return _nom_profil(corps.get("nom"))


def objets(ecran: str) -> dict[str, dict]:
    if ecran == ENTETE:
        return {i: COMMUNS[i] for i in OBJETS_ENTETE}
    return {**{i: o for i, o in COMMUNS.items() if i not in OBJETS_ENTETE}, **PROPRES.get(ecran, {})}


def document_vide() -> dict:
    return {"version": 1, "ecrans": {}, "theme": {}}


def _nombre(champ: str, valeur):
    minimum, maximum, decimales = BORNES[champ]
    genres = int if champ == "pile" else (int, float)
    if isinstance(valeur, bool) or not isinstance(valeur, genres):
        raise ValueError(f"{champ} : nombre attendu.")
    # La comparaison refuse aussi NaN et les infinis.
    if not minimum <= valeur <= maximum:
        raise ValueError(f"{champ} hors bornes ({minimum} à {maximum}).")
    return round(valeur, decimales) if decimales else valeur


def _objet_valide(ecran: str, identifiant: str, valeur) -> dict:
    declare = objets(ecran).get(identifiant)
    if declare is None:
        raise ValueError(f"Objet inconnu : {ecran}/{identifiant[:40]}.")
    if not isinstance(valeur, dict):
        raise ValueError(f"Réglage invalide : {ecran}/{identifiant}.")
    propre = {}
    for champ, contenu in valeur.items():
        if champ == "masque":
            if contenu is not True:
                raise ValueError("masque : seule la valeur true est admise.")
            propre[champ] = True
            continue
        if champ not in BORNES:
            raise ValueError(f"Champ inconnu : {champ[:40]}.")
        if champ in VISUELS and not declare["visuel"]:
            raise ValueError(f"{champ} : réglage impossible sur {identifiant}.")
        propre[champ] = _nombre(champ, contenu)
    return propre


def _theme_valide(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Thème invalide.")
    propre = {}
    for cle, contenu in valeur.items():
        if cle in COULEURS:
            if not isinstance(contenu, str) or not COULEUR.fullmatch(contenu):
                raise ValueError(f"{cle} : couleur #rrggbb attendue.")
            propre[cle] = contenu.lower()
        elif cle == "police":
            if contenu not in POLICES:
                raise ValueError("Police inconnue.")
            propre[cle] = contenu
        else:
            raise ValueError(f"Thème : clé inconnue {cle[:40]}.")
    return propre


def valider(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Document attendu.")
    for cle in valeur:
        if cle not in ("version", "ecrans", "theme"):
            raise ValueError(f"Clé inconnue : {cle[:40]}.")
    version = valeur.get("version")
    if isinstance(version, bool) or version != 1:
        raise ValueError("Version attendue : 1.")
    ecrans = valeur.get("ecrans", {})
    if not isinstance(ecrans, dict):
        raise ValueError("ecrans : objet attendu.")
    document = document_vide()
    for ecran, reglages in ecrans.items():
        if ecran not in EDITABLES:
            raise ValueError(f"Écran inconnu : {ecran[:40]}.")
        if not isinstance(reglages, dict):
            raise ValueError(f"Réglage invalide : {ecran}.")
        if ecran != ENTETE:
            reglages = {i: v for i, v in reglages.items() if i not in OBJETS_ENTETE}
        propres = {i: _objet_valide(ecran, i, v) for i, v in reglages.items()}
        propres = {i: v for i, v in propres.items() if v}
        if propres.get("barre", {}).get("masque") and propres.get("contenu", {}).get("masque"):
            raise ValueError("Impossible de masquer la barre et le contenu ensemble.")
        if propres:
            document["ecrans"][ecran] = propres
    document["theme"] = _theme_valide(valeur.get("theme", {}))
    return document


class MiseEnPage:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "mise_en_page.json"
        self.fichier_profils = Path(donnees) / "mise_en_page_profils.json"
        self.verrou = threading.RLock()

    def etat(self) -> tuple[dict, str]:
        """Reglages enregistres ; un fichier invalide rend un document vide sans etre reecrit."""
        with self.verrou:
            try:
                return valider(json.loads(self.fichier.read_text(encoding="utf-8-sig"))), ""
            except FileNotFoundError:
                return document_vide(), ""
            except (OSError, ValueError, RecursionError):
                return document_vide(), "Réglages illisibles : mise en page par défaut."

    def lire(self) -> dict:
        return self.etat()[0]

    def ecrire(self, document) -> dict:
        propre = valider(document)
        with self.verrou:
            ecrire_json(self.fichier, propre)
        return propre

    def reinitialiser(self, portee: str, ecran: str | None = None, objet: str | None = None) -> dict:
        if portee not in PORTEES:
            raise ValueError("Portée inconnue.")
        if portee != "tout" and (not isinstance(ecran, str) or ecran not in EDITABLES):
            raise Inconnu("Écran inconnu.")
        if portee == "objet" and (not isinstance(objet, str) or objet not in objets(ecran)):
            raise Inconnu("Objet inconnu.")
        with self.verrou:
            document = self.lire()
            if portee == "tout":
                document = document_vide()
            elif portee == "ecran":
                document["ecrans"].pop(ecran, None)
            else:
                document["ecrans"].get(ecran, {}).pop(objet, None)
            return self.ecrire(document)

    def _lire_profils(self) -> dict:
        try:
            texte = self.fichier_profils.read_text(encoding="utf-8-sig")
        except FileNotFoundError:
            return {}
        except OSError as erreur:
            raise Illisible("Profils illisibles.") from erreur
        try:
            valeur = json.loads(texte)
        except (ValueError, RecursionError) as erreur:
            raise Illisible("Profils illisibles.") from erreur
        if not isinstance(valeur, dict):
            raise Illisible("Profils illisibles.")
        for nom, profil in valeur.items():
            try:
                _nom_profil(nom)
            except ValueError as erreur:
                raise Illisible("Profils illisibles.") from erreur
            if not isinstance(profil, dict) or set(profil) != {"date", "ecrans", "theme"}:
                raise Illisible("Profils illisibles.")
            if not isinstance(profil["date"], str):
                raise Illisible("Profils illisibles.")
            try:
                valider({"version": 1, "ecrans": profil["ecrans"], "theme": profil["theme"]})
            except ValueError as erreur:
                raise Illisible("Profils illisibles.") from erreur
        return valeur

    def lister_profils(self) -> list[dict]:
        with self.verrou:
            profils = self._lire_profils()
            return [{"nom": nom, "date": profils[nom]["date"]} for nom in sorted(profils, key=str.casefold)]

    def enregistrer_profil(self, nom) -> dict:
        nom = _nom_profil(nom)
        with self.verrou:
            profils = self._lire_profils()
            if nom not in profils and len(profils) >= PROFILS_MAX:
                raise ValueError(f"{PROFILS_MAX} profils au plus.")
            document, erreur = self.etat()
            if erreur:
                raise ValueError("Réglages illisibles : enregistrez d'abord un document valide.")
            date = datetime.now().isoformat(timespec="seconds")
            profils[nom] = {"date": date, "ecrans": document["ecrans"], "theme": document["theme"]}
            ecrire_json(self.fichier_profils, profils)
            return {"nom": nom, "date": date}

    def charger_profil(self, nom) -> dict:
        nom = _nom_profil(nom)
        with self.verrou:
            profils = self._lire_profils()
            if nom not in profils:
                raise Inconnu("Profil inconnu.")
            profil = profils[nom]
            try:
                document = valider({"version": 1, "ecrans": profil["ecrans"], "theme": profil["theme"]})
            except ValueError as erreur:
                raise Illisible("Profils illisibles.") from erreur
            return self.ecrire(document)

    def supprimer_profil(self, nom) -> None:
        nom = _nom_profil(nom)
        with self.verrou:
            profils = self._lire_profils()
            if nom not in profils:
                raise Inconnu("Profil inconnu.")
            del profils[nom]
            ecrire_json(self.fichier_profils, profils)


def brancher_mise_en_page(app: Flask, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("mise_en_page", __name__)
    mise_en_page = MiseEnPage(donnees)

    def echec(erreur: OSError):
        return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500

    @routes.get("/api/mise_en_page")
    def lire():
        reglages, erreur = mise_en_page.etat()
        corps = {
            "reglages": reglages,
            "catalogue": {"ecrans": EDITABLES, "communs": COMMUNS, "propres": PROPRES, "entete": list(OBJETS_ENTETE),
                          "polices": list(POLICES)},
            "bornes": BORNES,
        }
        if erreur:
            corps["erreur"] = erreur
        return jsonify(corps)

    @routes.post("/api/mise_en_page")
    def enregistrer():
        try:
            reglages = mise_en_page.ecrire(request.get_json(silent=True))
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return echec(erreur)
        return jsonify(ok=True, reglages=reglages)

    @routes.post("/api/mise_en_page/reinitialiser")
    def reinitialiser():
        corps = request.get_json(silent=True)
        if not isinstance(corps, dict):
            return jsonify(erreur="Demande invalide."), 400
        try:
            reglages = mise_en_page.reinitialiser(corps.get("portee"), corps.get("ecran"), corps.get("objet"))
        except Inconnu as erreur:
            return jsonify(erreur=str(erreur)), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return echec(erreur)
        return jsonify(ok=True, reglages=reglages)

    @routes.get("/api/mise_en_page/profils")
    def lister_profils():
        try:
            return jsonify(mise_en_page.lister_profils())
        except Illisible as erreur:
            return jsonify(erreur=str(erreur)), 500
        except OSError as erreur:
            return echec(erreur)

    @routes.post("/api/mise_en_page/profils")
    def enregistrer_profil():
        try:
            corps = request.get_json(silent=True)
            if not isinstance(corps, dict) or set(corps) != {"nom"}:
                raise ValueError("Demande invalide.")
            profil = mise_en_page.enregistrer_profil(corps["nom"])
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except Illisible as erreur:
            return jsonify(erreur=str(erreur)), 500
        except OSError as erreur:
            return echec(erreur)
        return jsonify(ok=True, **profil), 201

    @routes.post("/api/mise_en_page/profils/charger")
    def charger_profil():
        try:
            nom = _corps_nom(request.get_json(silent=True))
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        try:
            reglages = mise_en_page.charger_profil(nom)
        except Inconnu as erreur:
            return jsonify(erreur=str(erreur)), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except Illisible as erreur:
            return jsonify(erreur=str(erreur)), 500
        except OSError as erreur:
            return echec(erreur)
        return jsonify(reglages=reglages)

    @routes.post("/api/mise_en_page/profils/supprimer")
    def supprimer_profil():
        try:
            nom = _corps_nom(request.get_json(silent=True))
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        try:
            mise_en_page.supprimer_profil(nom)
        except Inconnu as erreur:
            return jsonify(erreur=str(erreur)), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except Illisible as erreur:
            return jsonify(erreur=str(erreur)), 500
        except OSError as erreur:
            return echec(erreur)
        return jsonify(ok=True)

    app.register_blueprint(routes)
