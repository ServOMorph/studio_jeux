import hashlib
import json
import os
import re
import threading
from fnmatch import fnmatch
from pathlib import Path
from urllib.parse import unquote

from stockage import ecrire_json

CATEGORIES = {
    **dict.fromkeys((".glb", ".gltf", ".fbx", ".obj"), "3d"),
    **dict.fromkeys((".png", ".jpg", ".webp", ".svg"), "2d"),
    **dict.fromkeys((".wav", ".ogg", ".mp3"), "son"),
}
TYPES_MIME = {
    "png": "image/png", "jpg": "image/jpeg", "webp": "image/webp", "svg": "image/svg+xml",
    "wav": "audio/wav", "ogg": "audio/ogg", "mp3": "audio/mpeg",
}
PAR_PAGE = 24
APERCU = {".glb", ".gltf", ".fbx"}
IGNORES = {".godot", ".git", "build", "node_modules", "__pycache__", ".venv", "venv", "vignettes"}
MASQUES = {"addons", "docs", "_docs", "archives", "_archives", "tests", "tmp", "scratch", ".claude", "captures"}
GENERIQUES = {"assets", "models", "model", "data", "textures", "glb", "gltf", "fbx", "obj",
             "images", "sprites", "sounds", "sons", "audio", "sfx", "music", "musique"}
NOM_LICENCE = re.compile(r"licen[cs]e", re.I)
RESTRICTION = re.compile(
    r"(?<![A-Za-z])(?-i:NC|ND)(?![A-Za-z])|non[- ]?commercial|all rights reserved"
    r"|tous droits r[ée]serv[ée]s|ne pas redistribuer|do not redistribute|personal use|usage personnel|NoDerivatives", re.I)
DOUTE = re.compile(
    r"[àa] v[ée]rifier|aucune condition de licence|sans fichier de licence|\(d[ée]clar[ée]e\)|non confirm|(?<![A-Za-z])(?:pas|not) (?:sous |under )?(?:CC|MIT|OFL)"
    r"|inconnue?(?![A-Za-z])|unknown|(?<![A-Za-z])(?:sauf|unless|except)(?![A-Za-z])|(?<![A-Za-z])(?-i:SA|GPL|LGPL)(?![A-Za-z])", re.I)
LIBRE = re.compile(
    r"CC0|Creative Commons Zero|(?<![A-Za-z])(?-i:MIT|OFL)(?![A-Za-z])|SIL Open Font License"
    r"|Permission is hereby granted, free of charge|CC[ -]BY(?![ -]?(?:NC|SA|ND))(?![A-Za-z])", re.I)
INTOUCHABLES = {"coredive_3d", "duel_clairiere"}
SANS_DESTINATION = "Aucun jeu du studio ne peut recevoir d'asset pour l'instant."


class Refus(Exception):
    pass


def _ignore(nom: str) -> bool:
    return nom.lower() in IGNORES


def _masque(relatif: str) -> bool:
    return any(d in MASQUES or d.startswith((".codex", "_codex")) for d in relatif.lower().split("/")[:-1])


def _est_licence(nom: str) -> bool:
    return bool(NOM_LICENCE.search(nom)) and Path(nom).suffix.lower() in {"", ".md", ".txt"}


def _chemins(ligne: str) -> list[str]:
    """Chemins explicites d'une ligne : avec un separateur ; les adresses web sont ignorees."""
    sans_adresses = re.sub(r"[a-z]+://\S+", " ", ligne, flags=re.I)
    jetons = re.findall(r"`([^`\s]*/[^`\s]*)`", sans_adresses)
    jetons += re.findall(r"[\w.*-]*(?:/[\w.*-]*)+", re.sub(r"`[^`]*`", " ", sans_adresses))
    return [jeton.lower().removeprefix("./").lstrip("/").rstrip(".") for jeton in jetons]


def _precision_jetons(jetons: list[str], chemin: str, base: str) -> int:
    """Longueur du chemin le plus precis de la ligne qui designe le fichier ou un dossier qui le contient."""
    trouve = 0
    for jeton in jetons:
        if not jeton.strip("/*."):
            continue
        # Le dossier du fichier de licence couvre tout : le nommer ne dit rien d'un fichier en particulier.
        dossier = jeton.endswith("/") and f"/{jeton}" in f"/{chemin}" and jeton.rstrip("/") != base
        fichier = chemin == jeton or chemin.endswith("/" + jeton) or ("*" in jeton and fnmatch(chemin, jeton))
        if dossier or fichier:
            trouve = max(trouve, len(jeton))
    return trouve


def _precision(ligne: str, chemin: str, base: str) -> int:
    return _precision_jetons(_chemins(ligne), chemin, base)


def _motif_mot(nom, avant="A-Za-z0-9_-"):
    return re.compile(rf"(?<![{avant}]){re.escape(nom)}(?![A-Za-z0-9_-])", re.I)


def _citations(texte: str, relatif: str, base: str, jetons: list[list[str]] | None = None) -> tuple[list[str], list[str]]:
    """Deux listes : les lignes qui designent le fichier par un chemin explicite ou son nom, seules
    capables de le confirmer libre ; celles qui le nomment sans extension, pour les restrictions et doutes."""
    chemin = relatif.lower()
    fichier = Path(chemin)
    lignes = texte.splitlines()
    if jetons is None:
        jetons = [_chemins(ligne) for ligne in lignes]
    precisions = [_precision_jetons(j, chemin, base.lower()) for j in jetons]
    maximum = max(precisions, default=0)
    sures = [ligne for ligne, p in zip(lignes, precisions) if p and p == maximum] if maximum else []
    if not sures:
        motif = _motif_mot(fichier.name, "A-Za-z0-9_./-")
        sures = [ligne for ligne in lignes if motif.search(ligne)]
    autres = []
    if not sures and len(fichier.stem) > 2 and fichier.stem not in GENERIQUES:
        motif = _motif_mot(fichier.stem)
        autres = [ligne for ligne in lignes if motif.search(ligne)]
    return sures, autres


def _extrait(lignes: list[str], motif: re.Pattern | None) -> str:
    propres = [" ".join(re.sub(r"\*\*|[`#]|^\s*\||\|\s*$", "", ligne).replace("|", " · ").split()) for ligne in lignes]
    propres = [ligne for ligne in propres if ligne]
    if not propres:
        return ""
    ligne, trouve = propres[0], None
    for candidate in propres:
        trouve = motif.search(candidate) if motif else None
        if trouve:
            ligne = candidate
            break
    debut = max(0, trouve.start() - 120) if trouve else 0
    return ("… " if debut else "") + ligne[debut:debut + 240].strip() + (" …" if len(ligne) > debut + 240 else "")


def classer(lignes: list[str]) -> tuple[str, str]:
    texte = "\n".join(lignes)
    for statut, motif in (("restreint", RESTRICTION), ("a_verifier", DOUTE), ("libre", LIBRE)):
        if motif.search(texte):
            return statut, _extrait(lignes, motif)
    return "a_verifier", _extrait(lignes, None)


def licence(fichier: Path, racine: Path, cache: dict) -> dict:
    """Ne conclut que sur le texte lu : passage qui cite le fichier, ou licence de son propre dossier."""
    dossier = fichier.parent
    while True:
        if dossier not in cache:
            try:
                noms = sorted(e.name for e in os.scandir(dossier) if e.is_file() and _est_licence(e.name))
            except OSError:
                noms = []
            elements = []
            for nom in noms:
                chemin_licence = dossier / nom
                try:
                    texte_licence = chemin_licence.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                lignes = texte_licence.splitlines()
                elements.append((chemin_licence, texte_licence, lignes, [_chemins(ligne) for ligne in lignes]))
            cache[dossier] = elements
        if cache[dossier]:
            break
        if dossier == racine or racine not in dossier.parents:
            return {"statut": "inconnue", "fichier": "", "extrait": ""}
        dossier = dossier.parent
    relatif = fichier.relative_to(racine).as_posix()
    trouves, confirmantes = [], []
    for chemin, texte, lignes, jetons in cache[dossier]:
        base = dossier.relative_to(racine).as_posix()
        sures, autres = (lignes, []) if dossier == fichier.parent else _citations(texte, relatif, base, jetons)
        confirmantes += sures
        if sures or autres:
            trouves.append((chemin, sures + autres))
    if not trouves:
        return {"statut": "a_verifier", "fichier": cache[dossier][0][0].relative_to(racine).as_posix(), "extrait": ""}
    statut, extrait = classer([ligne for _, lignes in trouves for ligne in lignes])
    source = next((c for c, lignes in trouves if classer(lignes)[0] == statut), trouves[0][0])
    if statut == "libre" and classer(confirmantes)[0] != "libre":
        statut = "a_verifier"
    return {"statut": statut, "fichier": source.relative_to(racine).as_posix(), "extrait": extrait}


def contenu(fichier: Path) -> str:
    """Signale un fichier sans geometrie ; vide quand il en a ou quand le fichier est illisible."""
    extension = fichier.suffix.lower()
    try:
        if extension == ".fbx":
            octets = fichier.read_bytes()
            if b"PolygonVertexIndex" in octets or b"FBX" not in octets[:64]:
                return ""
            anime = b"AnimationCurve" in octets
        elif extension in (".glb", ".gltf"):
            with fichier.open("rb") as flux:
                if extension == ".glb":
                    entete = flux.read(20)
                    if entete[:4] != b"glTF" or entete[16:20] != b"JSON":
                        return ""
                    brut = flux.read(int.from_bytes(entete[12:16], "little"))
                else:
                    brut = flux.read()
            document = json.loads(brut)
            if document.get("meshes"):
                return ""
            anime = bool(document.get("animations"))
        else:
            return ""
    except (OSError, ValueError, AttributeError):
        return ""
    return "animation seule" if anime else "sans géométrie"


def inventorier(projet: dict) -> list[dict]:
    racine = Path(projet["dossier"])
    departs = [racine / d for d in projet.get("assets") or [""]]
    cache: dict = {}
    trouves = {}
    for depart in departs:
        if racine.resolve() != depart.resolve() and racine.resolve() not in depart.resolve().parents:
            continue
        for dossier, sous_dossiers, fichiers in os.walk(depart):
            sous_dossiers[:] = [d for d in sous_dossiers if not _ignore(d)]
            for nom in fichiers:
                chemin = Path(dossier) / nom
                extension = chemin.suffix.lower()
                categorie = CATEGORIES.get(extension)
                if categorie is None:
                    continue
                try:
                    infos = chemin.stat()
                except OSError:
                    continue
                relatif = chemin.relative_to(racine).as_posix()
                trouves[relatif] = {
                    "chemin": relatif, "nom": nom, "dossier": Path(relatif).parent.as_posix(),
                    "extension": extension[1:], "taille": infos.st_size, "date": int(infos.st_mtime),
                    "apercu": extension in APERCU if categorie == "3d" else True, "licence": licence(chemin, racine, cache),
                    "contenu": contenu(chemin) if categorie == "3d" else "", "categorie": categorie,
                    "id": hashlib.sha1(relatif.encode("utf-8")).hexdigest()[:16],
                    "masque": not projet.get("assets") and _masque(relatif),
                }
    return [trouves[c] for c in sorted(trouves, key=str.lower)]


def valider_reglage(valeur) -> dict:
    if not isinstance(valeur, dict):
        raise Refus("Réglage illisible.")
    echelle = valeur.get("echelle", 1)
    rotation = valeur.get("rotation", [0, 0, 0])
    if isinstance(echelle, bool) or not isinstance(echelle, (int, float)) or not 0.001 <= echelle <= 1000:
        raise Refus("Échelle attendue entre 0,001 et 1000.")
    if not isinstance(rotation, list) or len(rotation) != 3 or any(r not in (0, 90, 180, 270) for r in rotation):
        raise Refus("Rotation attendue par pas de 90 degrés.")
    return {"echelle": float(echelle), "rotation": [int(r) for r in rotation]}


def valider_planche(valeur) -> dict:
    bornes = {"colonnes": 256, "lignes": 256, "ips": 60}
    if not isinstance(valeur, dict):
        raise Refus("Réglage illisible.")
    for cle, maximum in bornes.items():
        nombre = valeur.get(cle)
        if isinstance(nombre, bool) or not isinstance(nombre, int) or not 1 <= nombre <= maximum:
            raise Refus(f"Valeur de « {cle} » attendue entre 1 et {maximum}.")
    cases = valeur["colonnes"] * valeur["lignes"]
    images = valeur.get("images", cases)
    if isinstance(images, bool) or not isinstance(images, int) or not 1 <= images <= cases:
        raise Refus(f"Nombre d'images attendu entre 1 et {cases}.")
    return {**{cle: valeur[cle] for cle in bornes}, "images": images}


def _ps(chemin) -> str:
    return "'" + str(chemin).replace("'", "''") + "'"


class Assets:
    def __init__(self, projets: dict, donnees: Path, jeux: Path):
        self.projets = projets
        self.donnees = Path(donnees)
        self.jeux = Path(jeux)
        self.cache: dict[str, list[dict]] = {}
        self.verrou = threading.Lock()
        self.verrous: dict[str, threading.Lock] = {}

    def inventaire(self, projet_id: str, actualiser: bool = False) -> list[dict]:
        if not actualiser and projet_id in self.cache:
            return self.cache[projet_id]
        verrou = self.verrous.setdefault(projet_id, threading.Lock())
        with verrou:
            if actualiser or projet_id not in self.cache:
                self.cache[projet_id] = inventorier(self.projets[projet_id])
            return self.cache[projet_id]

    def precharger(self) -> None:
        for projet_id in self.projets:
            try:
                self.inventaire(projet_id)
            except Exception:
                pass

    def lister(self, projet_id: str, categorie: str = "3d", filtre: str = "", page: int = 1,
               actualiser: bool = False, tout: bool = False) -> dict:
        complet = self.inventaire(projet_id, actualiser)
        inventaire = [a for a in complet if tout or not a["masque"]]
        trouves = [a for a in inventaire if a["categorie"] == categorie and filtre.lower() in a["chemin"].lower()]
        pages = max(1, -(-len(trouves) // PAR_PAGE))
        page = min(max(1, page), pages)
        reglages = self.reglages(projet_id)
        return {
            "total": len(trouves), "page": page, "pages": pages,
            "masques": 0 if tout else sum(a["masque"] and a["categorie"] == categorie and filtre.lower() in a["chemin"].lower()
                                          for a in complet),
            "comptes": {c: sum(a["categorie"] == c for a in inventaire) for c in ("3d", "2d", "son")},
            "elements": [{**a, "reglage": reglages.get(a["chemin"]),
                          "vignette": categorie == "3d" and self.vignette(projet_id, a).is_file()}
                         for a in trouves[(page - 1) * PAR_PAGE:page * PAR_PAGE]],
        }

    def _donner(self, projet_id: str, cle: str, valeur: str, categories: tuple) -> tuple[dict, Path]:
        """Seul un element de l'inventaire donne acces a un fichier, et jamais hors du projet."""
        racine = Path(self.projets[projet_id]["dossier"])
        for asset in self.inventaire(projet_id):
            if asset[cle] == valeur and asset["categorie"] in categories:
                fichier = racine / asset["chemin"]
                if fichier.is_file() and racine.resolve() in fichier.resolve().parents:
                    reglage = self.reglages(projet_id).get(asset["chemin"])
                    return {**asset, "reglage": reglage}, fichier
        raise Refus("Fichier absent de l'inventaire.")

    def trouver(self, projet_id: str, chemin: str) -> tuple[dict, Path]:
        return self._donner(projet_id, "chemin", chemin, ("3d",))

    def media(self, projet_id: str, identifiant: str) -> tuple[dict, Path]:
        return self._donner(projet_id, "id", identifiant, ("2d", "son"))

    def fichier_reglages(self, projet_id: str) -> Path:
        return self.donnees / "assets" / f"{projet_id}.json"

    def reglages(self, projet_id: str) -> dict:
        try:
            valeur = json.loads(self.fichier_reglages(projet_id).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return valeur if isinstance(valeur, dict) else {}

    def regler(self, projet_id: str, chemin: str, valeur) -> dict:
        self.trouver(projet_id, chemin)
        return self._enregistrer(projet_id, chemin, valider_reglage(valeur))

    def regler_planche(self, projet_id: str, identifiant: str, valeur) -> dict:
        asset, _ = self.media(projet_id, identifiant)
        if asset["categorie"] != "2d":
            raise Refus("Réglage de planche réservé aux images.")
        return self._enregistrer(projet_id, asset["chemin"], valider_planche(valeur))

    def _enregistrer(self, projet_id: str, chemin: str, reglage: dict) -> dict:
        with self.verrou:
            tous = self.reglages(projet_id)
            tous[chemin] = reglage
            ecrire_json(self.fichier_reglages(projet_id), tous)
        return reglage

    def vignette(self, projet_id: str, asset: dict) -> Path:
        cle = f"{projet_id}|{asset['chemin']}|{asset['date']}"
        return self.donnees / "vignettes" / (hashlib.sha1(cle.encode("utf-8")).hexdigest() + ".png")

    def destinations(self) -> list[str]:
        if not self.jeux.is_dir():
            return []
        return sorted(d.name for d in self.jeux.iterdir() if d.is_dir() and d.name.lower() not in INTOUCHABLES)

    def preparer_import(self, projet_id: str, chemin: str, jeu: str) -> dict:
        asset, fichier = self.trouver(projet_id, chemin)
        if asset["licence"]["statut"] != "libre":
            raise Refus("Licence libre non confirmée pour ce fichier : aucune copie proposée.")
        destinations = self.destinations()
        if not destinations:
            raise Refus(SANS_DESTINATION)
        if jeu not in destinations:
            raise Refus("Destination inconnue.")
        racine = Path(self.projets[projet_id]["dossier"]).resolve()
        sources, manquants = [fichier], []
        if asset["extension"] == "gltf":
            try:
                contenu = json.loads(fichier.read_text(encoding="utf-8"))
                uris = [e["uri"] for cle in ("buffers", "images") for e in contenu.get(cle, []) if "uri" in e]
            except (OSError, ValueError, TypeError, AttributeError) as erreur:
                raise Refus("Fichier glTF illisible : dépendances inconnues.") from erreur
            for uri in uris:
                if uri.startswith("data:"):
                    continue
                source = fichier.parent / unquote(uri)
                if source.is_file() and racine in source.resolve().parents:
                    sources.append(source)
                else:
                    manquants.append(uri)
        cible = self.jeux / jeu / "assets" / "importes" / fichier.stem
        lignes = [f"New-Item -ItemType Directory -Force {_ps(cible)}"]
        for source in sources:
            try:
                sous_dossier = source.parent.resolve().relative_to(fichier.parent.resolve())
            except ValueError:
                manquants.append(source.name)
                continue
            if str(sous_dossier) != ".":
                lignes.append(f"New-Item -ItemType Directory -Force {_ps(cible / sous_dossier)}")
            lignes.append(f"Copy-Item -LiteralPath {_ps(source)} -Destination {_ps(cible / sous_dossier)}")
        texte_licence = racine / asset["licence"]["fichier"]
        lignes.append(f"Copy-Item -LiteralPath {_ps(texte_licence)} -Destination {_ps(cible)}")
        return {"commande": "\n".join(lignes), "destination": cible.as_posix(), "manquants": manquants}
