import io
import json
import sys
import tempfile
import threading
import time
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import archiver_transcriptions as at
import config
import moteur_voix as mv
import playtest_ui as ui
import transcrire_playtest as tp

FAUX_MOTEUR = """
import json, sys
def say(m):
    print(json.dumps(m), flush=True)
say({"jeton": "abc"})
say({"pret": True, "chargement": 0})
for line in sys.stdin:
    request = json.loads(line)
    if request.get("quit"):
        break
    say({"id": request["id"], "segments": [[0.5, "Je voudrais une lune"]], "calcul": 0.1})
say({"libere": True})
"""


def ecrire_wav(chemin, amplitude, secondes=1.0):
    with wave.open(str(chemin), "wb") as sortie:
        sortie.setparams((2, 2, 16000, 0, "NONE", ""))
        sortie.writeframes(int(amplitude).to_bytes(2, "little", signed=True) * int(32000 * secondes))


def faux_cfg(racine):
    return config.Config(jeu="Mon Jeu", projet=racine, userdata=racine, sortie=racine / "sortie", session_gpu="session_test")


class FauxVerrou:
    def __init__(self, codes):
        self.codes = list(codes)
        self.jeton = None
        self.rendu = 0

    def prendre(self):
        code = self.codes.pop(0)
        if code == 0:
            self.jeton = "abc"
        return code

    def prolonger(self):
        return 0

    def pause_demandee(self):
        return False

    def rendre(self):
        self.rendu += 1


class FauxModele:
    def transcribe(self, audio, **options):
        return {"segments": [{"start": 1.0, "text": " Bonjour ", "no_speech_prob": 0.1, "avg_logprob": -0.2},
                             {"start": 2.0, "text": "...", "no_speech_prob": 0.1, "avg_logprob": -0.2},
                             {"start": 3.0, "text": "Merci", "no_speech_prob": 0.9, "avg_logprob": -1.2}]}


class Entree:
    def __init__(self, lignes):
        self.lignes = lignes

    def __iter__(self):
        for ligne in self.lignes:
            time.sleep(0.2)
            yield ligne


def lancer(verrou, lignes, charger=FauxModele, **options):
    sortie = io.StringIO()
    mv.travailleur(Entree(lignes), verrou=verrou, charger=charger, lire=lambda wav: None, sortie=sortie, attente=0.01, **options)
    return [json.loads(l) for l in sortie.getvalue().splitlines()]


class Travailleur(unittest.TestCase):
    def test_attend_le_jeton_puis_transcrit_et_rend(self):
        verrou = FauxVerrou([2, 2, 0])
        messages = lancer(verrou, ['{"id": 1, "wav": "a.wav"}\n'])
        self.assertEqual([m for m in messages if "attente" in m], [{"attente": 2}])
        self.assertEqual(next(m for m in messages if m.get("id") == 1)["segments"], [[1.0, "Bonjour"]])
        self.assertEqual(verrou.rendu, 1)

    def test_rend_le_jeton_sur_erreur(self):
        def echec():
            raise RuntimeError("cuda")
        verrou = FauxVerrou([0])
        messages = lancer(verrou, [], charger=echec)
        self.assertTrue(any("cuda" in m.get("erreur", "") for m in messages))
        self.assertEqual(verrou.rendu, 1)

    def test_fermeture_pendant_l_attente(self):
        verrou = FauxVerrou([4] * 500)
        lancer(verrou, ['{"quit": true}\n'])
        self.assertEqual(verrou.rendu, 1)

    def test_abandonne_et_quitte_la_file_si_vram_occupee(self):
        verrou = FauxVerrou([4] * 500)
        messages = lancer(verrou, ['{"id": 1, "wav": "a.wav"}\n'] * 5, occupee_max=0.05)
        self.assertTrue(any("VRAM" in m.get("erreur", "") for m in messages))
        self.assertEqual(verrou.rendu, 1)

    def test_attente_bornee(self):
        verrou = FauxVerrou([2] * 500)
        messages = lancer(verrou, ['{"id": 1, "wav": "a.wav"}\n'] * 5, attente_max=0.05)
        self.assertTrue(any("file" in m.get("erreur", "") for m in messages))
        self.assertEqual(verrou.rendu, 1)

    def test_verrou_libere_avec_son_jeton(self):
        appels = []

        def executer(arguments):
            appels.append(arguments)
            return 0, "", "jeton=xyz\n" if arguments[0] == "acquire" else ""

        verrou = mv.Verrou(executer, session="session_test")
        verrou.prendre()
        verrou.rendre()
        verrou.rendre()
        self.assertEqual(appels[1], ["release", "session_test", "--jeton", "xyz"])
        self.assertEqual(appels[2], ["cancel", "session_test"])


class Client(unittest.TestCase):
    def test_cycle_complet_avec_processus(self):
        with tempfile.TemporaryDirectory() as dossier:
            script = Path(dossier) / "faux.py"
            script.write_text(FAUX_MOTEUR, encoding="utf-8")
            verrou = FauxVerrou([])
            moteur = mv.Moteur(lambda m: None, commande=[sys.executable, "-u", str(script)], verrou=verrou).demarrer()
            self.assertTrue(moteur.pret.wait(20))
            self.assertEqual(moteur.transcrire("a.wav")[0], [(0.5, "Je voudrais une lune")])
            moteur.arreter()
            self.assertFalse(moteur.vivant())
            self.assertEqual(verrou.rendu, 0)
            with self.assertRaises(mv.MoteurIndisponible):
                moteur.transcrire("a.wav")

    def test_processus_mort_le_client_rend_le_jeton(self):
        with tempfile.TemporaryDirectory() as dossier:
            script = Path(dossier) / "faux.py"
            script.write_text('import json\nprint(json.dumps({"jeton": "abc"}), flush=True)\n', encoding="utf-8")
            verrou = FauxVerrou([])
            moteur = mv.Moteur(lambda m: None, commande=[sys.executable, "-u", str(script)], verrou=verrou).demarrer()
            self.assertTrue(moteur.termine.wait(20))
            self.assertFalse(moteur.vivant())
            moteur.arreter()
            self.assertEqual(verrou.rendu, 1)


class Bouton(unittest.TestCase):
    def test_actif_seulement_quand_tout_est_pret(self):
        self.assertEqual("", ui.transcription_wait_reason(False, False, "s", True, False))
        for etat in ((True, False, "s", True, False), (False, True, "s", True, False), (False, False, "", True, False),
                     (False, False, "s", False, False), (False, False, "s", True, True)):
            self.assertNotEqual("", ui.transcription_wait_reason(*etat), etat)


class Sorties(unittest.TestCase):
    def test_lot_portail_sans_trou(self):
        wavs = [Path("s_%02d.wav" % i) for i in (3, 4, 6, 7)]
        self.assertEqual(ui.contiguous(wavs), wavs[:2])

    def test_segment_muet(self):
        with tempfile.TemporaryDirectory() as dossier:
            muet, parle = Path(dossier) / "m.wav", Path(dossier) / "p.wav"
            ecrire_wav(muet, 30)
            ecrire_wav(parle, 1500)
            self.assertTrue(mv.est_muet(muet))
            self.assertFalse(mv.est_muet(parle))

    def test_sortie_directe_lue_par_l_archivage(self):
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            cfg = faux_cfg(racine)
            cible = tp.ecrire_direct(cfg, "2026-01-02_10h00", "2026-01-02_10h00_03.wav", [(0.5, "Il faut une lune.")], "moteur", 0.4, racine)
            donnees = json.loads(cible.read_text(encoding="utf-8"))
            self.assertEqual(donnees["texte"], "Il faut une lune.")
            chemins = at.resultats_portail(racine, cfg.prefixe_portail)["2026-01-02_10h00_03.wav"]
            self.assertEqual(tp.lire_resultat(chemins), [(0.5, "Il faut une lune.")])
            self.assertIsNone(tp.ecrire_direct(cfg, "s", "s_01.wav", [], "moteur", 0.1, racine))

    def test_transcriber_ignore_le_silence_et_rend_le_gpu(self):
        class Faux:
            pause = False
            erreur = ""
            arrete = 0

            def __init__(self):
                self.pret = threading.Event()
                self.pret.set()
                self.demandes = []

            def vivant(self):
                return True

            def transcrire(self, wav):
                self.demandes.append(wav.name)
                return [(0.0, "Le saut est trop court"), (1.0, "Merci.")], 0.1

            def arreter(self):
                self.arrete += 1

        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            ecrire_wav(racine / "s_01.wav", 20)
            ecrire_wav(racine / "s_02.wav", 3000)
            (racine / "s.jsonl").write_text("", encoding="utf-8")
            time.sleep(0.5)
            moteur, finis = Faux(), []
            anciens = ui.subprocess.Popen, ui.game_running
            ui.game_running = lambda cfg: False
            ui.subprocess.Popen = lambda *a, **k: None
            try:
                fil = ui.Transcriber(faux_cfg(racine), racine, "s", False, lambda *a: None, lambda *a: None, finis.append, moteur)
                fil.start()
                fil.join(20)
            finally:
                ui.subprocess.Popen, ui.game_running = anciens
            self.assertEqual(moteur.demandes, ["s_02.wav"])
            self.assertEqual(moteur.arrete, 1)
            self.assertEqual(json.loads((racine / "sortie" / "direct" / "s" / "s_02.json").read_text(encoding="utf-8"))["texte"], "Le saut est trop court")
            self.assertTrue(finis and finis[0] is not None)


class FauxPortail:
    def __init__(self, etats, apres_creation=None):
        self.etats = etats
        self.apres_creation = apres_creation
        self.appels = []

    def requete(self, chemin, body=None, timeout=5):
        self.appels.append(chemin)
        if chemin == "/demandes":
            if self.apres_creation:
                self.apres_creation()
            return {"id": "abc123"}
        if chemin.endswith("/annuler"):
            return {}
        return {"etat": self.etats.pop(0), "chemins": ["x.json"]}


class Portail(unittest.TestCase):
    def test_arret_retire_la_demande_de_la_file(self):
        arret = threading.Event()
        portail = FauxPortail([], apres_creation=arret.set)
        self.assertIsNone(tp.demander_portail(faux_cfg(Path(".")), "a.wav", arret, client=portail))
        self.assertEqual(portail.appels, ["/demandes", "/demandes/abc123/annuler"])

    def test_delai_depasse_retire_la_demande(self):
        portail = FauxPortail(["attente"] * 5)
        with self.assertRaises(tp.ErreurPortail):
            tp.demander_portail(faux_cfg(Path(".")), "a.wav", delai=-1.0, client=portail)
        self.assertEqual(portail.appels[-1], "/demandes/abc123/annuler")

    def test_demande_livree_sans_annulation(self):
        portail = FauxPortail(["actif", "livre"])
        self.assertEqual(tp.demander_portail(faux_cfg(Path(".")), "a.wav", client=portail), [Path("x.json")])
        self.assertNotIn("/demandes/abc123/annuler", portail.appels)


if __name__ == "__main__":
    unittest.main()
