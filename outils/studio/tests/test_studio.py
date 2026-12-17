import json
import time

import pytest

from etat import etat_projet
from serveur import ICI, charger_registre, creer_app


def faux_projet(racine):
    (racine / "_contexte").mkdir()
    (racine / "_contexte" / "signals.md").write_text(
        "# Signals\n## Actions ouvertes\n- [P1] premiere\n  - ref: detail\n- [P2] seconde\n## Autre\n- ignoree\n",
        encoding="utf-8")
    (racine / "roadmap.md").write_text("## En cours\n- non\n## À faire\n- [ ] une tache\n", encoding="utf-8")
    (racine / "tests_manuels.md").write_text("# T\n## Jeu A\nvoir\n## Jeu B\nentendre\n", encoding="utf-8")
    return {"id": "faux", "nom": "Faux", "dossier": str(racine), "etat": {
        "signals": "_contexte/signals.md", "roadmaps": ["roadmap_dynamique.md", "roadmap.md"],
        "tests_manuels": "tests_manuels.md"}}


@pytest.fixture
def client(tmp_path):
    projet = faux_projet(tmp_path)
    projet["lancer"] = ["python", "-c", "print('bonjour é')"]
    projet["tester"] = ["python", "-c", "import time; time.sleep(1); raise SystemExit(3)"]
    vide = {"id": "vide", "nom": "Vide", "dossier": str(tmp_path / "absent"), "lancer": [], "tester": []}
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [projet, vide]}), encoding="utf-8")
    return creer_app(registre, tmp_path / "sorties").test_client()


def attendre(client, tache):
    for _ in range(100):
        etat = client.get(f"/api/taches/{tache}").get_json()
        if etat["etat"] == "terminee":
            return etat
        time.sleep(0.1)
    pytest.fail("tache non terminee")


def test_registre():
    projets = charger_registre(ICI / "projets.json")
    assert len(projets) == 8
    assert projets["nuit_cendree"]["lancer"] == ["python", "run.py"]
    assert projets["nuit_cendree"]["tester"] == ["python", "check.py"]
    for p in projets.values():
        assert isinstance(p["lancer"], list) and isinstance(p["tester"], list)


def test_lecture_etat(tmp_path):
    etat = etat_projet(faux_projet(tmp_path))
    assert etat["actions"] == ["[P1] premiere", "[P2] seconde"]
    assert etat["a_faire"] == ["[ ] une tache"]
    assert [s["titre"] for s in etat["tests_manuels"]] == ["Jeu A", "Jeu B"]


def test_filtre_et_fichiers_absents(tmp_path):
    projet = faux_projet(tmp_path)
    projet["etat"]["filtre_tests_manuels"] = "jeu b"
    assert [s["titre"] for s in etat_projet(projet)["tests_manuels"]] == ["Jeu B"]
    etat = etat_projet({"dossier": str(tmp_path / "absent")})
    assert etat == {"dossier_present": False, "dernier_commit": "", "actions": [], "a_faire": [], "tests_manuels": []}


def test_cycle_lancer(client):
    reponse = client.post("/api/projets/faux/lancer", json={"commande": ["ignoree"]})
    assert reponse.status_code == 202
    etat = attendre(client, reponse.get_json()["tache"])
    assert etat["code_retour"] == 0
    assert "bonjour é" in etat["sortie"]


def test_une_seule_tache_de_test(client):
    premiere = client.post("/api/projets/faux/tester")
    assert client.post("/api/projets/faux/tester").status_code == 409
    assert attendre(client, premiere.get_json()["tache"])["code_retour"] == 3


def test_identifiants_inconnus(client):
    assert client.get("/api/projets/inconnu").status_code == 404
    assert client.post("/api/projets/inconnu/lancer").status_code == 404
    assert client.post("/api/projets/faux/supprimer").status_code in (404, 405)
    assert client.get("/api/taches/inconnue").status_code == 404
    assert client.post("/api/projets/vide/lancer").status_code == 409


def test_requetes_externes_refusees(client):
    assert client.get("/api/projets", headers={"Host": "exemple.com"}).status_code == 403
    assert client.post("/api/projets/faux/lancer", headers={"Origin": "http://exemple.com"}).status_code == 403
    assert client.post("/api/projets/faux/lancer", headers={"Origin": "http://localhost"}).status_code == 202


def test_interface(client):
    for chemin in ("/", "/web/app.js", "/web/style.css", "/img/clairiere.png"):
        reponse = client.get(chemin)
        assert reponse.status_code == 200
        reponse.close()
