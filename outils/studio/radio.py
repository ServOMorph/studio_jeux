"""Webradio du studio : ecoute des musiques des jeux, validation, suppression et nouvelle generation par le portail VertIA."""
import hashlib
import json
import shutil
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request, send_file

from stockage import ecrire_json

PORTAIL = Path(r"D:\ServOMorph\VertIA_v3\vertia_gen.py")
SESSION = "studio_jeux"
EXTENSIONS = {".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".flac": "audio/flac", ".m4a": "audio/mp4"}
DOSSIERS_MUSIQUE = {"music", "musique", "musiques", "musics", "bgm"}
EXCLUS = {"build", "node_modules", "archives", "archive", "__pycache__", "addons", "tests"}
PROFONDEUR = 4
FRAICHEUR = 60
DUREE_DEFAUT = 60
DELAI_GENERATION = 3600
PROMPT_MAX = 1000


def generer_portail(prompt: str, duree: int, graine: int) -> Path:
    """Une musique instrumentale par le portail ; rend le fichier produit ou leve RuntimeError."""
    try:
        fait = subprocess.run(
            [sys.executable, "-X", "utf8", str(PORTAIL), "musique.generer", "--session", SESSION, "--prompt", prompt,
             "--param", f"duree={duree}", f"seed={graine}", "instrumental=true", "--timeout", str(DELAI_GENERATION)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=DELAI_GENERATION + 60,
            stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as erreur:
        raise RuntimeError(str(erreur)) from erreur
    fichiers = [Path(l.strip()) for l in fait.stdout.splitlines() if Path(l.strip()).suffix.lower() in EXTENSIONS]
    if fait.returncode != 0 or not fichiers or not fichiers[0].is_file():
        raise RuntimeError((fait.stderr.strip().splitlines() or ["le portail n'a rendu aucun fichier"])[-1][:300])
    return fichiers[0]


def musiques_du_jeu(dossier: Path) -> list[Path]:
    """Fichiers audio des dossiers de musique du jeu, sans descendre trop bas."""
    trouves = []

    def visiter(courant: Path, niveau: int, dedans: bool) -> None:
        try:
            enfants = sorted(courant.iterdir())
        except OSError:
            return
        for enfant in enfants:
            nom = enfant.name.lower()
            if enfant.is_dir():
                if niveau < PROFONDEUR and not nom.startswith((".", "_")) and nom not in EXCLUS:
                    visiter(enfant, niveau + 1, dedans or nom in DOSSIERS_MUSIQUE)
            elif dedans and enfant.suffix.lower() in EXTENSIONS:
                trouves.append(enfant)

    visiter(Path(dossier), 0, False)
    return trouves


class Radio:
    def __init__(self, donnees: Path, projets: dict, generer=generer_portail, horloge=time.time):
        self.donnees, self.projets, self.generer, self.horloge = Path(donnees), projets, generer, horloge
        self.pistes_dossier = self.donnees / "radio" / "pistes"
        self.corbeille = self.donnees / "radio" / "corbeille"
        self.fichier = self.donnees / "radio.json"
        self.verrou = threading.RLock()
        self.file: list[str] = []
        self.ouvrier: threading.Thread | None = None
        self._scan: tuple[float, dict] = (0.0, {})
        try:
            lu = json.loads(self.fichier.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            lu = {}
        self.etat = {"pistes": lu.get("pistes", {}) if isinstance(lu.get("pistes"), dict) else {},
                     "jeux": lu.get("jeux", {}) if isinstance(lu.get("jeux"), dict) else {}}
        for piste in self.etat["pistes"].values():
            if piste.get("etat") in ("en_attente", "en_generation"):
                piste.update(etat="echec", message="Génération interrompue par un arrêt du studio.")

    def _enregistrer(self) -> None:
        ecrire_json(self.fichier, self.etat)

    def _fichiers_jeux(self) -> dict:
        instant = self.horloge()
        if instant - self._scan[0] < FRAICHEUR and self._scan[1]:
            return self._scan[1]
        trouves = {}
        for identifiant, projet in self.projets.items():
            for chemin in musiques_du_jeu(Path(projet.get("dossier", ""))):
                cle = "j" + hashlib.sha1(str(chemin).encode("utf-8")).hexdigest()[:12]
                trouves[cle] = (identifiant, chemin)
        self._scan = (instant, trouves)
        return trouves

    def chemin(self, identifiant: str) -> Path | None:
        with self.verrou:
            piste = self.etat["pistes"].get(identifiant)
            if piste and piste.get("fichier"):
                chemin = self.pistes_dossier / piste["fichier"]
                return chemin if chemin.is_file() else None
            jeu = self._fichiers_jeux().get(identifiant)
            return jeu[1] if jeu and jeu[1].is_file() else None

    def lister(self) -> dict:
        with self.verrou:
            pistes = []
            for cle, (jeu, chemin) in self._fichiers_jeux().items():
                note = self.etat["jeux"].get(cle, {})
                if note.get("etat") == "ecartee":
                    continue
                try:
                    date = chemin.stat().st_mtime
                except OSError:
                    continue
                pistes.append({"id": cle, "jeu": jeu, "titre": chemin.stem, "origine": "jeu", "prompt": "",
                               "etat": note.get("etat", "a_ecouter"), "message": "", "lisible": True,
                               "date": datetime.fromtimestamp(date).isoformat(timespec="minutes")})
            for cle, piste in self.etat["pistes"].items():
                pistes.append({"id": cle, "origine": "studio", "lisible": bool(piste.get("fichier")),
                               **{c: piste.get(c, "") for c in ("jeu", "titre", "prompt", "etat", "message", "date")}})
            pistes.sort(key=lambda p: (p["jeu"], p["date"]), reverse=True)
            attente = sum(1 for p in self.etat["pistes"].values() if p.get("etat") in ("en_attente", "en_generation"))
        return {"pistes": pistes, "en_attente": attente,
                "jeux": [{"id": i, "nom": p.get("nom", i)} for i, p in self.projets.items()]}

    def valider(self, identifiant: str) -> bool:
        with self.verrou:
            piste = self.etat["pistes"].get(identifiant)
            if piste is not None:
                if not piste.get("fichier"):
                    return False
                piste["etat"] = "validee"
            elif identifiant in self._fichiers_jeux():
                self.etat["jeux"][identifiant] = {"etat": "validee"}
            else:
                return False
            self._enregistrer()
            return True

    def supprimer(self, identifiant: str, prompt: str | None, duree: int = DUREE_DEFAUT) -> dict | None:
        """Retire la piste de la radio ; avec un prompt, met une nouvelle generation en file."""
        with self.verrou:
            piste = self.etat["pistes"].get(identifiant)
            if piste is not None:
                if piste.get("etat") == "en_generation":
                    return None
                jeu, titre = piste.get("jeu", ""), piste.get("titre", "")
                if piste.get("fichier"):
                    source = self.pistes_dossier / piste["fichier"]
                    if source.is_file():
                        self.corbeille.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(source), str(self.corbeille / piste["fichier"]))
                del self.etat["pistes"][identifiant]
                if identifiant in self.file:
                    self.file.remove(identifiant)
            elif identifiant in self._fichiers_jeux():
                jeu, chemin = self._fichiers_jeux()[identifiant]
                titre = chemin.stem
                self.etat["jeux"][identifiant] = {"etat": "ecartee"}
            else:
                return None
            self._enregistrer()
        nouvelle = self.demander(jeu, prompt, duree, titre) if prompt else None
        return {"nouvelle": nouvelle}

    def demander(self, jeu: str, prompt: str, duree: int = DUREE_DEFAUT, titre: str = "") -> str:
        prompt = " ".join(str(prompt).split())[:PROMPT_MAX]
        if not prompt:
            raise ValueError("Description vide.")
        if jeu not in self.projets:
            raise ValueError("Jeu inconnu.")
        duree = max(10, min(600, int(duree)))
        identifiant = "s" + uuid.uuid4().hex[:12]
        with self.verrou:
            self.etat["pistes"][identifiant] = {
                "jeu": jeu, "titre": titre or prompt[:40], "prompt": prompt, "duree": duree, "etat": "en_attente",
                "message": "", "fichier": "", "date": datetime.fromtimestamp(self.horloge()).isoformat(timespec="minutes")}
            self.file.append(identifiant)
            self._enregistrer()
            if self.ouvrier is None or not self.ouvrier.is_alive():
                self.ouvrier = threading.Thread(target=self._travailler, daemon=True)
                self.ouvrier.start()
        return identifiant

    def _travailler(self) -> None:
        while True:
            with self.verrou:
                if not self.file:
                    self.ouvrier = None
                    return
                identifiant = self.file.pop(0)
                piste = self.etat["pistes"].get(identifiant)
                if piste is None:
                    continue
                piste["etat"] = "en_generation"
                self._enregistrer()
                prompt, duree = piste["prompt"], piste["duree"]
            try:
                produit = Path(self.generer(prompt, duree, int(uuid.uuid4().int % 2**32)))
                self.pistes_dossier.mkdir(parents=True, exist_ok=True)
                nom = identifiant + produit.suffix.lower()
                shutil.copyfile(produit, self.pistes_dossier / nom)
                resultat = {"etat": "a_ecouter", "fichier": nom, "message": ""}
            except Exception as erreur:  # une generation ratee ne doit pas arreter la file
                resultat = {"etat": "echec", "message": f"Génération impossible : {erreur}"[:300]}
            with self.verrou:
                if identifiant in self.etat["pistes"]:
                    self.etat["pistes"][identifiant].update(resultat)
                    self._enregistrer()


def brancher_radio(app: Flask, donnees: Path, projets: dict, radio: Radio | None = None) -> Radio:
    radio = radio or Radio(donnees, projets)
    routes = Blueprint("radio", __name__, url_prefix="/api/radio")

    def corps() -> dict:
        valeur = request.get_json(silent=True)
        return valeur if isinstance(valeur, dict) else {}

    def duree_demandee(valeur) -> int:
        return valeur if isinstance(valeur, int) and not isinstance(valeur, bool) else DUREE_DEFAUT

    @routes.get("")
    def liste():
        return jsonify(radio.lister())

    @routes.get("/piste/<identifiant>")
    def piste(identifiant):
        chemin = radio.chemin(identifiant)
        if chemin is None:
            abort(404)
        return send_file(chemin, mimetype=EXTENSIONS.get(chemin.suffix.lower()), conditional=True, max_age=0)

    @routes.post("/<identifiant>/valider")
    def valider(identifiant):
        if not radio.valider(identifiant):
            abort(404)
        return jsonify(ok=True)

    @routes.post("/<identifiant>/supprimer")
    def supprimer(identifiant):
        demande = corps()
        prompt = demande.get("prompt") if isinstance(demande.get("prompt"), str) and demande["prompt"].strip() else None
        try:
            resultat = radio.supprimer(identifiant, prompt, duree_demandee(demande.get("duree")))
        except OSError as erreur:
            return jsonify(erreur=f"Suppression impossible : {erreur}"), 500
        if resultat is None:
            return jsonify(erreur="Piste introuvable ou en cours de génération."), 409
        return jsonify(ok=True, **resultat)

    @routes.post("/generer")
    def generer():
        demande = corps()
        try:
            identifiant = radio.demander(str(demande.get("jeu", "")), str(demande.get("prompt", "")),
                                         duree_demandee(demande.get("duree")))
        except ValueError as erreur:
            return jsonify(erreur=str(erreur)), 400
        return jsonify(ok=True, piste=identifiant), 202

    app.register_blueprint(routes)
    return radio
