import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import retours


class Retours(unittest.TestCase):
    def test_normalisation_des_anciens_fichiers(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "retours.json"
            chemin.write_text(json.dumps([{"content": "Ancien", "status": "bizarre"}, {"content": " "}, 12]), encoding="utf-8")
            notes = retours.load_notes(chemin)
            self.assertEqual(len(notes), 1)
            self.assertEqual((notes[0]["id"], notes[0]["status"], notes[0]["title"]), ("ancien_0", "new", "Ancien"))
            self.assertEqual(len(notes[0]["messages"]), 1)
            self.assertEqual(retours.load_notes(Path(dossier) / "absent.json"), [])

    def test_reponse_puis_sauvegarde(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "sous" / "retours.json"
            retours.save_notes(chemin, [{"id": "a", "content": "x", "title": "x", "status": "new", "messages": []}])
            notes = retours.load_notes(chemin)
            self.assertEqual(retours.find_note(notes, "a")["id"], "a")
            with self.assertRaises(SystemExit):
                retours.find_note(notes, "b")


if __name__ == "__main__":
    unittest.main()
