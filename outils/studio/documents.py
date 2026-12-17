import hashlib
import os
import posixpath
import re
import threading
import unicodedata
from pathlib import Path
from urllib.parse import unquote

TEXTES = {".md", ".txt"}
IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
          ".gif": "image/gif", ".svg": "image/svg+xml"}
WEB = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
IGNORES = {".godot", ".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "build"}
# En cas de doute, le nom est ecarte : racines cherchees n'importe ou dans le nom, hors mots connus.
RACINES_SENSIBLES = re.compile(r"token|secret|password|passwd|credential|jeton|id_rsa|id_ed25519")
MOTS_CONNUS = re.compile(r"(?:tokeni[sz](?:er|ation|e)s?|tokens?_usage|secretariat|secretaire|jetonnier)(?![a-z])")
MOTS_SENSIBLES = {"key", "keys", "cle", "cles", "clef", "clefs", "passe", "mdp", "pwd", "auth", "prive", "prives",
                  "privee", "privees", "private"}
CLE_COLLEE = re.compile(r"(?:api|ssh|access|app|client|master|private)(?:key|cle)s?")
EXTENSIONS_SENSIBLES = (".pem", ".key", ".pfx", ".p12")
MASQUES = {".claude", ".agents", ".opencode", "archives", "_archives", "tmp", "scratch"}
FICHIERS_MAX = 2000
TAILLE_MAX = 1024 * 1024
LIEN = re.compile(r"!?\[[^\]\n]*\]\(\s*<?([^)>\s]+)>?(?:\s+\"[^\"\n]*\")?\s*\)")
RESULTATS_MAX = 100


class Introuvable(Exception):
    pass


def nom_sensible(nom: str) -> bool:
    # « passé » (le temps) n'est pas « passe » (mot de passe) : ecarte avant le retrait des accents.
    nom = re.sub(r"(?i)pass\u00e9e?s?", " ", unicodedata.normalize("NFC", nom))
    simple = "".join(c for c in unicodedata.normalize("NFKD", nom) if not unicodedata.combining(c))
    bas = simple.lower()
    if bas.startswith(".env") or bas.endswith(EXTENSIONS_SENSIBLES) or RACINES_SENSIBLES.search(MOTS_CONNUS.sub(" ", bas)):
        return True
    mots = [mot.lower() for mot in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", simple)]
    return any(mot in MOTS_SENSIBLES or CLE_COLLEE.fullmatch(mot) for mot in mots)


def sensible(relatif: str) -> bool:
    return any(nom_sensible(partie) for partie in relatif.split("/"))


def masque(relatif: str) -> bool:
    return any(d in MASQUES or d.startswith("_codex") for d in relatif.lower().split("/")[:-1])


def _dedans(racine: Path, fichier: Path) -> bool:
    """Le fichier reel, liens et jonctions suivis, reste dans le projet et n'est pas un fichier exclu."""
    try:
        reel = fichier.resolve().relative_to(racine.resolve())
    except (OSError, ValueError):
        return False
    return not sensible(reel.as_posix())


def inventorier(racine: Path, extensions: set) -> tuple[dict, list]:
    trouves, resumes = {}, []
    for dossier, sous_dossiers, fichiers in os.walk(racine):
        sous_dossiers[:] = [d for d in sous_dossiers
                            if d.lower() not in IGNORES and not nom_sensible(d)
                            and _dedans(racine, Path(dossier) / d)]
        relatif_dossier = Path(dossier).relative_to(racine).as_posix()
        if len(fichiers) > FICHIERS_MAX:
            resumes.append({"dossier": relatif_dossier, "fichiers": len(fichiers)})
            continue
        for nom in fichiers:
            extension = os.path.splitext(nom)[1].lower()
            if extension not in extensions or nom_sensible(nom):
                continue
            relatif = nom if relatif_dossier == "." else f"{relatif_dossier}/{nom}"
            identifiant = hashlib.sha1(relatif.encode("utf-8")).hexdigest()[:16]
            trouves[identifiant] = {"id": identifiant, "chemin": relatif, "extension": extension}
    return trouves, resumes


def groupe(chemin: str) -> str:
    parties = chemin.split("/")
    if len(parties) == 1:
        return "À la racine"
    if "_contexte" in parties[:-1]:
        return "Contexte"
    if parties[0].lower() in {"design", "docs", "_docs"}:
        return "Conception"
    return "Autres"


def references(texte: str) -> list[list[str]]:
    """Chemins cites apres « réf: » pour chaque puce de premier niveau des actions ouvertes."""
    resultat, dedans = [], False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dedans = ligne[3:].strip().lower().startswith("actions ouvertes")
            continue
        if not dedans:
            continue
        if re.match(r"^(?:[-*]|\d+\.)\s+", ligne):
            resultat.append([])
        elif not ligne.startswith((" ", "\t")):
            continue
        suite = re.search(r"r[ée]f\s*:\s*(.*)", ligne, re.I)
        if suite and resultat:
            resultat[-1] += re.findall(r"`([^`]+)`", suite.group(1))
    return resultat


class Documents:
    def __init__(self, racines: dict[str, Path], listes: dict[str, set] | None = None):
        """listes : extensions montrees dans l'arborescence d'un projet, en plus des textes."""
        self.racines = {cle: Path(valeur) for cle, valeur in racines.items()}
        self.listes = listes or {}
        self.cache: dict[str, tuple[dict, list]] = {}
        self.verrou = threading.Lock()

    def inventaire(self, projet: str, actualiser: bool = False) -> tuple[dict, list]:
        with self.verrou:
            if actualiser or projet not in self.cache:
                extensions = TEXTES | set(IMAGES) | (set(WEB) if projet in self.listes else set())
                self.cache[projet] = inventorier(self.racines[projet], extensions)
            return self.cache[projet]

    def montres(self, projet: str) -> set:
        return TEXTES | self.listes.get(projet, set())

    def arborescence(self, projet: str, actualiser: bool = False, tout: bool = False) -> dict:
        trouves, resumes = self.inventaire(projet, actualiser)
        liste = sorted((a for a in trouves.values() if a["extension"] in self.montres(projet)),
                       key=lambda a: a["chemin"].lower())
        complet = len(liste)
        if not tout:
            liste = [a for a in liste if not masque(a["chemin"])]
        groupes: dict[str, list] = {}
        for a in liste:
            if projet in self.listes:
                nom = a["chemin"].split("/")[0] if "/" in a["chemin"] else "À la racine"
            else:
                nom = groupe(a["chemin"])
            genre = "image" if a["extension"] in IMAGES else "maquette" if a["extension"] == ".html" else "texte"
            groupes.setdefault(nom, []).append({"id": a["id"], "chemin": a["chemin"], "genre": genre})
        ordre = ["À la racine", "Contexte", "Conception"]
        noms = sorted(groupes, key=lambda n: (ordre.index(n) if n in ordre else len(ordre), n.lower()))
        return {"total": len(liste), "masques": complet - len(liste), "resumes": resumes,
                "groupes": [{"nom": n, "documents": groupes[n]} for n in noms]}

    def fichier(self, projet: str, identifiant: str) -> tuple[dict, Path]:
        element = self.inventaire(projet)[0].get(identifiant)
        if element is not None:
            chemin = self.racines[projet] / element["chemin"]
            if chemin.is_file() and _dedans(self.racines[projet], chemin):
                return element, chemin
        raise Introuvable(identifiant)

    def par_chemin(self, projet: str, relatif: str) -> dict | None:
        cherche = posixpath.normpath(relatif.replace("\\", "/")).lower()
        for element in self.inventaire(projet)[0].values():
            if element["chemin"].lower() == cherche:
                return element
        return None

    def _cible(self, projet: str, base: str, lien: str) -> dict | None:
        adresse, _, ancre = lien.partition("#")
        if not adresse or re.match(r"^[a-z][a-z0-9+.-]*:", adresse, re.I):
            return None
        adresse = unquote(adresse)
        relatif = adresse.lstrip("/") if adresse.startswith("/") else posixpath.join(base, adresse)
        element = self.par_chemin(projet, relatif)
        if element is None or element["extension"] not in TEXTES | set(IMAGES):
            return None
        return {"id": element["id"], "image": element["extension"] in IMAGES, "ancre": ancre}

    def lire(self, projet: str, identifiant: str) -> dict:
        element, chemin = self.fichier(projet, identifiant)
        if element["extension"] not in TEXTES:
            raise Introuvable(identifiant)
        with chemin.open("rb") as flux:
            octets = flux.read(TAILLE_MAX + 1)
        texte = octets[:TAILLE_MAX].decode("utf-8-sig", errors="replace")
        base = posixpath.dirname(element["chemin"])
        cibles = {lien: cible for lien in set(LIEN.findall(texte))
                  if (cible := self._cible(projet, base, lien)) is not None}
        return {"id": identifiant, "chemin": element["chemin"], "texte": texte,
                "markdown": element["extension"] == ".md", "tronque": len(octets) > TAILLE_MAX, "cibles": cibles}

    def rechercher(self, projet: str, question: str, tout: bool = False) -> list[dict]:
        question = question.strip().lower()
        if len(question) < 2:
            return []
        resultats = []
        documents = sorted(self.inventaire(projet)[0].values(), key=lambda a: a["chemin"].lower())
        for element in documents:
            if element["extension"] not in TEXTES or (not tout and masque(element["chemin"])):
                continue
            try:
                texte = self.lire_brut(projet, element["id"])
            except (Introuvable, OSError):
                continue
            lignes = [ligne.strip() for ligne in texte.splitlines() if question in ligne.lower()]
            if lignes or question in element["chemin"].lower():
                extraits = []
                for ligne in lignes[:3]:
                    debut = max(0, ligne.lower().find(question) - 60)
                    extraits.append(ligne[debut:debut + 160])
                resultats.append({"id": element["id"], "chemin": element["chemin"],
                                  "nombre": len(lignes), "extraits": extraits})
            if len(resultats) >= RESULTATS_MAX:
                break
        return resultats

    def lire_brut(self, projet: str, identifiant: str) -> str:
        _, chemin = self.fichier(projet, identifiant)
        with chemin.open("rb") as flux:
            return flux.read(TAILLE_MAX).decode("utf-8-sig", errors="replace")
