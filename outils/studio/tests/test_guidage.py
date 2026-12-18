import json

import pytest

from serveur import creer_app
from test_studio import faux_projet


@pytest.fixture
def client(tmp_path):
    racine = tmp_path / "projet"
    racine.mkdir()
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [faux_projet(racine)]}), encoding="utf-8")
    return creer_app(registre, tmp_path / "sorties", donnees=tmp_path / "donnees").test_client()


def test_liste_sans_verdict(client):
    controles = client.get("/api/projets/faux/guidage").get_json()
    assert [c["titre"] for c in controles] == ["Jeu A", "Jeu B"]
    assert controles[0]["texte"] == "voir"
    assert all(c["verdict"] == "" for c in controles)


def test_verdict_enregistre_et_relu(client, tmp_path):
    assert client.post("/api/projets/faux/guidage", json={"titre": "Jeu A", "verdict": "ok"}).status_code == 200
    reponse = client.post("/api/projets/faux/guidage",
                          json={"titre": "Jeu B", "verdict": "bloque", "note": " le son manque "})
    assert reponse.status_code == 200
    controles = client.get("/api/projets/faux/guidage").get_json()
    assert [c["verdict"] for c in controles] == ["ok", "bloque"]
    assert controles[1]["note"] == "le son manque"
    assert controles[1]["date"]
    fichier = json.loads((tmp_path / "donnees" / "guidage_tests.json").read_text(encoding="utf-8"))
    assert set(fichier["faux"]) == {"Jeu A", "Jeu B"}


def test_verdict_d_une_section_retiree_oublie(client, tmp_path):
    client.post("/api/projets/faux/guidage", json={"titre": "Jeu A", "verdict": "ok"})
    (tmp_path / "projet" / "tests_manuels.md").write_text("# T\n## Jeu B\nentendre\n", encoding="utf-8")
    client.post("/api/projets/faux/guidage", json={"titre": "Jeu B", "verdict": "passe"})
    fichier = json.loads((tmp_path / "donnees" / "guidage_tests.json").read_text(encoding="utf-8"))
    assert set(fichier["faux"]) == {"Jeu B"}
    assert [c["titre"] for c in client.get("/api/projets/faux/guidage").get_json()] == ["Jeu B"]


@pytest.mark.parametrize("envoye, code", [
    ({"titre": "Jeu A", "verdict": "parfait"}, 400),
    ({"titre": "Jeu A", "verdict": "bloque"}, 400),
    ({"titre": "Jeu A", "verdict": "bloque", "note": "   "}, 400),
    ({"titre": "Jeu A", "verdict": "ok", "note": "x" * 2001}, 400),
    ({"titre": 3, "verdict": "ok"}, 400),
    ({"titre": "Absent", "verdict": "ok"}, 404),
    ([], 400),
])
def test_refus_sans_ecriture(client, tmp_path, envoye, code):
    assert client.post("/api/projets/faux/guidage", json=envoye).status_code == code
    assert not (tmp_path / "donnees" / "guidage_tests.json").exists()


def test_projet_inconnu(client):
    assert client.get("/api/projets/absent/guidage").status_code == 404
    assert client.post("/api/projets/absent/guidage", json={"titre": "Jeu A", "verdict": "ok"}).status_code == 404


def test_fichier_illisible_non_ecrase(client, tmp_path):
    chemin = tmp_path / "donnees" / "guidage_tests.json"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("{casse", encoding="utf-8")
    assert client.get("/api/projets/faux/guidage").status_code == 409
    assert client.post("/api/projets/faux/guidage", json={"titre": "Jeu A", "verdict": "ok"}).status_code == 409
    assert chemin.read_text(encoding="utf-8") == "{casse"


@pytest.fixture
def client_racine(tmp_path):
    racine = tmp_path / "racine"
    jeu = racine / "jeux" / "a"
    jeu.mkdir(parents=True)
    (racine / "tests_manuels.md").write_text(
        "# T\n## Jeu A : saut\nsauter\n## Appli : radio\necouter\n## Autre\nvoir\n", encoding="utf-8")
    projet = {"id": "a", "nom": "A", "dossier": str(jeu),
              "etat": {"tests_manuels": "../../tests_manuels.md", "filtre_tests_manuels": "Jeu A"}}
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [projet]}), encoding="utf-8")
    return creer_app(registre, tmp_path / "sorties", donnees=tmp_path / "donnees", racine=racine).test_client()


def test_hors_jeux_reprend_les_sections_sans_projet(client_racine):
    assert [c["titre"] for c in client_racine.get("/api/projets/a/guidage").get_json()] == ["Jeu A : saut"]
    hors = client_racine.get("/api/projets/c_studio/guidage").get_json()
    assert [c["titre"] for c in hors] == ["Appli : radio", "Autre"]
    assert client_racine.post("/api/projets/c_studio/guidage",
                              json={"titre": "Appli : radio", "verdict": "ok"}).status_code == 200
    assert client_racine.post("/api/projets/c_studio/guidage",
                              json={"titre": "Jeu A : saut", "verdict": "ok"}).status_code == 404
    assert client_racine.get("/api/projets/c_studio/guidage").get_json()[0]["verdict"] == "ok"


def test_hors_jeux_vide_sans_fichier(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": []}), encoding="utf-8")
    client = creer_app(registre, tmp_path / "sorties", donnees=tmp_path / "donnees",
                       racine=tmp_path / "absent").test_client()
    assert client.get("/api/projets/c_studio/guidage").get_json() == []
