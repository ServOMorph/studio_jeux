import array
import json
import math
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

VERTIA = Path("D:/ServOMorph/VertIA_v3")
VERROU = VERTIA / "_orchestration" / "vram_lock.py"
PYTHON_MOTEUR = VERTIA / "engines" / "voix" / "whisper" / ".venv" / "Scripts" / "python.exe"
DOSSIER_MODELES = VERTIA / "models" / "whisper"
MODELE = "large-v3-turbo"
SESSION_DEFAUT = "studio_jeux"
NO_WINDOW = 0x08000000
BAIL_MINUTES = 20
PROLONGATION_MINUTES = 10
CODES_ATTENTE = {2: "GPU détenu par une autre session, en file", 3: "mesure VRAM impossible",
                 4: "VRAM déjà occupée (le jeton doit être pris avant le lancement du jeu)",
                 7: "pause GPU active (bouton « Lever la pause GPU »)"}
FILTRE = "highpass=f=80,dynaudnorm=f=200:g=15:m=30"
SEUIL_MUET_DB = -45.0
ATTENTE_MAX_S = 60.0
VRAM_OCCUPEE_MAX_S = 20.0


def ffmpeg():
    return shutil.which("ffmpeg") or "D:/ServOMorph/ffmpeg/bin/ffmpeg.exe"


def niveau_max_db(wav, fenetre=0.1):
    with wave.open(str(wav), "rb") as source:
        if source.getsampwidth() != 2:
            return 0.0
        pas = max(1, int(source.getframerate() * fenetre)) * source.getnchannels()
        samples = array.array("h", source.readframes(source.getnframes()))
    fort = 0.0
    for debut in range(0, len(samples), pas):
        bloc = samples[debut:debut + pas:3]
        if bloc:
            fort = max(fort, math.sqrt(sum(v * v for v in bloc) / len(bloc)))
    return 20.0 * math.log10(fort / 32768.0) if fort > 0 else -200.0


def est_muet(wav, seuil=SEUIL_MUET_DB):
    try:
        return niveau_max_db(wav) < seuil
    except (OSError, EOFError, wave.Error):
        return False


def disponible():
    return PYTHON_MOTEUR.exists() and VERROU.exists() and (DOSSIER_MODELES / (MODELE + ".pt")).is_file()


class Verrou:
    def __init__(self, executer=None, session=SESSION_DEFAUT, note="transcription en direct"):
        self.executer = executer or self._executer
        self.session = session
        self.note = note
        self.jeton = None

    @staticmethod
    def _executer(arguments):
        resultat = subprocess.run([sys.executable, str(VERROU)] + arguments, stdin=subprocess.DEVNULL, capture_output=True, timeout=60, creationflags=NO_WINDOW)
        return resultat.returncode, resultat.stdout.decode("utf-8", "replace"), resultat.stderr.decode("utf-8", "replace")

    def prendre(self):
        code, _, erreur = self.executer(["acquire", self.session, "--gb", "2", "--minutes", str(BAIL_MINUTES), "--priority", "1", "--non-interruptible", "--note", self.note])
        for ligne in erreur.splitlines():
            if ligne.startswith("jeton="):
                self.jeton = ligne[len("jeton="):].strip()
        return code

    def prolonger(self):
        return self.executer(["extend", self.session, "--minutes", str(PROLONGATION_MINUTES)])[0]

    def pause_demandee(self):
        return self.executer(["should-pause", self.session])[0] == 0

    def rendre(self):
        if self.jeton is None:
            self.executer(["cancel", self.session])
            return
        jeton, self.jeton = self.jeton, None
        self.executer(["release", self.session, "--jeton", jeton])


def charger_modele():
    import numpy
    import whisper

    if not (DOSSIER_MODELES / (MODELE + ".pt")).is_file():
        raise FileNotFoundError("poids Whisper absents : " + MODELE)
    modele = whisper.load_model(MODELE, device="cpu", download_root=str(DOSSIER_MODELES))
    modele.half()
    for couche in modele.modules():
        if isinstance(couche, whisper.model.LayerNorm):
            couche.float()
    modele.to("cuda")
    modele.transcribe(numpy.zeros(16000, dtype=numpy.float32), language="fr", fp16=True, temperature=0.0)
    return modele


def lire_audio(wav):
    import numpy

    brut = subprocess.run([ffmpeg(), "-loglevel", "error", "-i", str(wav), "-af", FILTRE, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                          stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=60, creationflags=NO_WINDOW).stdout
    return numpy.frombuffer(brut, dtype=numpy.float32).copy()


def segments_parles(resultat):
    retenus = []
    for s in resultat.get("segments", []):
        texte = s["text"].strip()
        if not texte.strip(" .…-_,;:!?'\""):
            continue
        if s.get("no_speech_prob", 0.0) > 0.6 and s.get("avg_logprob", 0.0) < -0.8:
            continue
        retenus.append([float(s["start"]), texte])
    return retenus


def travailleur(entree, verrou=None, session=SESSION_DEFAUT, charger=charger_modele, lire=lire_audio, sortie=None, attente=3.0, attente_max=ATTENTE_MAX_S, occupee_max=VRAM_OCCUPEE_MAX_S):
    if sortie is None:
        sortie = sys.stdout
        sys.stdout = sys.stderr
    verrou = verrou or Verrou(session=session)
    demandes = queue.Queue()

    def lire_entree():
        for ligne in entree:
            try:
                demandes.put(json.loads(ligne))
            except ValueError:
                continue
        demandes.put({"quit": True})

    def envoyer(message):
        try:
            sortie.write(json.dumps(message, ensure_ascii=False) + "\n")
            sortie.flush()
        except (OSError, ValueError):
            pass

    threading.Thread(target=lire_entree, daemon=True).start()
    try:
        dernier_code = None
        debut_attente = time.monotonic()
        debut_occupee = None
        while True:
            code = verrou.prendre()
            if code == 0:
                break
            if code not in CODES_ATTENTE:
                envoyer({"erreur": "jeton GPU refusé (code %d)" % code})
                return
            maintenant = time.monotonic()
            debut_occupee = (debut_occupee or maintenant) if code == 4 else None
            occupee = debut_occupee is not None and maintenant - debut_occupee >= occupee_max
            if code == 7 or occupee or maintenant - debut_attente >= attente_max:
                envoyer({"erreur": CODES_ATTENTE[code], "pause": code == 7})
                return
            if code != dernier_code:
                dernier_code = code
                envoyer({"attente": code})
            try:
                if demandes.get(timeout=attente).get("quit"):
                    return
            except queue.Empty:
                pass
        envoyer({"jeton": verrou.jeton})
        debut = time.monotonic()
        modele = charger()
        envoyer({"pret": True, "chargement": round(time.monotonic() - debut, 2)})
        prolonge = verifie = time.monotonic()
        while True:
            try:
                demande = demandes.get(timeout=1.0)
            except queue.Empty:
                demande = None
            if demande is not None and demande.get("quit"):
                return
            maintenant = time.monotonic()
            if maintenant - prolonge >= PROLONGATION_MINUTES * 60:
                prolonge = maintenant
                if verrou.prolonger() != 0:
                    envoyer({"erreur": "jeton GPU perdu"})
                    return
            if maintenant - verifie >= 5.0:
                verifie = maintenant
                if verrou.pause_demandee():
                    envoyer({"erreur": "pause GPU demandée", "pause": True})
                    return
            if demande is None:
                continue
            debut = time.monotonic()
            try:
                audio = lire(demande["wav"])
                resultat = modele.transcribe(audio, language="fr", fp16=True, temperature=0.0, condition_on_previous_text=False)
                envoyer({"id": demande["id"], "segments": segments_parles(resultat), "calcul": round(time.monotonic() - debut, 2)})
            except Exception as error:
                envoyer({"id": demande["id"], "echec": "%s: %s" % (type(error).__name__, error)})
    except Exception as error:
        envoyer({"erreur": "%s: %s" % (type(error).__name__, error)})
    finally:
        try:
            verrou.rendre()
            envoyer({"libere": True})
        except Exception as error:
            envoyer({"erreur": "jeton non rendu : %s" % error})


def isoler_entree():
    copie = os.dup(0)
    vide = os.open(os.devnull, os.O_RDONLY)
    os.dup2(vide, 0)
    os.close(vide)
    return os.fdopen(copie, "r", encoding="utf-8", errors="replace")


class MoteurIndisponible(Exception):
    pass


class Moteur:
    def __init__(self, log, commande=None, journal=None, verrou=None, session=SESSION_DEFAUT):
        self.log = log
        self.commande = commande or [str(PYTHON_MOTEUR), "-u", "-B", str(Path(__file__).resolve()), "--worker", "--session", session]
        self.journal = journal
        self.verrou = verrou or Verrou(session=session)
        self.reponses = queue.Queue()
        self.pret = threading.Event()
        self.termine = threading.Event()
        self.erreur = ""
        self.pause = False
        self.code_attente = None
        self.libere = False
        self.numero = 0
        self.proc = None
        self._arret = threading.Lock()

    def demarrer(self):
        erreurs = subprocess.DEVNULL
        if self.journal is not None:
            self.journal.parent.mkdir(parents=True, exist_ok=True)
            erreurs = open(self.journal, "a", encoding="utf-8")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        try:
            self.proc = subprocess.Popen(self.commande, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=erreurs,
                                         encoding="utf-8", errors="replace", env=env, creationflags=NO_WINDOW)
        except OSError as error:
            self.erreur = str(error)
            self.termine.set()
            return self
        finally:
            if erreurs is not subprocess.DEVNULL:
                erreurs.close()
        threading.Thread(target=self._recevoir, daemon=True).start()
        return self

    def _recevoir(self):
        for ligne in self.proc.stdout:
            try:
                message = json.loads(ligne)
            except ValueError:
                continue
            if "jeton" in message:
                self.verrou.jeton = message["jeton"]
                self.log("Jeton GPU pris, chargement du modèle de transcription ...")
            elif message.get("pret"):
                self.code_attente = None
                self.pret.set()
                self.log("Moteur de transcription prêt (chargé en %.0f s)." % message.get("chargement", 0.0))
            elif "attente" in message:
                self.code_attente = message["attente"]
                self.log("Moteur en attente : %s." % CODES_ATTENTE.get(self.code_attente, "code %s" % self.code_attente))
            elif "erreur" in message:
                self.erreur = message["erreur"]
                self.pause = bool(message.get("pause"))
                self.log("Moteur de transcription arrêté : %s" % self.erreur)
            elif message.get("libere"):
                self.libere = True
            else:
                self.reponses.put(message)
        if not self.libere and not self.erreur and not self._arret.locked():
            self.erreur = "le processus de transcription s'est interrompu"
        self.proc.stdout.close()
        self.termine.set()
        self.reponses.put(None)

    def vivant(self):
        return not self.termine.is_set() and not self._arret.locked()

    def transcrire(self, wav, delai=90.0):
        if not self.vivant() or not self.pret.is_set():
            raise MoteurIndisponible(self.erreur or "moteur non prêt")
        self.numero += 1
        try:
            self.proc.stdin.write(json.dumps({"id": self.numero, "wav": str(wav)}) + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError) as error:
            raise MoteurIndisponible(str(error))
        limite = time.monotonic() + delai
        while True:
            try:
                reponse = self.reponses.get(timeout=max(0.1, limite - time.monotonic()))
            except queue.Empty:
                self.erreur = "transcription sans réponse après %.0f s" % delai
                raise MoteurIndisponible(self.erreur)
            if reponse is None:
                raise MoteurIndisponible(self.erreur or "moteur arrêté")
            if reponse.get("id") != self.numero:
                continue
            if "echec" in reponse:
                self.log("Segment illisible : %s" % reponse["echec"])
                return [], 0.0
            return [(debut, texte) for debut, texte in reponse["segments"]], reponse.get("calcul", 0.0)

    def arreter(self, delai=15.0):
        if not self._arret.acquire(blocking=False):
            self.termine.wait(delai)
            return
        if self.proc is None:
            return
        try:
            self.proc.stdin.write('{"quit": true}\n')
            self.proc.stdin.close()
        except (OSError, ValueError):
            pass
        try:
            self.proc.wait(delai)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True, creationflags=NO_WINDOW)
        self.termine.wait(5.0)
        if not self.libere:
            self.verrou.rendre()


if __name__ == "__main__":
    if "--worker" in sys.argv[1:]:
        arguments = sys.argv[1:]
        nom_session = arguments[arguments.index("--session") + 1] if "--session" in arguments and arguments.index("--session") + 1 < len(arguments) else SESSION_DEFAUT
        travailleur(entree=isoler_entree(), session=nom_session)
