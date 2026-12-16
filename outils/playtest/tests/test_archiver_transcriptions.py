import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import archiver_transcriptions as at
import config


class Filtrage(unittest.TestCase):
    def test_bruit_ecarte(self):
        for texte in ("Merci.", "Sous-titrage ST' 501", "Merci d'avoir regardé cette vidéo !", "C'est parti ! C'est parti !", "...", "Unynı peu", "Спасибо"):
            self.assertEqual(at.phrases_utiles(texte), [], texte)

    def test_phrase_reelle_gardee(self):
        self.assertEqual(at.phrases_utiles("Merci de baisser la musique. Merci."), ["Merci de baisser la musique."])

    def test_boucle_reduite(self):
        self.assertEqual(at.phrases_utiles("le saut, le saut, le saut, le saut, le saut, le saut, le saut."), ["le saut."])

    def test_retranscriptions_dedoublonnees(self):
        voix = [(10, "Je veux qu'il y ait des tâches, tu lances un agent dessus."), (20, "Il y a des tâches, tu lances un agent dessus."), (22, "Tu lances un agent dessus.")]
        self.assertEqual(len(at.extraire(voix)), 1)

    def test_categories_et_complement(self):
        voix = [(1, "Je voudrais une musique plus triste."), (5, "Avec de la guitare et du piano."), (60, "Les touches ne vont pas."), (90, "1, 2, 1, 2")]
        entrees = at.extraire(voix)
        self.assertEqual([e["genre"] for e in entrees], ["demande", "bug"])
        self.assertIn("guitare", entrees[0]["texte"])

    def test_statut(self):
        themes = {"musique": ("musique",), "touches": ("zqsd",)}
        taches = [(at.normaliser("Musique lente"), False), (at.normaliser("Touches ZQSD"), True)]
        self.assertEqual(at.statut("Je joue en ZQSD", taches, themes), "fait")
        self.assertEqual(at.statut("La musique ne va pas", taches, themes), "à traiter")
        self.assertEqual(at.statut("Je joue en ZQSD", taches), "à traiter")

    def test_themes_charges_depuis_json(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "playtest_themes.json"
            chemin.write_text('{"Musique": ["Musique", "Guitare"], "invalide": 3}', encoding="utf-8")
            self.assertEqual(at.charger_themes(chemin), {"Musique": ("musique", "guitare")})
            self.assertEqual(at.charger_themes(Path(dossier) / "absent.json"), {})

    def test_contexte_generique(self):
        evenements = [{"t": 0, "evenement": "ecran", "scene": "menu"}, {"t": 5, "evenement": "niveau", "numero": 2}, {"t": 6, "evenement": "segment"}]
        self.assertEqual(at.contexte(evenements, 10), "écran menu ; dernier événement : niveau (numero=2)")
        self.assertEqual(at.contexte(evenements, 200), "écran menu")
        self.assertEqual(at.contexte([], 1), "écran inconnu")

    def test_relance_sans_doublon(self):
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            (racine / "2026-01-02_10h00_transcription.md").write_text(
                "# Partie\n\n- `00:00:00` _Jeu_ : ecran (scene=niveau_1)\n- `00:00:05` _Jeu_ : niveau (numero=2)\n- `00:00:10` **Voix** : Il faut une lune.\n", encoding="utf-8")
            cfg = config.Config(jeu="Mon Jeu", projet=racine, userdata=racine, sortie=racine)
            options = dict(transcriptions=racine, journaux=racine, outbox=racine / "vide", archives=racine / "archives", roadmap=racine / "absent.md")
            at.archiver(cfg, **options)
            premier = (racine / "archives" / "index.md").read_text(encoding="utf-8")
            at.archiver(cfg, **options)
            self.assertEqual((racine / "archives" / "index.md").read_text(encoding="utf-8"), premier)
            self.assertEqual(premier.count("Il faut une lune."), 1)
            self.assertIn("10:00:10", premier)
            self.assertIn("écran niveau_1 ; dernier événement : niveau (numero=2)", (racine / "archives" / "2026-01-02_10h00.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
