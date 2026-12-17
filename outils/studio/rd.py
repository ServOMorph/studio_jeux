"""Agent R&D : file persistante ordonnee et chat direct avec la zone RECHERCHE."""
import json
import re
import threading
import time
import unicodedata
import uuid
from datetime import datetime
from pathlib import Path

from flask import abort, jsonify, request

from captures import dossier_captures
from stockage import ecrire_json

PRESENCE = 60
ABANDON = 900
TERMINES = {"termine", "terminee", "fait", "faite", "fini", "finie", "livre", "livree",
            "resolu", "resolue", "ok", "done"}
ETAT_VALIDE = re.compile(r"[a-z0-9_-]{1,32}")
AGENT = "recherche"
ECRAN = {"id": "recherche", "titre": "Agent R&D"}
ABSENT = "L'agent R&D n'écoute pas : message gardé, il lui sera remis à son retour"
NOM = "recherche"


def normaliser_etat(valeur) -> str | None:
    if not isinstance(valeur, str):
        return None
    propre = unicodedata.normalize("NFD", valeur.strip().lower()).encode("ascii", "ignore").decode()
    propre = re.sub(r"[\s-]+", "_", propre)
    return propre if ETAT_VALIDE.fullmatch(propre) else None


def _dependances(entree: dict) -> list[str]:
    valeur = entree.get("dependances") or []
    if isinstance(valeur, str):
        valeur = [x.strip() for x in valeur.split(",") if x.strip()]
    if not isinstance(valeur, list):
        return []
    return [x for x in valeur if isinstance(x, str) and x]


def _echeance(valeur) -> tuple[int, str]:
    texte = str(valeur or "").strip()
    if not texte:
        return (1, "")
    try:
        datetime.fromisoformat(texte.replace("Z", "+00:00"))
    except ValueError:
        return (1, "")
    return (0, texte)


def _terminee(entree: dict | None) -> bool:
    if not entree:
        return False
    return normaliser_etat(entree.get("etat", "")) in TERMINES


def _dependances_satisfaites(entree: dict, par_id: dict[str, dict]) -> bool:
    return all(dep in par_id and _terminee(par_id[dep]) for dep in _dependances(entree))


def ordonner(entrees: list[dict]) -> list[dict]:
    """Urgentes, echeance, dependances satisfaites, puis anciennete."""
    valides = [e for e in entrees if isinstance(e, dict) and e.get("id")]
    par_id = {e["id"]: e for e in valides}

    def cle(entree: dict):
        urgence = 0 if str(entree.get("priorite", "")).lower() == "urgent" or entree.get("urgent") is True else 1
        dependances = 0 if _dependances_satisfaites(entree, par_id) else 1
        return (urgence, _echeance(entree.get("echeance")), dependances, str(entree.get("date") or ""))

    return [dict(e) for e in sorted(valides, key=cle)]


class FileRD:
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "rd.json"
        self.verrou = threading.Lock()

    def _lire(self) -> list[dict]:
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        return [dict(e) for e in valeur if isinstance(e, dict) and e.get("id")] if isinstance(valeur, list) else []

    def liste(self) -> list[dict]:
        with self.verrou:
            return ordonner(self._lire())

    def ajouter(self, entree: dict) -> dict:
        propre = {**entree}
        propre.setdefault("date", datetime.now().isoformat(timespec="seconds"))
        propre.setdefault("etat", "a_faire")
        propre.setdefault("priorite", "normale")
        propre.setdefault("echeance", "")
        propre.setdefault("dependances", [])
        with self.verrou:
            entrees = [e for e in self._lire() if e.get("id") != propre["id"]]
            entrees.append(propre)
            ordonnees = ordonner(entrees)
            ecrire_json(self.fichier, ordonnees)
        return propre

    def changer_etat(self, identifiant: str, etat: str) -> dict | None:
        propre = normaliser_etat(etat)
        if propre is None:
            return None
        with self.verrou:
            entrees = self._lire()
            cible = next((e for e in entrees if e.get("id") == identifiant), None)
            if cible is None:
                return None
            cible["etat"] = propre
            ecrire_json(self.fichier, ordonner(entrees))
        return dict(cible)


class ChatRecherche:
    """Meme mecanique que la session Claude Code, avec son ecoute et son historique propres."""
    def __init__(self, donnees: Path):
        self.fichier = Path(donnees) / "chat_recherche.json"
        self.captures = dossier_captures(donnees)
        self.verrou = threading.Lock()
        self.vu = None
        try:
            valeur = json.loads(self.fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            valeur = {"messages": []}
        self.historique = valeur if isinstance(valeur, dict) and isinstance(valeur.get("messages"), list) else {"messages": []}

    def lire(self) -> list[dict]:
        with self.verrou:
            return [dict(m) for m in self.historique["messages"]]

    def reponse(self, identifiant: str) -> dict | None:
        return next((m for m in self.lire() if m.get("id") == identifiant), None)

    def _ecoute(self) -> bool:
        occupee = any(m.get("etat") == "en_cours" and m.get("via") == "session" for m in self.historique["messages"])
        absence = float("inf") if self.vu is None else time.monotonic() - self.vu
        return absence < (ABANDON if occupee else PRESENCE)

    def a_l_ecoute(self) -> bool:
        with self.verrou:
            return self._ecoute()

    def attente(self) -> list[dict]:
        with self.verrou:
            self.vu = time.monotonic()
            messages = self.historique["messages"]
            return [{"id": m["id"], "date": m["date"], "texte": messages[i - 1]["texte"],
                     "ecran": ECRAN, "captures": [str(self.captures / str(x)) for x in messages[i - 1].get("captures", [])],
                     "resume": "", "origine": "direct"}
                    for i, m in enumerate(messages)
                    if i > 0 and m.get("etat") == "en_cours" and m.get("via") == "session"
                    and messages[i - 1].get("role") == "user"]

    def envoyer(self, message: str, captures: list[str] = ()) -> tuple[str, str]:
        with self.verrou:
            identifiant = uuid.uuid4().hex
            maintenant = datetime.now().isoformat(timespec="seconds")
            present = self._ecoute()
            demande = {"role": "user", "date": maintenant, "texte": message, "agent": AGENT}
            reponse = {"role": "assistant", "id": identifiant, "date": maintenant, "texte": "",
                       "etat": "en_cours", "via": "session", "agent": AGENT, "ecran": ECRAN, "lu": False}
            if captures:
                demande["captures"] = list(captures)
            if not present:
                reponse["relais"] = ABSENT
            self.historique["messages"] += [demande, reponse]
            ecrire_json(self.fichier, self.historique)
        return identifiant, "Transmis à l'agent R&D" if present else ABSENT

    def repondre(self, identifiant: str, texte: str) -> bool:
        with self.verrou:
            for m in self.historique["messages"]:
                if m.get("id") == identifiant and m.get("etat") == "en_cours" and m.get("via") == "session":
                    self.vu = time.monotonic()
                    m.update(texte=texte, etat="terminee", lu=False)
                    m.pop("relais", None)
                    ecrire_json(self.fichier, self.historique)
                    return True
        return False


def brancher_rd(app, file: FileRD) -> None:
    @app.get("/api/rd")
    def liste_rd():
        return jsonify(file.liste())

    @app.post("/api/rd/<identifiant>/etat")
    def etat_rd(identifiant):
        corps = request.get_json(silent=True)
        etat = corps.get("etat") if isinstance(corps, dict) else None
        if not isinstance(etat, str) or normaliser_etat(etat) is None:
            abort(400)
        entree = file.changer_etat(identifiant, etat)
        if entree is None:
            abort(404)
        return jsonify(entree)
