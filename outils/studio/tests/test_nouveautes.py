import pytest

from serveur import creer_app
from stockage import ecrire_json

ENTREES = [
    {"id": "monde", "titre": "Monde des agents", "date": "2026-12-17",
     "chemin": [".side button[data-page=\"orchestrateur\"]", "[data-repere=\"monde\"]"]},
    {"id": "videos", "titre": "Onglet Vidéos", "date": "2026-12-17",
     "chemin": [".side button[data-page=\"videos\"]", "[data-repere=\"videos-page\"]"]},
    {"id": "selecteur", "titre": "Sélecteur d'écran", "date": "2026-12-17",
     "chemin": ["#ecrans"]},
]


def faire_client(racine):
    app = creer_app(registre=racine / "projets.json", donnees=racine / "donnees",
                    commande_chat=["commande_absente"], racine=racine)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client


@pytest.fixture
def studio(tmp_path):
    (tmp_path / "donnees").mkdir()
    (tmp_path / "projets.json").write_text('{"projets": []}', encoding="utf-8")
    ecrire_json(tmp_path / "donnees" / "nouveautes.json", ENTREES)
    return faire_client(tmp_path), tmp_path


def test_registre_absent(tmp_path):
    (tmp_path / "donnees").mkdir()
    (tmp_path / "projets.json").write_text('{"projets": []}', encoding="utf-8")
    client = faire_client(tmp_path)
    reponse = client.get("/api/nouveautes")
    assert reponse.status_code == 200 and reponse.get_json() == []
    assert client.post("/api/nouveautes/vu", json={"id": "monde"}).status_code == 404


def test_registre_illisible(tmp_path):
    (tmp_path / "donnees").mkdir()
    (tmp_path / "projets.json").write_text('{"projets": []}', encoding="utf-8")
    (tmp_path / "donnees" / "nouveautes.json").write_text("{pas du json", encoding="utf-8")
    client = faire_client(tmp_path)
    reponse = client.get("/api/nouveautes")
    assert reponse.status_code == 200 and reponse.get_json() == []


def test_get_ne_renvoie_que_le_non_vu(studio):
    client, _ = studio
    lus = client.get("/api/nouveautes").get_json()
    assert [n["id"] for n in lus] == ["monde", "videos", "selecteur"]
    assert all(isinstance(n["chemin"], list) and n["chemin"] for n in lus)
    assert client.post("/api/nouveautes/vu", json={"id": "videos"}).status_code == 200
    restants = client.get("/api/nouveautes").get_json()
    assert [n["id"] for n in restants] == ["monde", "selecteur"]


def test_marquage_persistant(studio):
    client, racine = studio
    assert client.post("/api/nouveautes/vu", json={"id": "monde"}).status_code == 200
    assert client.post("/api/nouveautes/vu", json={"id": "monde"}).status_code == 200
    assert not list((racine / "donnees").glob("*.tmp"))
    second = faire_client(racine)
    assert [n["id"] for n in second.get("/api/nouveautes").get_json()] == ["videos", "selecteur"]


def test_id_inconnu_refuse(studio):
    client, racine = studio
    assert client.post("/api/nouveautes/vu", json={"id": "inconnu"}).status_code == 404
    assert client.post("/api/nouveautes/vu", json={}).status_code == 400
    assert client.post("/api/nouveautes/vu", data="x").status_code == 400
    assert not (racine / "donnees" / "nouveautes_vues.json").exists()


def test_origine_refusee(studio):
    client, _ = studio
    assert client.post("/api/nouveautes/vu", json={"id": "monde"},
                       headers={"Origin": "http://exemple.test"}).status_code == 403
    assert client.post("/api/nouveautes/vu", json={"id": "monde"},
                       headers={"Host": "exemple.test"}).status_code == 403
    assert client.get("/api/nouveautes", headers={"Host": "exemple.test"}).status_code == 403
    assert client.post("/api/nouveautes/vu", json={"id": "monde"},
                       headers={"Host": "127.0.0.1:4100",
                                "Origin": "http://127.0.0.1:4100"}).status_code == 200


def test_page_charge_le_module(studio):
    client, _ = studio
    page = client.get("/").get_data(as_text=True)
    assert "/web/nouveautes.js" in page
    assert client.get("/web/nouveautes.js").status_code == 200
