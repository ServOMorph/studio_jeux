"""Onglet Prompts : modeles de prompts de delegation et historique des compositions."""
import json
import re
import threading
import unicodedata
import uuid
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, jsonify, request

from stockage import ecrire_json

CLE = re.compile(r"[a-z0-9][a-z0-9_-]*")
EMPLACEMENT = re.compile(r"\{\{([A-Za-z0-9_-]+)\}\}")
NOM_MAX = 120
DESTINATAIRE_MAX = 200
DESCRIPTION_MAX = 600
LIBELLE_MAX = 200
AIDE_MAX = 1000
VALEUR_MAX = 20000
GABARIT_MAX = 8000
HISTORIQUE_MAX = 100

MODELES_DEPART = [
    {
        "id": "claude-plan-implementation",
        "nom": "Concevoir avec Claude, puis plan d'implémentation",
        "destinataire": "Une conversation Claude",
        "description": "Faire préciser le besoin, valider des choix, puis obtenir un plan d'implémentation autonome.",
        "champs": [
            {
                "cle": "sujet",
                "libelle": "Sujet",
                "aide": "Ce que vous voulez concevoir ou réaliser, en une ou deux phrases.",
                "defaut": "",
                "long": False,
            },
            {
                "cle": "application",
                "libelle": "Description de l'application",
                "aide": "Contexte, publics, technologies et contraintes déjà connues.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "regles",
                "libelle": "Règles à respecter",
                "aide": "Habitudes, interdits, style et conventions de code.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "deroule",
                "libelle": "Déroulé de travail",
                "aide": "Comment vous voulez avancer avec l'assistant.",
                "defaut": "Poser les questions une par une, attendre ma réponse, puis me proposer une liste de choix à valider point par point.",
                "long": True,
            },
            {
                "cle": "livrable",
                "libelle": "Contenu du livrable final",
                "aide": "Ce que la conversation doit produire à la fin.",
                "defaut": "Un plan d'implémentation autonome en Markdown, prêt à être confié à un agent de code, avec des emplacements « À RENSEIGNER » pour ce qui reste à préciser.",
                "long": True,
            },
        ],
        "gabarit": (
            "Tu es mon partenaire de conception pour le projet suivant.\n\n"
            "Sujet : {{sujet}}\n\n"
            "Description de l'application :\n{{application}}\n\n"
            "Règles à respecter :\n{{regles}}\n\n"
            "Déroulé de travail demandé :\n{{deroule}}\n\n"
            "Méthode attendue :\n"
            "1. Avant de proposer quoi que ce soit, pose-moi tes questions une par une. Attends ma réponse avant de passer à la suivante.\n"
            "2. Quand le besoin est clair, présente-moi une liste de propositions numérotées à valider ou à ajuster. Ne commence pas la rédaction avant mon accord.\n"
            "3. Après validation, rédige le livrable final.\n\n"
            "Livrable final attendu :\n{{livrable}}\n\n"
            "Le livrable doit être autonome : il ne doit pas dépendre de notre conversation et doit contenir tous les éléments nécessaires pour être exécuté tel quel. Signale clairement chaque zone incertaine par un emplacement « À RENSEIGNER » plutôt que d'inventer une information."
        ),
    },
    {
        "id": "images-4-propositions",
        "nom": "Images de référence : 4 propositions numérotées",
        "destinataire": "Générateur d'images",
        "description": "Grille 2 × 2 de quatre propositions numérotées sur la capture jointe, dans le style de l'application.",
        "champs": [
            {
                "cle": "element",
                "libelle": "Élément à représenter",
                "aide": "Objet, personnage, icône ou décor à décliner en quatre propositions.",
                "defaut": "",
                "long": False,
            },
            {
                "cle": "textes",
                "libelle": "Textes à faire figurer",
                "aide": "Mots ou libellés exacts à afficher, séparés par des virgules. Laisser vide si aucun.",
                "defaut": "",
                "long": False,
            },
        ],
        "gabarit": (
            "À partir de la capture d'écran jointe, crée une image de référence contenant une grille 2 × 2 de quatre propositions numérotées pour l'élément suivant : {{element}}.\n\n"
            "Textes à faire figurer exactement, sans faute : {{textes}}\n\n"
            "Contraintes :\n"
            "- Une seule image divisée en quatre cases égales, sur une grille 2 × 2 lisible.\n"
            "- Numérote les cases de 1 à 4 : 1 en haut à gauche, 2 en haut à droite, 3 en bas à gauche, 4 en bas à droite. Chaque chiffre doit être grand, net et placé dans un coin de sa case.\n"
            "- Les quatre propositions doivent être distinctes et montrer des variantes du même élément.\n"
            "- Respecte scrupuleusement le style de l'application visible sur la capture : palette, matière, épaisseur des traits, éclairage et niveau de détail.\n"
            "- Pas de texte décoratif en dehors des textes demandés et des numéros.\n"
            "- Si un texte n'est pas fourni, n'en invente pas."
        ),
    },
    {
        "id": "images-decliner",
        "nom": "Images de référence : décliner la proposition choisie",
        "destinataire": "Générateur d'images",
        "description": "Reprendre la proposition retenue sur la grille et en produire des variantes ciblées.",
        "champs": [
            {
                "cle": "numero",
                "libelle": "Numéro de la proposition choisie",
                "aide": "Chiffre de 1 à 4 correspondant à la proposition retenue sur la grille.",
                "defaut": "1",
                "long": False,
            },
            {
                "cle": "variations",
                "libelle": "Aspects à faire varier",
                "aide": "Ce qui doit changer entre les variantes : posture, matière, cadrage, palette...",
                "defaut": "",
                "long": True,
            },
        ],
        "gabarit": (
            "Reprends la proposition numéro {{numero}} de la grille de référence jointe et décline-la en plusieurs variantes cohérentes.\n\n"
            "Aspects à faire varier : {{variations}}\n\n"
            "Contraintes :\n"
            "- Conserve fidèlement le style de l'application et l'élément principal de la proposition choisie.\n"
            "- Fais varier uniquement les aspects demandés ; tout le reste garde la même direction artistique.\n"
            "- Présente les variantes sur une grille lisible, numérotées dans l'ordre de lecture.\n"
            "- Aucun texte en dehors de ceux déjà présents dans la proposition de départ, sauf demande contraire.\n"
            "- Si la capture ou le numéro choisi ne permet pas d'identifier la proposition, signale-le au lieu de deviner."
        ),
    },
    {
        "id": "brief-agent-code",
        "nom": "Brief pour un agent de code",
        "destinataire": "Agent de code",
        "description": "Brief complet et délimité à confier à un agent de code, avec tests et rapport attendus.",
        "champs": [
            {
                "cle": "objectif",
                "libelle": "Objectif",
                "aide": "Résultat concret attendu, formulé en une ou deux phrases.",
                "defaut": "",
                "long": False,
            },
            {
                "cle": "dossier",
                "libelle": "Dossier de travail",
                "aide": "Chemin du dossier où l'agent doit travailler.",
                "defaut": "",
                "long": False,
            },
            {
                "cle": "fichiers",
                "libelle": "Fichiers à toucher",
                "aide": "Liste des fichiers autorisés. L'agent ne doit rien modifier ailleurs.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "livrable",
                "libelle": "À livrer",
                "aide": "Fonctionnalités, corrections ou fichiers attendus.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "tests",
                "libelle": "Tests attendus",
                "aide": "Commandes ou vérifications à lancer, et résultat attendu.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "interdits",
                "libelle": "Interdits",
                "aide": "Ce que l'agent ne doit pas faire : dépendances, commits, écritures hors périmètre...",
                "defaut": "Aucun commit, aucun push, aucune nouvelle dépendance, aucune modification hors des fichiers listés.",
                "long": True,
            },
            {
                "cle": "rapport",
                "libelle": "Rapport attendu",
                "aide": "Format et contenu du compte rendu final.",
                "defaut": "Un rapport court : fichiers modifiés, vérifications lancées avec leur résultat, points ouverts.",
                "long": True,
            },
        ],
        "gabarit": (
            "Tu interviens comme agent de code sur le projet situé dans : {{dossier}}\n\n"
            "Objectif :\n{{objectif}}\n\n"
            "Fichiers que tu es autorisé à toucher :\n{{fichiers}}\n\n"
            "À livrer :\n{{livrable}}\n\n"
            "Tests et vérifications attendus :\n{{tests}}\n\n"
            "Interdits :\n{{interdits}}\n\n"
            "Méthode :\n"
            "- Lis d'abord le code existant et respecte ses conventions et son style.\n"
            "- Ne modifie que les fichiers autorisés. Si une modification hors périmètre est nécessaire, signale-la sans y toucher.\n"
            "- N'affirme un résultat que si une commande l'établit. Distingue les faits vérifiés des hypothèses.\n\n"
            "Rapport attendu à la fin :\n{{rapport}}"
        ),
    },
    {
        "id": "recherche-documentaire",
        "nom": "Recherche documentaire",
        "destinataire": "Agent de recherche",
        "description": "Poser une question documentée, avec périmètre et livrable clairs et des sources citées.",
        "champs": [
            {
                "cle": "question",
                "libelle": "Question",
                "aide": "Question précise à instruire.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "perimetre",
                "libelle": "Périmètre",
                "aide": "Période, zone géographique, domaines et sources à privilégier ou à exclure.",
                "defaut": "",
                "long": True,
            },
            {
                "cle": "format",
                "libelle": "Format du livrable",
                "aide": "Structure et longueur attendues du document final.",
                "defaut": "Une synthèse structurée en Markdown : réponse courte, développement par thèmes, puis liste des sources.",
                "long": True,
            },
            {
                "cle": "exigences",
                "libelle": "Exigences de sourcing",
                "aide": "Règles sur les sources citées et la distinction entre faits et hypothèses.",
                "defaut": "Chaque affirmation factuelle doit citer sa source précise (titre, auteur ou organisme, date, lien). Isole les hypothèses et les interprétations dans une partie dédiée, clairement distinguées des faits établis. Signale « À RENSEIGNER » quand l'information manque.",
                "long": True,
            },
        ],
        "gabarit": (
            "Question à instruire :\n{{question}}\n\n"
            "Périmètre de la recherche :\n{{perimetre}}\n\n"
            "Format du livrable attendu :\n{{format}}\n\n"
            "Exigences de sourcing :\n{{exigences}}\n\n"
            "Consignes :\n"
            "- Isole les faits établis des hypothèses ou interprétations.\n"
            "- Cite les sources de façon vérifiable pour chaque fait important.\n"
            "- Si un point du périmètre est inaccessible ou incertain, indique-le explicitement.\n"
            "- Ne complète jamais une information manquante par une supposition présentée comme un fait."
        ),
    },
]


class ModeleInconnu(Exception):
    pass


def _texte_court(valeur, maximum: int, libelle: str = "Texte", obligatoire: bool = True) -> str:
    if valeur is None:
        valeur = ""
    if not isinstance(valeur, str):
        raise ValueError(f"{libelle} invalide.")
    texte = valeur.strip()
    if obligatoire and not texte:
        raise ValueError(f"{libelle} vide.")
    if len(texte) > maximum:
        raise ValueError(f"{libelle} trop long.")
    return texte


def _slug(nom: str) -> str:
    normalise = unicodedata.normalize("NFKD", nom)
    sans_accent = "".join(c for c in normalise if not unicodedata.combining(c))
    slug = re.sub(r"[^a-z0-9]+", "-", sans_accent.lower()).strip("-")
    if not slug:
        slug = "modele"
    return slug[:80].strip("-")


def _champ(brut: dict) -> dict:
    if not isinstance(brut, dict):
        raise ValueError("Champ invalide.")
    cle = brut.get("cle")
    if not isinstance(cle, str) or not CLE.fullmatch(cle):
        raise ValueError("Clé de champ invalide.")
    libelle = _texte_court(brut.get("libelle", cle), LIBELLE_MAX, "Libellé")
    aide = _texte_court(brut.get("aide"), AIDE_MAX, "Aide", obligatoire=False)
    defaut = brut.get("defaut", "")
    if defaut is None:
        defaut = ""
    if not isinstance(defaut, str):
        raise ValueError("Valeur par défaut invalide.")
    if len(defaut) > GABARIT_MAX:
        raise ValueError("Valeur par défaut trop longue.")
    long = brut.get("long", False)
    if not isinstance(long, bool):
        raise ValueError("Type de champ invalide.")
    return {"cle": cle, "libelle": libelle, "aide": aide, "defaut": defaut, "long": long}


def _champs_valides(valeur, gabarit: str) -> list[dict]:
    if valeur is not None:
        if not isinstance(valeur, list):
            raise ValueError("Champs invalides.")
        champs = []
        vus = set()
        for brut in valeur:
            champ = _champ(brut)
            if champ["cle"] in vus:
                raise ValueError("Clé de champ en double.")
            vus.add(champ["cle"])
            champs.append(champ)
        return champs
    champs = []
    vus = set()
    for cle in EMPLACEMENT.findall(gabarit):
        if cle in vus or not CLE.fullmatch(cle):
            continue
        vus.add(cle)
        champs.append({"cle": cle, "libelle": cle, "aide": "", "defaut": "", "long": False})
    return champs


def _normaliser_modele(brut) -> dict | None:
    if not isinstance(brut, dict):
        return None
    identifiant = brut.get("id")
    if not isinstance(identifiant, str) or not CLE.fullmatch(identifiant):
        return None
    nom = brut.get("nom")
    if not isinstance(nom, str) or not nom.strip() or len(nom.strip()) > NOM_MAX:
        return None
    destinataire = brut.get("destinataire")
    if not isinstance(destinataire, str) or len(destinataire.strip()) > DESTINATAIRE_MAX:
        return None
    description = brut.get("description") if isinstance(brut.get("description"), str) else ""
    if len(description.strip()) > DESCRIPTION_MAX:
        return None
    gabarit = brut.get("gabarit")
    if not isinstance(gabarit, str) or not gabarit.strip() or len(gabarit) > GABARIT_MAX:
        return None
    champs = []
    vus = set()
    bruts = brut.get("champs")
    if isinstance(bruts, list):
        for entree in bruts:
            if not isinstance(entree, dict):
                continue
            cle = entree.get("cle")
            if not isinstance(cle, str) or not CLE.fullmatch(cle) or cle in vus:
                continue
            vus.add(cle)
            champs.append({
                "cle": cle,
                "libelle": entree.get("libelle") if isinstance(entree.get("libelle"), str) else cle,
                "aide": entree.get("aide") if isinstance(entree.get("aide"), str) else "",
                "defaut": entree.get("defaut") if isinstance(entree.get("defaut"), str) else "",
                "long": bool(entree.get("long")) if isinstance(entree.get("long"), bool) else False,
            })
    else:
        for cle in EMPLACEMENT.findall(gabarit):
            if cle in vus or not CLE.fullmatch(cle):
                continue
            vus.add(cle)
            champs.append({"cle": cle, "libelle": cle, "aide": "", "defaut": "", "long": False})
    return {
        "id": identifiant,
        "nom": nom.strip(),
        "destinataire": destinataire.strip(),
        "description": description.strip(),
        "champs": champs,
        "gabarit": gabarit,
    }


def _normaliser_historique(valeur) -> list[dict]:
    if not isinstance(valeur, list):
        return []
    historique = []
    for entree in valeur:
        if not isinstance(entree, dict):
            continue
        identifiant = entree.get("id")
        modele = entree.get("modele")
        texte = entree.get("texte")
        date = entree.get("date")
        valeurs = entree.get("valeurs")
        if not all(isinstance(x, str) for x in (identifiant, modele, texte, date)):
            continue
        if not identifiant or not modele:
            continue
        propres = {}
        if isinstance(valeurs, dict):
            for cle, contenu in valeurs.items():
                if isinstance(cle, str) and isinstance(contenu, str):
                    propres[cle] = contenu
        historique.append({
            "id": identifiant,
            "modele": modele,
            "valeurs": propres,
            "texte": texte,
            "date": date,
        })
    return historique[-HISTORIQUE_MAX:]


def _modeles_depart() -> list[dict]:
    return json.loads(json.dumps(MODELES_DEPART, ensure_ascii=False))


class Prompts:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "prompts.json"
        self.verrou = threading.Lock()

    def _lire(self) -> dict:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return {"modeles": _modeles_depart(), "historique": []}
        if not isinstance(valeur, dict) or not isinstance(valeur.get("modeles"), list):
            return {"modeles": _modeles_depart(), "historique": []}
        modeles = []
        vus = set()
        for brut in valeur["modeles"]:
            modele = _normaliser_modele(brut)
            if modele is None or modele["id"] in vus:
                continue
            vus.add(modele["id"])
            modeles.append(modele)
        return {"modeles": modeles, "historique": _normaliser_historique(valeur.get("historique"))}

    def _ecrire(self, donnees: dict) -> None:
        ecrire_json(self.fichier, donnees)

    def liste(self) -> dict:
        with self.verrou:
            valeur = self._lire()
        return {
            "modeles": [dict(modele) for modele in valeur["modeles"]],
            "historique": [dict(entree) for entree in valeur["historique"]],
        }

    def composer(self, identifiant: str, valeurs) -> dict:
        if not isinstance(valeurs, dict):
            raise ValueError("Valeurs invalides.")
        propres = {}
        for cle, valeur in valeurs.items():
            if not isinstance(cle, str) or not isinstance(valeur, str):
                raise ValueError("Valeurs invalides.")
            if len(valeur) > VALEUR_MAX:
                raise ValueError("Valeur trop longue.")
            propres[cle] = valeur
        with self.verrou:
            donnees = self._lire()
            modele = next((m for m in donnees["modeles"] if m["id"] == identifiant), None)
            if modele is None:
                raise ModeleInconnu()
            champs = {champ["cle"]: champ for champ in modele["champs"]}
            effectives = {}
            for champ in modele["champs"]:
                choix = propres.get(champ["cle"], "")
                if not choix.strip():
                    choix = champ["defaut"]
                effectives[champ["cle"]] = choix
            inconnus = []

            def remplacer(correspondance):
                cle = correspondance.group(1)
                if cle in champs:
                    return effectives.get(cle, champs[cle]["defaut"])
                if cle not in inconnus:
                    inconnus.append(cle)
                return correspondance.group(0)

            texte = EMPLACEMENT.sub(remplacer, modele["gabarit"])
            entree = {
                "id": uuid.uuid4().hex,
                "modele": modele["id"],
                "valeurs": effectives,
                "texte": texte,
                "date": datetime.now().isoformat(timespec="seconds"),
            }
            donnees["historique"].append(entree)
            donnees["historique"] = donnees["historique"][-HISTORIQUE_MAX:]
            self._ecrire(donnees)
        return {
            "ok": True,
            "texte": texte,
            "inconnus": inconnus,
            "entree": dict(entree),
        }

    def enregistrer_modele(self, valeur) -> dict:
        if not isinstance(valeur, dict):
            raise ValueError("Modèle invalide.")
        nom = _texte_court(valeur.get("nom"), NOM_MAX, "Nom")
        destinataire = _texte_court(valeur.get("destinataire"), DESTINATAIRE_MAX, "Destinataire", obligatoire=False)
        description = _texte_court(valeur.get("description"), DESCRIPTION_MAX, "Description", obligatoire=False)
        gabarit = valeur.get("gabarit")
        if not isinstance(gabarit, str) or not gabarit.strip():
            raise ValueError("Gabarit vide.")
        if len(gabarit) > GABARIT_MAX:
            raise ValueError("Gabarit trop long.")
        champs = _champs_valides(valeur.get("champs"), gabarit)
        identifiant = valeur.get("id")
        if identifiant is not None:
            if not isinstance(identifiant, str) or not CLE.fullmatch(identifiant):
                raise ValueError("Identifiant invalide.")
        with self.verrou:
            donnees = self._lire()
            if identifiant is not None:
                index = next((i for i, m in enumerate(donnees["modeles"]) if m["id"] == identifiant), None)
                if index is None:
                    raise ModeleInconnu()
            else:
                identifiant = _slug(nom)
                index = next((i for i, m in enumerate(donnees["modeles"]) if m["id"] == identifiant), None)
            propre = {
                "id": identifiant,
                "nom": nom,
                "destinataire": destinataire,
                "description": description,
                "champs": champs,
                "gabarit": gabarit,
            }
            if index is None:
                donnees["modeles"].append(propre)
            else:
                donnees["modeles"][index] = propre
            self._ecrire(donnees)
        return dict(propre)

    def supprimer_modele(self, identifiant) -> str:
        if not isinstance(identifiant, str) or not CLE.fullmatch(identifiant):
            raise ValueError("Identifiant invalide.")
        with self.verrou:
            donnees = self._lire()
            index = next((i for i, m in enumerate(donnees["modeles"]) if m["id"] == identifiant), None)
            if index is None:
                raise ModeleInconnu()
            donnees["modeles"].pop(index)
            self._ecrire(donnees)
        return identifiant


def brancher_prompts(app: Flask, donnees: Path) -> None:
    routes = Blueprint("prompts", __name__)
    prompts = Prompts(Path(donnees))

    @routes.get("/api/prompts")
    def liste():
        return jsonify(prompts.liste())

    @routes.post("/api/prompts/composer")
    def composer():
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            return jsonify(erreur="Demande invalide."), 400
        identifiant = valeur.get("modele")
        if not isinstance(identifiant, str) or not identifiant.strip():
            return jsonify(erreur="Modèle invalide."), 400
        valeurs = valeur.get("valeurs", {})
        try:
            resultat = prompts.composer(identifiant.strip(), valeurs)
        except ModeleInconnu:
            return jsonify(erreur="Modèle inconnu."), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(resultat)

    @routes.post("/api/prompts/modele")
    def enregistrer_modele():
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            return jsonify(erreur="Modèle invalide."), 400
        try:
            modele = prompts.enregistrer_modele(valeur)
        except ModeleInconnu:
            return jsonify(erreur="Modèle inconnu."), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, modele=modele)

    @routes.post("/api/prompts/modele/supprimer")
    def supprimer_modele():
        valeur = request.get_json(silent=True)
        identifiant = valeur.get("id") if isinstance(valeur, dict) else None
        if not isinstance(identifiant, str) or not identifiant.strip():
            return jsonify(erreur="Modèle invalide."), 400
        try:
            supprime = prompts.supprimer_modele(identifiant.strip())
        except ModeleInconnu:
            return jsonify(erreur="Modèle inconnu."), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, id=supprime)

    app.register_blueprint(routes)
