"""Onglet Titrage : repertoire de polices generees par Qwen, images et demandes."""
import json
import re
import threading
import uuid
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request, send_from_directory

from stockage import ecrire_json

NUMERO = re.compile(r"[0-9]+")
CLE = re.compile(r"[a-z0-9-]+")
ETATS = ("a_faire", "fait", "abandonne")
ETATS_POLICE = ("a_valider", "validee", "invalidee")
TYPES = ("nouveau_titre", "modifier_police", "nouvelle_police", "regenerer_police")
TEXTE_MAX = 60
DIRECTION_MAX = 600
NOM_MAX = 120
MOTIF_MAX = 300


class PoliceInconnue(Exception):
    pass


def racine_design(ici: Path | None = None) -> Path:
    depart = Path(ici).resolve() if ici is not None else Path(__file__).resolve()
    if depart.is_file() or depart.suffix == ".py":
        depart = depart.parent
    for parent in (depart, *depart.parents):
        if (parent / "DESIGN" / "appli_studio").is_dir():
            return parent / "DESIGN"
    return Path(__file__).resolve().parents[3] / "DESIGN"


def _texte(valeur, maximum: int) -> str:
    if not isinstance(valeur, str):
        raise ValueError("Texte attendu.")
    texte = valeur.strip()
    if not texte:
        raise ValueError("Texte vide.")
    if len(texte) > maximum:
        raise ValueError("Texte trop long.")
    return texte


def _numero(valeur) -> int:
    if isinstance(valeur, bool) or not isinstance(valeur, int) or valeur < 0:
        raise ValueError("Numéro de police invalide.")
    return valeur


def _motif(valeur) -> str:
    if valeur is None:
        return ""
    if not isinstance(valeur, str):
        raise ValueError("Motif invalide.")
    motif = valeur.strip()
    if len(motif) > MOTIF_MAX:
        raise ValueError("Motif trop long.")
    return motif


def normaliser(valeur, dossier_images: Path) -> list[dict]:
    if not isinstance(valeur, dict) or not isinstance(valeur.get("versions"), list):
        raise ValueError("Source des titrages invalide.")
    polices = []
    for version in valeur["versions"]:
        if not isinstance(version, dict):
            continue
        numero = version.get("numero")
        if isinstance(numero, bool) or not isinstance(numero, int) or numero < 0:
            continue
        nom = version.get("nom") if isinstance(version.get("nom"), str) else ""
        direction = version.get("direction") if isinstance(version.get("direction"), str) else ""
        brutes = version.get("titres") if isinstance(version.get("titres"), list) else []
        titres = []
        for titre in brutes:
            if not isinstance(titre, dict):
                continue
            cle = titre.get("cle")
            if not isinstance(cle, str) or not CLE.fullmatch(cle):
                continue
            present = (dossier_images / str(numero) / f"{cle}.png").is_file()
            titres.append({
                "cle": cle,
                "texte": titre.get("texte") if isinstance(titre.get("texte"), str) else "",
                "usage": titre.get("usage") if isinstance(titre.get("usage"), str) else "",
                "prompt": titre.get("prompt") if isinstance(titre.get("prompt"), str) else "",
                "image": f"/api/titrages/image/{numero}/{cle}.png",
                "present": present,
            })
        exemple = next((t["cle"] for t in titres if t["present"]), titres[0]["cle"] if titres else "")
        polices.append({
            "numero": numero,
            "nom": nom,
            "direction": direction,
            "nombre": len(titres),
            "manquants": sum(1 for t in titres if not t["present"]),
            "exemple": exemple,
            "titres": titres,
        })
    return polices


class EtatsTitrages:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "titrages_etats.json"
        self.verrou = threading.Lock()

    def _lire(self) -> dict:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return {}
        if not isinstance(valeur, dict):
            return {}
        etats = {}
        for cle, entree in valeur.items():
            if not isinstance(cle, str) or not NUMERO.fullmatch(cle):
                continue
            if isinstance(entree, str):
                etat, motif = entree, ""
            elif isinstance(entree, dict):
                etat = entree.get("etat")
                motif = entree.get("motif") if isinstance(entree.get("motif"), str) else ""
            else:
                continue
            if etat not in ETATS_POLICE:
                continue
            propre = {"etat": etat, "motif": motif}
            if isinstance(entree, dict) and isinstance(entree.get("date"), str):
                propre["date"] = entree["date"]
            etats[cle] = propre
        return etats

    def lire(self) -> dict:
        with self.verrou:
            return {cle: dict(valeur) for cle, valeur in self._lire().items()}

    def etat(self, numero: int) -> str:
        entree = self.lire().get(str(numero))
        return entree["etat"] if entree else "a_valider"

    def definir(self, numero: int, etat: str, motif: str = "") -> None:
        if etat not in ETATS_POLICE:
            raise ValueError("État invalide.")
        with self.verrou:
            etats = self._lire()
            etats[str(numero)] = {
                "etat": etat,
                "motif": motif,
                "date": datetime.now().isoformat(timespec="seconds"),
            }
            ecrire_json(self.fichier, etats)


class Titrages:
    def __init__(self, racine: Path, donnees: Path):
        self.racine = Path(racine)
        self.fichier = self.racine / "appli_studio" / "titrages.json"
        self.images = self.racine / "appli_studio" / "maquette" / "img" / "titrage"
        self.etats = EtatsTitrages(Path(donnees))

    def lire(self) -> tuple[list[dict], str]:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except FileNotFoundError:
            return [], "Source des titrages introuvable."
        except OSError:
            return [], "Source des titrages illisible."
        except ValueError:
            return [], "Source des titrages invalide."
        try:
            return normaliser(valeur, self.images), ""
        except ValueError:
            return [], "Source des titrages invalide."

    def etat(self, numero: int) -> str:
        return self.etats.etat(numero)

    def definir_etat(self, numero: int, etat: str, motif: str = "") -> None:
        self.etats.definir(numero, etat, motif)

    def liste(self) -> dict:
        polices, erreur = self.lire()
        etats = self.etats.lire()
        for police in polices:
            entree = etats.get(str(police["numero"]))
            police["etat"] = entree["etat"] if entree else "a_valider"
        visibles = [p for p in polices if p["etat"] != "invalidee"]
        return {
            "polices": visibles,
            "a_valider": sum(1 for p in visibles if p["etat"] == "a_valider"),
            "erreur": erreur,
        }

    def police(self, numero: int) -> dict | None:
        polices, _ = self.lire()
        return next((p for p in polices if p["numero"] == numero), None)


class DemandesTitrages:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "titrages_demandes.json"
        self.verrou = threading.Lock()

    def _lire(self) -> list[dict]:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return []
        if not isinstance(valeur, list):
            return []
        return [dict(d) for d in valeur if isinstance(d, dict) and isinstance(d.get("id"), str) and d["id"]]

    def liste(self) -> list[dict]:
        with self.verrou:
            return self._lire()

    def ajouter(self, demande: dict) -> dict:
        with self.verrou:
            demandes = self._lire()
            if demande.get("type") == "regenerer_police":
                existante = next((d for d in demandes if d.get("type") == "regenerer_police"
                                  and d.get("police") == demande.get("police") and d.get("etat") == "a_faire"), None)
                if existante is not None:
                    return dict(existante)
            demandes.append(dict(demande))
            ecrire_json(self.fichier, demandes)
        return dict(demande)

    def changer_etat(self, identifiant: str, etat: str) -> dict | None:
        if etat not in ETATS:
            raise ValueError("État invalide.")
        with self.verrou:
            demandes = self._lire()
            cible = next((d for d in demandes if d["id"] == identifiant), None)
            if cible is None:
                return None
            cible["etat"] = etat
            ecrire_json(self.fichier, demandes)
            return dict(cible)


def preparer_demande(valeur: dict, titrages: Titrages) -> dict:
    if not isinstance(valeur, dict):
        raise ValueError("Demande invalide.")
    type_demande = valeur.get("type")
    if type_demande not in TYPES:
        raise ValueError("Type de demande invalide.")
    propre = {
        "id": uuid.uuid4().hex,
        "date": datetime.now().isoformat(timespec="seconds"),
        "etat": "a_faire",
        "type": type_demande,
    }
    if type_demande == "nouvelle_police":
        propre["nom"] = _texte(valeur.get("nom"), NOM_MAX)
        propre["direction"] = _texte(valeur.get("direction"), DIRECTION_MAX)
        return propre
    numero = _numero(valeur.get("police"))
    if titrages.police(numero) is None:
        raise PoliceInconnue()
    propre["police"] = numero
    if type_demande == "nouveau_titre":
        propre["texte"] = _texte(valeur.get("texte"), TEXTE_MAX)
    elif type_demande == "regenerer_police":
        propre["nom"] = _texte(valeur.get("nom"), NOM_MAX)
        propre["direction"] = _texte(valeur.get("direction"), DIRECTION_MAX)
        propre["motif"] = _motif(valeur.get("motif"))
    else:
        propre["direction"] = _texte(valeur.get("direction"), DIRECTION_MAX)
    return propre


def brancher_titrages(app: Flask, donnees: Path, racine: Path | None = None) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("titrages", __name__)
    titrages = Titrages(Path(racine) if racine is not None else racine_design(), donnees)
    demandes = DemandesTitrages(donnees)

    @routes.get("/api/titrages")
    def liste():
        return jsonify(titrages.liste())

    @routes.get("/api/titrages/image/<numero>/<cle>.png")
    def image(numero, cle):
        if not NUMERO.fullmatch(numero or "") or not CLE.fullmatch(cle or ""):
            abort(404)
        base = titrages.images.resolve()
        dossier = (titrages.images / numero).resolve()
        cible = (dossier / f"{cle}.png").resolve()
        if (base != dossier and base not in dossier.parents) or cible.parent != dossier:
            abort(404)
        if titrages.etat(int(numero)) == "invalidee":
            abort(404)
        if not cible.is_file():
            abort(404)
        return send_from_directory(dossier, cible.name, mimetype="image/png", max_age=0)

    @routes.get("/api/titrages/demandes")
    def liste_demandes():
        return jsonify(demandes.liste())

    @routes.post("/api/titrages/demande")
    def deposer_demande():
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            return jsonify(erreur="Demande invalide."), 400
        try:
            propre = preparer_demande(valeur, titrages)
        except PoliceInconnue:
            return jsonify(erreur="Police inconnue."), 404
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        try:
            enregistree = demandes.ajouter(propre)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, demande=enregistree), 201

    @routes.post("/api/titrages/demande/etat")
    def etat_demande():
        valeur = request.get_json(silent=True)
        identifiant = valeur.get("id") if isinstance(valeur, dict) else None
        etat = valeur.get("etat") if isinstance(valeur, dict) else None
        if not isinstance(identifiant, str) or not identifiant.strip() or etat not in ETATS:
            return jsonify(erreur="Demande ou état invalide."), 400
        try:
            changee = demandes.changer_etat(identifiant.strip(), etat)
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        if changee is None:
            return jsonify(erreur="Demande inconnue."), 404
        if changee.get("type") == "regenerer_police" and etat == "fait":
            try:
                titrages.definir_etat(changee["police"], "a_valider")
            except (OSError, KeyError, ValueError) as erreur:
                return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, demande=changee)

    @routes.post("/api/titrages/police/etat")
    def etat_police():
        valeur = request.get_json(silent=True)
        if not isinstance(valeur, dict):
            return jsonify(erreur="Demande invalide."), 400
        try:
            numero = _numero(valeur.get("police"))
            etat = valeur.get("etat")
            if etat not in ("validee", "invalidee"):
                raise ValueError("État invalide.")
            motif = _motif(valeur.get("motif"))
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        police = titrages.police(numero)
        if police is None:
            return jsonify(erreur="Police inconnue."), 404
        try:
            if etat == "validee":
                titrages.definir_etat(numero, "validee", motif)
                return jsonify(ok=True, police=numero, etat="validee")
            titrages.definir_etat(numero, "invalidee", motif)
            demande = {
                "id": uuid.uuid4().hex,
                "date": datetime.now().isoformat(timespec="seconds"),
                "etat": "a_faire",
                "type": "regenerer_police",
                "police": numero,
                "nom": police["nom"],
                "direction": police["direction"],
                "motif": motif,
            }
            enregistree = demandes.ajouter(demande)
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True, police=numero, etat="invalidee", demande=enregistree)

    app.register_blueprint(routes)
