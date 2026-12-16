import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
import run_playtest


class Configuration(unittest.TestCase):
    def test_nom_lu_dans_project_godot(self):
        with tempfile.TemporaryDirectory() as dossier:
            (Path(dossier) / "project.godot").write_text('config_version=5\n\n[application]\n\nconfig/name="Mon Super Jeu"\n', encoding="utf-8")
            cfg, _ = config.analyser(arguments=["--projet", dossier])
            self.assertEqual(cfg.jeu, "Mon Super Jeu")
            self.assertEqual(cfg.userdata.name, "Mon Super Jeu")
            self.assertEqual(cfg.sortie, Path(dossier).resolve() / "_docs" / "playtests")
            self.assertEqual(cfg.prefixe_portail, "mon_super_jeu_playtest_")
            self.assertEqual(cfg.exe.name, "mon_super_jeu.exe")

    def test_arguments_explicites_et_aller_retour(self):
        with tempfile.TemporaryDirectory() as dossier:
            cfg, _ = config.analyser(arguments=["--projet", dossier, "--jeu", "Autre", "--userdata", dossier + "/u", "--sortie", dossier + "/s", "--session-gpu", "x"])
            self.assertEqual((cfg.jeu, cfg.session_gpu), ("Autre", "x"))
            relu, _ = config.analyser(arguments=cfg.arguments())
            self.assertEqual(relu, cfg)

    def test_dossiers_de_donnees(self):
        cfg = config.Config(jeu="J", projet=Path("p"), userdata=Path("u"), sortie=Path("s"), session_gpu="g")
        self.assertEqual(cfg.sessions, Path("u/studio_playtest/sessions"))
        self.assertEqual(cfg.annonces, Path("u/studio_playtest/annonces"))
        self.assertEqual(cfg.retours, Path("u/studio_playtest/retours.json"))
        self.assertEqual(cfg.outbox, config.VERTIA / "outbox" / "g")

    def test_nom_introuvable_refuse(self):
        with tempfile.TemporaryDirectory() as dossier:
            with self.assertRaises(SystemExit):
                config.analyser(arguments=["--projet", dossier])

    def test_commande_de_lancement(self):
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            cfg = config.Config(jeu="Jeu X", projet=racine, userdata=racine, sortie=racine)
            godot = racine / "godot.exe"
            godot.write_text("", encoding="utf-8")
            self.assertEqual(run_playtest.commande_jeu(cfg, False, godot=godot), [str(godot), "--path", str(racine)])
            cfg.exe.parent.mkdir()
            cfg.exe.write_text("", encoding="utf-8")
            self.assertEqual(run_playtest.commande_jeu(cfg, False, godot=godot), [str(cfg.exe)])
            self.assertEqual(run_playtest.commande_jeu(cfg, True, godot=godot)[0], str(godot))
            self.assertIsNone(run_playtest.commande_jeu(cfg, True, godot=racine / "absent.exe"))


if __name__ == "__main__":
    unittest.main()
