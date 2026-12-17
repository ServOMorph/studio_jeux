import json
import os
import re
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

VERTIA = Path("D:/ServOMorph/VertIA_v3")
SESSION = "studio_jeux"
ADRESSE = f"http://127.0.0.1:{os.environ.get('VERTIA_PORT', '4310')}/api/v1"
TEXTE_MAX = 2000
DELAI = 120


class VoixIndisponible(Exception):
    pass


class VoixOccupee(Exception):
    pass


def texte_parle(texte: str) -> str:
    texte = re.sub(r"```.*?(```|$)", " (bloc de code) ", texte, flags=re.S)
    texte = re.sub(r"[`*#]+", "", texte)
    return re.sub(r"\s+", " ", texte).strip()[:TEXTE_MAX]


def lire_transcription(chemins: list[Path]) -> str:
    for chemin in chemins:
        if chemin.suffix.lower() == ".json" and chemin.exists():
            try:
                segments = json.loads(chemin.read_text(encoding="utf-8")).get("segments")
            except (ValueError, AttributeError):
                continue
            if isinstance(segments, list) and segments:
                return " ".join(str(s.get("texte", s.get("text", ""))).strip() for s in segments).strip()
    for chemin in chemins:
        if chemin.suffix.lower() == ".txt" and chemin.exists():
            return chemin.read_text(encoding="utf-8").strip()
    raise VoixIndisponible("Le portail n'a rendu aucune transcription.")


def lisible(message: str) -> str:
    """Message destine a l'ecran : jamais de JSON brut, avec la marche a suivre pour un refus connu."""
    texte, code = message.strip(), ""
    if texte.startswith(("{", "[")):
        try:
            detail = json.loads(texte)
            detail = detail.get("detail", detail)
            if isinstance(detail, dict):
                code = str(detail.get("motif_code", ""))
                texte = str(detail.get("message") or code or "Le portail a refusé la demande.")
            else:
                texte = detail if isinstance(detail, str) else "Le portail a refusé la demande."
        except (ValueError, AttributeError):
            texte = "Le portail a refusé la demande."
    if code == "session_inconnue" or "non déclarée" in texte or "pause" in (code + texte).lower():
        texte += (f" Pour activer la voix : déclarer {SESSION} dans vram_lock.py de VertIA"
                  " et lever la pause.")
    return texte


class Portail:
    def __init__(self, commande: list[str] | None = None, adresse: str = ADRESSE,
                 verrou: Path = VERTIA / "_orchestration" / "vram_lock.py"):
        self.commande = commande or [sys.executable, str(VERTIA / "vertia_gen.py")]
        self.adresse = adresse
        self.verrou = Path(verrou)
        self.occupe = threading.Lock()
        self.dernier: dict | None = None

    def joignable(self) -> bool:
        try:
            with urllib.request.urlopen(self.adresse + "/sante", timeout=3):
                return True
        except (OSError, ValueError):
            return False

    def session_declaree(self) -> bool | None:
        try:
            ligne = re.search(r"^SESSIONS\s*=\s*\{(.*?)\}", self.verrou.read_text(encoding="utf-8"), re.M | re.S)
        except OSError:
            return None
        return None if ligne is None else f'"{SESSION}"' in ligne.group(1)

    def etat(self) -> dict:
        if not self.joignable():
            return {"etat": "arrete", "raison": "Portail VertIA arrêté.", "bloquant": True}
        if self.session_declaree() is False:
            return {"etat": "refusee", "bloquant": True,
                    "raison": lisible(f"Session « {SESSION} » non déclarée.")}
        return self.dernier or {"etat": "inconnu", "raison": "Aucun appel effectué depuis le démarrage."}

    def _appeler(self, capacite: str, *arguments: str) -> list[Path]:
        if not self.joignable():
            raise VoixIndisponible("Portail VertIA arrêté.")
        commande = self.commande + [capacite, "--session", SESSION, "--essais", "1", "--timeout", str(DELAI), *arguments]
        try:
            resultat = subprocess.run(
                commande, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=DELAI + 90, env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
        except (OSError, subprocess.TimeoutExpired) as erreur:
            raise VoixIndisponible(f"Appel au portail impossible : {erreur}") from erreur
        if resultat.returncode != 0:
            message = "\n".join(l for l in resultat.stderr.splitlines() if not l.startswith("id=")).strip()
            message = message or f"Code de retour {resultat.returncode}"
            if resultat.returncode == 5:
                self._annuler(resultat.stderr)
            self.dernier = {"etat": "refusee", "raison": lisible(message)}
            raise VoixIndisponible(message)
        self.dernier = {"etat": "acceptee", "raison": "Dernier appel réussi."}
        return [Path(l.strip()) for l in resultat.stdout.splitlines() if l.strip()]

    def _annuler(self, erreurs: str) -> None:
        demande = re.search(r"^id=(\w+)$", erreurs, re.M)
        if demande:
            try:
                requete = urllib.request.Request(f"{self.adresse}/demandes/{demande.group(1)}/annuler", data=b"", method="POST")
                urllib.request.urlopen(requete, timeout=10).close()
            except (OSError, ValueError):
                pass

    def _deposer(self, wav: bytes) -> str:
        requete = urllib.request.Request(f"{self.adresse}/inbox?extension=wav", data=wav,
                                         headers={"Content-Type": "application/octet-stream"}, method="POST")
        try:
            with urllib.request.urlopen(requete, timeout=30) as reponse:
                return json.load(reponse)["nom"]
        except (OSError, ValueError, KeyError) as erreur:
            raise VoixIndisponible(f"Dépôt du son refusé par le portail : {erreur}") from erreur

    def _reserver(self) -> None:
        if not self.occupe.acquire(blocking=False):
            raise VoixOccupee("Une opération vocale est déjà en cours.")

    def transcrire(self, wav: bytes) -> str:
        self._reserver()
        try:
            # Session refusee : aucun son n'est depose, le portail donne lui-meme son message.
            nom = "absent.wav"
            if self.joignable() and self.session_declaree() is not False:
                nom = self._deposer(wav)
            return lire_transcription(self._appeler("voix.transcrire", "--param", f"source={nom}", "langue=fr"))
        finally:
            self.occupe.release()

    def synthetiser(self, texte: str) -> bytes:
        dit = texte_parle(texte)
        if not dit:
            raise VoixIndisponible("Rien à lire.")
        self._reserver()
        try:
            chemins = self._appeler("voix.generer", f"--prompt={dit}", "--param", "moteur=piper")
            for chemin in chemins:
                if chemin.suffix.lower() == ".wav" and chemin.is_file():
                    return chemin.read_bytes()
            raise VoixIndisponible("Le portail n'a rendu aucun fichier audio.")
        finally:
            self.occupe.release()
