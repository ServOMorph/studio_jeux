"""Reservation de la carte graphique avant le lancement d'un jeu, par le verrou VRAM de VertIA."""
import json
import re
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify

VERROU = Path(r"D:\ServOMorph\VertIA_v3\_orchestration\vram_lock.py")
SESSION = "studio_jeux"
INTERVALLE = 20
PROLONGER_AVANT = 300
DELAI_APPEL = 60
MINUTES_DEFAUT = 30
JETON = re.compile(r"jeton=([0-9a-f]+)")
REFUS = {
    7: "La carte graphique est mise en pause par l'utilisateur chez VertIA.",
    3: "La mémoire de la carte graphique n'a pas pu être mesurée.",
    4: "La carte graphique est encore occupée par un autre programme.",
}


def appeler(arguments: list[str]) -> tuple[int, str, str]:
    try:
        fait = subprocess.run([sys.executable, "-X", "utf8", str(VERROU), *arguments], capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=DELAI_APPEL,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as erreur:
        return -1, "", str(erreur)
    return fait.returncode, fait.stdout, fait.stderr


def secondes_jusqua(texte: str, maintenant: float) -> int | None:
    try:
        fin = datetime.fromisoformat(texte).timestamp()
    except (TypeError, ValueError):
        return None
    return max(0, int(fin - maintenant))


class Reservations:
    """Une reservation par projet : attente du jeton, lancement, prolongation, liberation."""

    def __init__(self, lancer, actif, appel=appeler, session: str = SESSION,
                 intervalle: float = INTERVALLE, horloge=time.time, attendre=None):
        self.lancer, self.actif, self.appel, self.session = lancer, actif, appel, session
        self.intervalle, self.horloge = intervalle, horloge
        self.attendre = attendre
        self.etats: dict[str, dict] = {}
        self.verrou = threading.Lock()

    def lire(self, projet: str) -> dict | None:
        with self.verrou:
            etat = self.etats.get(projet)
            if etat is None:
                return None
            vue = {c: v for c, v in etat.items() if c not in ("jeton", "arret")}
        if vue["etat"] == "attente":
            vue["attendu_s"] = int(self.horloge() - vue["debut"])
            if vue.get("fin_estimee"):
                vue["reste_s"] = max(0, int(vue["fin_estimee"] - self.horloge()))
        return vue

    def occupee(self) -> str | None:
        with self.verrou:
            return next((p for p, e in self.etats.items() if e["etat"] in ("attente", "lance")), None)

    def reserver(self, projet: str, reglage: dict) -> dict:
        autre = self.occupee()
        if autre is not None:
            if autre != projet:
                raise ReservationEnCours(autre)
            return self.lire(projet)
        etat = {"projet": projet, "etat": "attente", "debut": self.horloge(), "message": "Demande envoyée.",
                "rang": None, "detenteur": "", "detenteur_long": False, "fin_estimee": None, "tache": None,
                "jeton": None, "arret": threading.Event(),
                "gb": float(reglage.get("gb", 0)), "minutes": int(reglage.get("minutes", MINUTES_DEFAUT))}
        with self.verrou:
            self.etats[projet] = etat
        threading.Thread(target=self._suivre, args=(etat,), daemon=True).start()
        return self.lire(projet)

    def annuler(self, projet: str) -> bool:
        with self.verrou:
            etat = self.etats.get(projet)
            if etat is None or etat["etat"] != "attente":
                return False
            etat["etat"], etat["message"] = "annulee", "Réservation annulée."
            etat["arret"].set()
        self.appel(["cancel", self.session])
        return True

    def _pause(self, etat: dict, secondes: float) -> bool:
        if self.attendre:
            self.attendre(secondes)
            return etat["arret"].is_set()
        return etat["arret"].wait(secondes)

    def _decrire(self, etat: dict, code: int, sortie: str) -> None:
        code_etat, texte, _ = self.appel(["status", "--json"])
        try:
            lu = json.loads(texte) if code_etat == 0 else {}
        except ValueError:
            lu = {}
        detenteur = lu.get("detenteur") or {}
        rang = next((q["rang"] for q in lu.get("attente", []) if q.get("session") == self.session), None)
        reste = secondes_jusqua(detenteur.get("jusqua"), self.horloge()) if detenteur else None
        if detenteur:
            message = f"La carte graphique est utilisée par « {detenteur.get('session', '?')} »."
        else:
            message = REFUS.get(code, sortie.strip() or "En attente de la carte graphique.")
        with self.verrou:
            if etat["etat"] != "attente":
                return
            etat.update(message=message, rang=rang, detenteur=detenteur.get("session", ""),
                        detenteur_long=bool(detenteur.get("long")),
                        fin_estimee=self.horloge() + reste if reste is not None else None)

    def _suivre(self, etat: dict) -> None:
        demande = ["acquire", self.session, "--gb", str(etat["gb"]), "--minutes", str(etat["minutes"]),
                   "--note", f"jeu {etat['projet']} lance depuis C-Studio"]
        while not etat["arret"].is_set():
            code, sortie, erreurs = self.appel(demande)
            if code == 0:
                break
            if code not in (2, 3, 4, 7):
                with self.verrou:
                    etat["etat"] = "refusee"
                    etat["message"] = ("Le studio n'est pas encore déclaré dans le verrou de VertIA : réservation impossible."
                                       if code == 8 else f"Réservation impossible : {(sortie or erreurs).strip()[:200]}")
                return
            self._decrire(etat, code, sortie)
            if self._pause(etat, self.intervalle):
                return
        else:
            return
        jeton = JETON.search(erreurs or "")
        with self.verrou:
            if etat["etat"] != "attente":
                annulee = True
            else:
                annulee = False
                etat["jeton"] = jeton[1] if jeton else None
        if annulee:
            self._liberer(etat)
            return
        try:
            tache = self.lancer(etat["projet"])
        except Exception as erreur:  # le jeton ne doit jamais rester pris apres un echec de lancement
            self._liberer(etat)
            with self.verrou:
                etat["etat"], etat["message"] = "refusee", f"Carte graphique obtenue, mais lancement impossible : {erreur}"
            return
        fin = self.horloge() + etat["minutes"] * 60
        with self.verrou:
            etat.update(etat="lance", tache=tache, message="Carte graphique réservée, jeu lancé.")
        while self.actif(tache):
            if fin - self.horloge() < PROLONGER_AVANT:
                if self.appel(["extend", self.session, "--minutes", str(etat["minutes"])])[0] == 0:
                    fin = self.horloge() + etat["minutes"] * 60
            if self._pause(etat, min(self.intervalle, 10)):
                break
        self._liberer(etat)
        with self.verrou:
            etat["etat"], etat["message"] = "terminee", "Jeu fermé, carte graphique libérée."

    def _liberer(self, etat: dict) -> None:
        arguments = ["release", self.session]
        if etat.get("jeton"):
            arguments += ["--jeton", etat["jeton"]]
        self.appel(arguments)


class ReservationEnCours(Exception):
    pass


def brancher_vram(app: Flask, projets: dict, taches, reservations: Reservations | None = None) -> Reservations:
    def lancer(projet_id: str) -> str:
        projet = projets[projet_id]
        return taches.demarrer(projet_id, "lancer", projet["lancer"], projet["dossier"])

    def actif(tache: str) -> bool:
        etat = taches.etat(tache)
        return bool(etat) and etat["etat"] == "en_cours"

    reservations = reservations or Reservations(lancer, actif)
    routes = Blueprint("vram", __name__, url_prefix="/api/vram")

    def projet_reserve(identifiant: str) -> dict:
        projet = projets.get(identifiant)
        if projet is None or not projet.get("vram") or not projet.get("lancer"):
            abort(404)
        return projet

    @routes.post("/<identifiant>/reserver")
    def reserver(identifiant):
        projet = projet_reserve(identifiant)
        reglage = projet["vram"] if isinstance(projet["vram"], dict) else {}
        try:
            return jsonify(reservations.reserver(identifiant, reglage)), 202
        except ReservationEnCours as erreur:
            nom = projets.get(str(erreur), {}).get("nom", str(erreur))
            return jsonify(erreur=f"La carte graphique est déjà réservée pour « {nom} »."), 409

    @routes.get("/<identifiant>")
    def lire(identifiant):
        projet_reserve(identifiant)
        return jsonify(reservations.lire(identifiant) or {"projet": identifiant, "etat": "aucune"})

    @routes.post("/<identifiant>/annuler")
    def annuler(identifiant):
        projet_reserve(identifiant)
        if not reservations.annuler(identifiant):
            return jsonify(erreur="Aucune réservation en attente pour ce jeu."), 409
        return jsonify(reservations.lire(identifiant))

    app.register_blueprint(routes)
    return reservations
