import hashlib
import json
import os
import re
import threading
from pathlib import Path
from urllib.parse import unquote

from stockage import ecrire_json

EXTENSIONS = {".glb", ".gltf", ".fbx", ".obj"}
APERCU = {".glb", ".gltf", ".fbx"}
IGNORES = {".godot", ".git", "build", "node_modules", "__pycache__", ".venv", "venv", "tmp"}
GENERIQUES = {"assets", "models", "model", "data", "textures", "glb", "gltf", "fbx", "obj"}
NOM_LICENCE = re.compile(r"licen[cs]e", re.I)
INTOUCHABLES = {"coredive_3d", "duel_clairiere"}
SANS_DESTINATION = "Aucun jeu du studio ne peut recevoir d'asset pour l'instant."


class Refus(Exception):
    pass


def _ignore(nom: str) -> bool:
    return nom.lower() in IGNORES or nom.startswith((".codex", "_codex"))


def _est_licence(nom: str) -> bool:
    return bool(NOM_LICENCE.search(nom)) and Path(nom).suffix.lower() in {"", ".md", ".txt"}


def licence(fichier: Path, racine: Path, cache: dict) -> dict:
    dossier = fichier.parent
    while True:
        if dossier not in cache:
            try:
                noms = sorted(e.name for e in os.scandir(dossier) if e.is_file() and _est_licence(e.name))
            except OSError:
                noms = []
            cache[dossier] = [(dossier / n, (dossier / n).read_text(encoding="utf-8", errors="replace")) for n in noms]
        if cache[dossier]:
            break
        if dossier == racine or racine not in dossier.parents:
            return {"statut": "inconnue", "fichier": ""}
        dossier = dossier.parent
    indices = [n for n in (fichier.stem, fichier.parent.name) if len(n) > 2 and n.lower() not in GENERIQUES]
    for chemin, texte in cache[dossier]:
        cite = any(re.search(rf"(?<![A-Za-z0-9]){re.escape(n)}(?![A-Za-z0-9])", texte, re.I) for n in indices)
        if dossier == fichier.parent or cite:
            return {"statut": "connue", "fichier": chemin.relative_to(racine).as_posix()}
    return {"statut": "a_verifier", "fichier": cache[dossier][0][0].relative_to(racine).as_posix()}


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
                if extension not in EXTENSIONS:
                    continue
                try:
                    infos = chemin.stat()
                except OSError:
                    continue
                relatif = chemin.relative_to(racine).as_posix()
                trouves[relatif] = {
                    "chemin": relatif, "nom": nom, "dossier": Path(relatif).parent.as_posix(),
                    "extension": extension[1:], "taille": infos.st_size, "date": int(infos.st_mtime),
                    "apercu": extension in APERCU, "contenu": contenu(chemin), "licence": licence(chemin, racine, cache),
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


def _ps(chemin) -> str:
    return "'" + str(chemin).replace("'", "''") + "'"


class Assets:
    def __init__(self, projets: dict, donnees: Path, jeux: Path):
        self.projets = projets
        self.donnees = Path(donnees)
        self.jeux = Path(jeux)
        self.cache: dict[str, list[dict]] = {}
        self.verrou = threading.Lock()

    def lister(self, projet_id: str, actualiser: bool = False) -> list[dict]:
        with self.verrou:
            if actualiser or projet_id not in self.cache:
                self.cache[projet_id] = inventorier(self.projets[projet_id])
            inventaire = self.cache[projet_id]
        reglages = self.reglages(projet_id)
        return [{**a, "reglage": reglages.get(a["chemin"]), "vignette": self.vignette(projet_id, a).is_file()}
                for a in inventaire]

    def trouver(self, projet_id: str, chemin: str) -> tuple[dict, Path]:
        """Seul un chemin present dans l'inventaire donne acces a un fichier."""
        for asset in self.lister(projet_id):
            if asset["chemin"] == chemin:
                fichier = Path(self.projets[projet_id]["dossier"]) / asset["chemin"]
                if fichier.is_file():
                    return asset, fichier
        raise Refus("Fichier absent de l'inventaire.")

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
        reglage = valider_reglage(valeur)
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
        if asset["licence"]["statut"] != "connue":
            raise Refus("Licence non établie pour ce fichier : aucune copie proposée.")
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
