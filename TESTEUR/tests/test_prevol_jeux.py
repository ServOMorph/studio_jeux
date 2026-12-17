import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prevol_jeux


def projet(dossier, lancer, identifiant="jeu_test", note="", image=""):
    return {"id": identifiant, "nom": "Jeu Test", "dossier": str(dossier), "moteur": "Python",
            "lancer": lancer, "tester": [], "image": image, "note": note}


def test_jeu_pret(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    (dossier / "run.py").write_text("print('ok')\n", encoding="utf-8")
    resultat = prevol_jeux.verifier_projet(projet(dossier, [sys.executable, "run.py"]))
    assert resultat["statut"] == "prêt"
    assert resultat["detail"] == ""


def test_dossier_absent(tmp_path):
    resultat = prevol_jeux.verifier_projet(projet(tmp_path / "absent", [sys.executable, "run.py"]))
    assert resultat["statut"] == "en défaut"
    assert "dossier absent" in resultat["detail"]


def test_script_absent(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    resultat = prevol_jeux.verifier_projet(projet(dossier, [sys.executable, "run.py"]))
    assert resultat["statut"] == "en défaut"
    assert "fichier absent" in resultat["detail"]


def test_commande_vide(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    resultat = prevol_jeux.verifier_projet(projet(dossier, [], note="Désactivé volontairement"))
    assert resultat["statut"] == "non lançable (voulu)"
    assert "Désactivé volontairement" in resultat["detail"]


def test_executable_introuvable(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    (dossier / "main.py").write_text("print('ok')\n", encoding="utf-8")
    resultat = prevol_jeux.verifier_projet(projet(dossier, ["executable_inexistant_xyz_123", "main.py"]))
    assert resultat["statut"] == "en défaut"
    assert "exécutable introuvable" in resultat["detail"]


def test_path_sans_project_godot(tmp_path):
    dossier = tmp_path / "jeu"
    (dossier / "game").mkdir(parents=True)
    executable = tmp_path / "godot.exe"
    executable.write_bytes(b"")
    resultat = prevol_jeux.verifier_projet(projet(dossier, [str(executable), "--path", "game"]))
    assert resultat["statut"] == "en défaut"
    assert "project.godot absent" in resultat["detail"]
    (dossier / "game" / "project.godot").write_text("config_version=5\n", encoding="utf-8")
    resultat = prevol_jeux.verifier_projet(projet(dossier, [str(executable), "--path", "game"]))
    assert resultat["statut"] == "prêt"


def test_erreur_syntaxe_script(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    (dossier / "run.py").write_text("def casse(:\n", encoding="utf-8")
    resultat = prevol_jeux.verifier_projet(projet(dossier, [sys.executable, "run.py"]))
    assert resultat["statut"] == "en défaut"
    assert "erreur de syntaxe" in resultat["detail"]


def test_image_absente_et_presente(tmp_path):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    (dossier / "run.py").write_text("print('ok')\n", encoding="utf-8")
    web = tmp_path / "web"
    web.mkdir()
    resultat = prevol_jeux.verifier_projet(projet(dossier, [sys.executable, "run.py"], image="carte.jpg"), web=web)
    assert resultat["statut"] == "en défaut"
    assert "image absente" in resultat["detail"]
    (web / "img").mkdir()
    (web / "img" / "carte.jpg").write_bytes(b"x")
    resultat = prevol_jeux.verifier_projet(projet(dossier, [sys.executable, "run.py"], image="carte.jpg"), web=web)
    assert resultat["statut"] == "prêt"


def test_code_sortie_et_rapport(tmp_path, monkeypatch):
    dossier = tmp_path / "jeu"
    dossier.mkdir()
    (dossier / "run.py").write_text("print('ok')\n", encoding="utf-8")
    registre = {"projets": [
        projet(dossier, [sys.executable, "run.py"], identifiant="nuit_cendree"),
        projet(dossier, [sys.executable, "run.py"], identifiant="autre"),
        projet(dossier, ["executable_inexistant_xyz_123", "run.py"], identifiant="autre_defaut"),
    ]}
    fichier = tmp_path / "projets.json"
    fichier.write_text(json.dumps(registre), encoding="utf-8")
    prevol = tmp_path / "prevol"
    monkeypatch.setattr(prevol_jeux, "PREVOL", prevol)
    assert prevol_jeux.main(["--projets", str(fichier)]) == 0
    assert (prevol / "dernier.md").is_file()

    registre["projets"][0]["lancer"] = [sys.executable, "absent.py"]
    fichier.write_text(json.dumps(registre), encoding="utf-8")
    assert prevol_jeux.main(["--projets", str(fichier)]) == 1


def test_fichier_reel():
    if not prevol_jeux.PROJETS.is_file():
        pytest.skip("fichier de projets reel absent")
    code = prevol_jeux.main([])
    assert code in (0, 1)
    rapport = prevol_jeux.PREVOL / "dernier.md"
    assert rapport.is_file()
    assert "# Contrôle de pré-vol des jeux" in rapport.read_text(encoding="utf-8")
