import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ecoute_direct as ed


class Ecoute(unittest.TestCase):
    def sortie(self, root, since=0.0):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            ed.listen(root, since, True)
        return buffer.getvalue().splitlines()

    def test_phrase_affichee_et_segment_vide_ignore(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "s1"
            session.mkdir()
            (session / "a_0001.json").write_text(json.dumps({"texte": "bonjour  l'IA"}), encoding="utf-8")
            (session / "a_0002.json").write_text(json.dumps({"texte": ""}), encoding="utf-8")
            (session / "a_0003.json").write_text("pas du json", encoding="utf-8")
            self.assertEqual(self.sortie(Path(tmp)), ["SESSION s1", "VOIX a_0001 | bonjour l'IA"])

    def test_segments_anterieurs_ignores(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "s1"
            session.mkdir()
            (session / "a_0001.json").write_text(json.dumps({"texte": "ancien"}), encoding="utf-8")
            self.assertEqual(self.sortie(Path(tmp), since=4102444800.0), ["SESSION s1"])

    def test_dossier_absent(self):
        self.assertEqual(self.sortie(Path("introuvable_xyz")), [])


if __name__ == "__main__":
    unittest.main()
