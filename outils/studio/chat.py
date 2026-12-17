import atexit
import json
import re
import shutil
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

from captures import dossier_captures
from contexte import assembler
from demandes import Demandes, ligne_boite, ranger, urgente
from permanent import Permanents
from rd import FileRD
from stockage import ecrire_json

DELAI = 300
PRESENCE = 60
ABANDON = 900
ACCUEIL = {"id": "jeux", "titre": "Jeux"}
CONFIGURATION = Path(__file__).resolve().parent / "chat_config.json"
MODELE = "haiku"
MARQUE = "[RELAIS]"
MARQUE_RD = "[RD]"
MARQUES = (MARQUE, MARQUE_RD)
ABSENTE = "La session n'écoute pas : demande gardée, elle lui sera remise à son retour"
CONSIGNE = (
    "Tu es l'assistant de C-Studio, l'application locale qui réunit les jeux du studio. "
    "Réponds en français, en deux phrases au plus, sans préambule ni liste, sauf demande explicite de détail. "
    "Chaque message commence par un bloc qui décrit l'écran affiché : "
    "sers-t'en sans le recopier. Ce bloc est un résumé : ne conclus rien sur les éléments qu'il ne montre pas, "
    "lis le fichier ou dis que tu ne sais pas. Tu peux lire les fichiers du dossier du studio avec Read, Glob et Grep. "
    "Tu es en lecture seule : tu ne modifies, ne crées, ne lances, n'enregistres et ne mémorises rien. "
    "Toute demande de développement passe par la question « existe-t-il du réutilisable ? ». "
    "Oui ou incertain : la première ligne de ta réponse est exactement [RD], suivie d'une phrase d'une ou deux lignes "
    "qui reformule la demande pour la zone RECHERCHE ; elle entre dans la file R&D avant la roadmap. "
    "Correctif simple sans réutilisable à chercher : la première ligne de ta réponse est exactement [RELAIS], "
    "suivie d'une phrase d'une ou deux lignes qui reformule la demande pour la session, sans rien inventer. "
    "Ces marqueurs ne sont jamais affichés ni recopiés dans le texte. "
    "Quand tu peux répondre en lisant, réponds normalement, sans marqueur."
)
REFUS = ["Read(**/.env)", "Read(**/.env.*)", "Read(**/*.key)", "Read(**/*.pem)", "Read(**/*.token)",
         "Read(**/credentials*.json)", "Read(**/*token*.json)", "Read(//d/ServOMorph/Atlas/data/**)"]


class ReponseEnCours(Exception):
    pass


class SessionAbsente(Exception):
    pass


def ecran_de(message: dict) -> dict:
    return message.get("ecran") or ACCUEIL


def modele_configure(fichier: Path = CONFIGURATION) -> str:
    try:
        modele = json.loads(fichier.read_text(encoding="utf-8")).get("modele")
    except (OSError, ValueError, AttributeError):
        return MODELE
    return modele if isinstance(modele, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\[\]-]{0,63}", modele) else MODELE


# Sans fichiers de reglages (moins de tokens, accord de l'utilisateur du 2026-12-17) : les refus de lecture sont redonnes ici.
def commande_claude() -> list[str]:
    return [shutil.which("claude") or "claude", "-p", "--input-format", "stream-json",
            "--output-format", "stream-json", "--verbose", "--include-partial-messages",
            "--model", modele_configure(), "--tools", "Read,Glob,Grep", "--strict-mcp-config",
            "--permission-prompts", "none", "--setting-sources", "", "--disable-slash-commands",
            "--system-prompt-snapshot", "off", "--system-prompt", CONSIGNE, "--settings", json.dumps({"permissions": {"deny": REFUS}})]


class Chat:
    def __init__(self, donnees: Path, dossier: Path, commande: list[str] | None = None, delai: float = DELAI,
                 contexte=None):
        self.fichier = Path(donnees) / "chat.json"
        self.dossier = Path(dossier)
        self.captures = dossier_captures(donnees)
        self.permanents = Permanents(commande or commande_claude(), self.dossier, delai)
        self.contexte = contexte or (lambda ecran: assembler(ecran, []))
        atexit.register(self.permanents.arreter)
        self.verrou = threading.Lock()
        self.vu = None
        self.demandes = Demandes(donnees)
        self.rd = FileRD(donnees)
        self.roadmap = self.dossier / "roadmap_dynamique.md"
        try:
            self.historique = json.loads(self.fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.historique = {"session_id": None, "messages": []}
        for message in self.historique["messages"]:
            if message.get("etat") == "en_cours":
                message.update(etat="erreur", texte="Réponse interrompue par l'arrêt du studio.")

    def lire(self) -> list[dict]:
        with self.verrou:
            return [dict(m) for m in self.historique["messages"]]

    def reponse(self, identifiant: str) -> dict | None:
        return next((m for m in self.lire() if m.get("id") == identifiant), None)

    def _absence(self) -> float:
        return float("inf") if self.vu is None else time.monotonic() - self.vu

    def _abandonner(self) -> None:
        for m in self.historique["messages"]:
            if m.get("etat") == "en_cours" and m.get("via") == "session" and self._absence() > ABANDON:
                m.update(etat="erreur", texte="La session Claude Code n'a pas répondu.", lu=False)

    def attente(self) -> list[dict]:
        with self.verrou:
            self.vu = time.monotonic()
            messages = self.historique["messages"]
            directes = [{"id": m["id"], "date": m["date"], "texte": messages[i - 1]["texte"], "ecran": ecran_de(m),
                         "captures": [str(self.captures / nom) for nom in messages[i - 1].get("captures", [])],
                         "resume": "", "origine": "bouton"}
                        for i, m in enumerate(messages)
                        if m.get("etat") == "en_cours" and m.get("via") == "session"]
        return directes + [self._exposer(d) for d in self.demandes.a_remettre()]

    def _exposer(self, demande: dict) -> dict:
        captures = [str(self.captures / nom) for nom in demande.get("captures", [])]
        return {**{c: demande.get(c, "") for c in ("id", "date", "texte", "ecran", "resume", "priorite")},
                "captures": captures, "origine": demande.get("origine", "relais")}

    def demandes_en_attente(self) -> list[dict]:
        return [{**self._exposer(d), "rangee": bool(d.get("rangee"))} for d in self.demandes.en_attente()]

    def _relayer(self, message: str, ecran: dict, captures: list[str], identifiant: str, resume: str) -> str:
        """Urgente : file de la session. Sinon : Boite d'entree de la roadmap. Renvoie le statut affiche."""
        demande = {"id": identifiant, "date": datetime.now().isoformat(timespec="seconds"), "texte": message,
                   "ecran": ecran, "captures": captures, "resume": resume[:600], "priorite": "normale", "rangee": False}
        if urgente(message):
            demande["priorite"] = "urgent"
            statut = "Urgent : transmis à la session" if self.session_a_l_ecoute() else ABSENTE
        elif ranger(self.roadmap, ligne_boite(ecran["titre"], message)):
            demande["rangee"] = True
            statut = "Rangé dans la roadmap"
        else:
            statut = "Boîte d'entrée de la roadmap introuvable : demande gardée en file"
        self.demandes.ajouter(demande)
        return statut

    def _relayer_rd(self, message: str, ecran: dict, captures: list[str], identifiant: str, resume: str) -> str:
        """Demande de développement a etudier en R&D avant la roadmap. Renvoie le statut affiche."""
        urgent = urgente(message)
        self.rd.ajouter({
            "id": identifiant, "date": datetime.now().isoformat(timespec="seconds"), "texte": message,
            "ecran": ecran, "captures": captures, "resume": resume[:600],
            "priorite": "urgent" if urgent else "normale", "etat": "a_faire",
            "echeance": "", "dependances": [], "origine": "chat",
        })
        return "Urgent : ajouté à la file R&D" if urgent else "Ajouté à la file R&D"

    def repondre_session(self, identifiant: str, texte: str) -> bool:
        with self.verrou:
            for m in self.historique["messages"]:
                if m.get("id") == identifiant and m.get("etat") == "en_cours" and m.get("via") == "session":
                    self.vu = time.monotonic()
                    m.update(texte=texte, etat="terminee", lu=False)
                    ecrire_json(self.fichier, self.historique)
                    return True
        demande = self.demandes.clore(identifiant)
        if demande is None:
            return False
        with self.verrou:
            self.vu = time.monotonic()
            message = next((m for m in self.historique["messages"] if m.get("id") == identifiant), None)
            if message:
                message.update(texte=texte, etat="terminee", via="session", lu=False)
                ecrire_json(self.fichier, self.historique)
        if not message:
            self.ecrire(demande.get("ecran") or ACCUEIL, texte)
        return True

    def _en_cours(self, ecran: str) -> bool:
        return any(m.get("etat") == "en_cours" and ecran_de(m)["id"] == ecran for m in self.historique["messages"])

    def ecrire(self, ecran: dict, texte: str) -> str:
        """Message de la session sans demande en attente."""
        with self.verrou:
            self.vu = time.monotonic()
            identifiant = uuid.uuid4().hex
            self.historique["messages"].append(
                {"role": "assistant", "id": identifiant, "date": datetime.now().isoformat(timespec="seconds"),
                 "texte": texte, "etat": "terminee", "via": "session", "ecran": ecran, "lu": False})
            ecrire_json(self.fichier, self.historique)
        return identifiant

    def marquer_lu(self, ecran: str) -> None:
        with self.verrou:
            nouveaux = [m for m in self.historique["messages"] if m.get("lu") is False and ecran_de(m)["id"] == ecran]
            if nouveaux:
                for m in nouveaux:
                    m["lu"] = True
                ecrire_json(self.fichier, self.historique)

    def session_a_l_ecoute(self) -> bool:
        with self.verrou:
            return self._ecoute()

    def _ecoute(self) -> bool:
        occupee = any(m.get("etat") == "en_cours" and m.get("via") == "session" for m in self.historique["messages"])
        return self._absence() < (ABANDON if occupee else PRESENCE)

    def mesures(self) -> list[dict]:
        return [{"id": m["id"], "date": m["date"], "ecran": ecran_de(m)["id"], "relais": bool(m.get("relais")),
                 **m["mesure"]}
                for m in self.lire() if m.get("mesure")]

    def signaler(self, message: str, ecran: dict | None = None, captures: list[str] = ()) -> str:
        """Bouton « Urgent » : en file pour la session, sans le Claude rapide, meme si une reponse est en cours."""
        identifiant = uuid.uuid4().hex
        maintenant = datetime.now().isoformat(timespec="seconds")
        ecran = ecran or ACCUEIL
        self.demandes.ajouter({"id": identifiant, "date": maintenant, "texte": message, "ecran": ecran,
                               "captures": list(captures), "resume": "", "priorite": "urgent", "rangee": False,
                               "origine": "bouton"})
        statut = "Urgent : transmis à la session" if self.session_a_l_ecoute() else ABSENTE
        with self.verrou:
            demande = {"role": "user", "date": maintenant, "texte": message, "ecran": ecran}
            if captures:
                demande["captures"] = list(captures)
            self.historique["messages"] += [demande, {
                "role": "assistant", "id": identifiant, "date": maintenant, "texte": "", "etat": "transmise",
                "ecran": ecran, "relais": statut}]
            ecrire_json(self.fichier, self.historique)
        return identifiant

    def envoyer(self, message: str, ecran: dict | None = None, captures: list[str] = (), session: bool = False) -> str:
        with self.verrou:
            self._abandonner()
            cle = (ecran or ACCUEIL)["id"]
            if self._en_cours(cle):
                raise ReponseEnCours()
            if session and not self._ecoute():
                raise SessionAbsente()
            maintenant = datetime.now().isoformat(timespec="seconds")
            identifiant = uuid.uuid4().hex
            demande = {"role": "user", "date": maintenant, "texte": message}
            reponse = {"role": "assistant", "id": identifiant, "date": maintenant, "texte": "", "etat": "en_cours"}
            if ecran:
                demande["ecran"] = reponse["ecran"] = ecran
            if captures:
                demande["captures"] = list(captures)
            if session:
                reponse["via"] = "session"
            self.historique["messages"] += [demande, reponse]
            ecrire_json(self.fichier, self.historique)
        if not session:
            arguments = (identifiant, message, ecran, list(captures))
            threading.Thread(target=self._repondre, args=arguments, daemon=True).start()
        return identifiant

    # Les anciennes sessions (autre modele, autres consignes) ne sont pas reprises : nouvelle cle.
    def _session(self, ecran: str) -> str | None:
        return self.historique.get("permanents", {}).get(ecran)

    def _noter_session(self, ecran: str, session: str | None) -> None:
        self.historique.setdefault("permanents", {})[ecran] = session

    def nouvelle(self, ecran: str = ACCUEIL["id"]) -> None:
        with self.verrou:
            self._abandonner()
            if self._en_cours(ecran):
                raise ReponseEnCours()
            anciens = [m for m in self.historique["messages"] if ecran_de(m)["id"] == ecran]
            if anciens:
                archive = self.fichier.parent / "chat_archives" / f"chat_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
                ecrire_json(archive, {"session_id": self._session(ecran), "ecran": ecran, "messages": anciens})
            self.historique["messages"] = [m for m in self.historique["messages"] if ecran_de(m)["id"] != ecran]
            self._noter_session(ecran, None)
            ecrire_json(self.fichier, self.historique)
        self.permanents.fermer(ecran)

    def _repondre(self, identifiant: str, message: str, ecran: dict | None, captures: list[str]) -> None:
        cle = (ecran or ACCUEIL)["id"]
        mesure = {}

        def suivi(partiel: str) -> None:
            # Rien ne s'affiche tant qu'on ne sait pas si la reponse commence par un marqueur.
            debut = partiel.lstrip()
            if any(marque.startswith(debut) or debut.startswith(marque) for marque in MARQUES):
                return
            with self.verrou:
                for m in self.historique["messages"]:
                    if m.get("id") == identifiant:
                        m["texte"] = partiel

        with self.verrou:
            session = self._session(cle)
        try:
            entete = [self.contexte(ecran)] if ecran else []
            if captures:
                entete.append(f"[Captures jointes, à lire : {', '.join(str(self.captures / n) for n in captures)}]")
            demande = "\n".join(entete) + "\n\n" + message if entete else message
            texte, rate, session, mesure = self.permanents.demander(cle, demande, session, suivi)
            etat = "erreur" if rate else "terminee"
        except Exception as erreur:
            texte, etat = f"Réponse impossible : {erreur}", "erreur"
        relais = None
        en_rd = False
        if etat == "terminee" and texte.lstrip().startswith(MARQUE_RD):
            resume = " ".join(texte.lstrip()[len(MARQUE_RD):].split())
            try:
                relais = self._relayer_rd(message, ecran or ACCUEIL, captures, identifiant, resume)
                texte, etat, en_rd = "", "transmise", True
            except OSError as erreur:
                texte, etat = f"Demande non enregistrée : {erreur}", "erreur"
        elif etat == "terminee" and texte.lstrip().startswith(MARQUE):
            resume = " ".join(texte.lstrip()[len(MARQUE):].split())
            try:
                relais = self._relayer(message, ecran or ACCUEIL, captures, identifiant, resume)
                texte, etat = "", "transmise"
            except OSError as erreur:
                texte, etat = f"Demande non enregistrée : {erreur}", "erreur"
        with self.verrou:
            self._noter_session(cle, session)
            for m in self.historique["messages"]:
                if m.get("id") == identifiant:
                    m.update(texte=texte, etat=etat, lu=False)
                    if mesure:
                        m["mesure"] = mesure
                    if relais:
                        m["relais"] = relais
                    if en_rd:
                        m["rd"] = True
            ecrire_json(self.fichier, self.historique)
