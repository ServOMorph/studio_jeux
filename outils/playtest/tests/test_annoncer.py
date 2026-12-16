import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import annoncer


class Annonce(unittest.TestCase):
    def test_annonce_avec_voix(self):
        with tempfile.TemporaryDirectory() as dossier:
            file_attente = Path(dossier) / "annonces"

            def voix(texte, audio, attente):
                audio.write_bytes(b"RIFF")
                return True

            self.assertEqual(annoncer.annoncer(file_attente, "  Bonjour   le   test ", voix), 0)
            demande = json.loads(next(file_attente.glob("*.json")).read_text(encoding="utf-8"))
            self.assertEqual(demande["texte"], "Bonjour le test")
            self.assertEqual(demande["audio"], next(file_attente.glob("*.wav")).name)
            self.assertGreater(demande["expire"], time.time())
            self.assertEqual(list(file_attente.glob("*.tmp")), [])

    def test_annonce_sans_voix_ou_vide(self):
        with tempfile.TemporaryDirectory() as dossier:
            file_attente = Path(dossier) / "annonces"
            self.assertEqual(annoncer.annoncer(file_attente, "Sous-titre seul", lambda t, a, w: False), 1)
            self.assertEqual(json.loads(next(file_attente.glob("*.json")).read_text(encoding="utf-8"))["audio"], "")
            self.assertEqual(annoncer.annoncer(file_attente, "   ", lambda t, a, w: True), 1)
            self.assertEqual(len(list(file_attente.glob("*.json"))), 1)


if __name__ == "__main__":
    unittest.main()
