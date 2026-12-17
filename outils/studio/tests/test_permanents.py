from datetime import datetime

import pytest

import permanents
from serveur import creer_app
from stockage import ecrire_json


def fiche(identifiant, actif=True, consigne="CONSIGNE_SECRETE"):
    return {"id": identifiant, "nom": identifiant.upper(), "role": f"Rôle de {identifiant}",
            "dossier": f"D:/projets/{identifiant}", "modele": "sonnet",
            "consigne": consigne, "actif": actif}


def preparer(tmp_path, agents):
    racine = tmp_path / "racine"
    donnees = tmp_path / "donnees"
    (racine / "_docs").mkdir(parents=True)
    ecrire_json(racine / "_docs" / "agents_permanents.json", {"agents": agents})
    return racine, donnees


@pytest.fixture
def studio(tmp_path):
    agents = [fiche("codeur"), fiche("recherche"), fiche("testeur", actif=False)]
    racine, donnees = preparer(tmp_path, agents)
    ecrire_json(donnees / "activite.json", {
        "codeur": {"tache": "Tranche 28", "etat": "en cours", "depuis": "2026-12-17 18:00"},
        "testeur": {"tache": "Contrôle", "etat": "en cours", "depuis": "2026-12-17 17:00"},
    })
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    app = creer_app(registre=registre, donnees=donnees, commande_chat=["commande_absente"], racine=racine)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client, racine, donnees


def par_id(vue):
    return {a["id"]: a for a in vue["agents"]}


def test_liste_etats_et_champs(studio):
    client, _, _ = studio
    vue = client.get("/api/permanents").get_json()
    assert vue["message"] is None
    agents = par_id(vue)
    assert set(agents) == {"codeur", "recherche", "testeur"}
    codeur = agents["codeur"]
    assert (codeur["etat"], codeur["depuis"], codeur["tache"]) == ("travaille", "2026-12-17 18:00", "Tranche 28")
    assert codeur["actif"] is True and codeur["modele"] == "sonnet"
    assert codeur["dossier"] == "D:/projets/codeur"
    assert agents["recherche"]["etat"] == "inconnu"
    assert agents["recherche"]["depuis"] is None and agents["recherche"]["tache"] is None
    assert agents["testeur"]["etat"] == "en réserve"
    assert all(a["vitesse"] == "normal" for a in agents.values())


def test_consigne_jamais_renvoyee(studio):
    client, _, _ = studio
    assert "CONSIGNE_SECRETE" not in client.get("/api/permanents").get_data(as_text=True)
    for agent in client.get("/api/permanents").get_json()["agents"]:
        assert "consigne" not in agent


def test_registre_absent(studio):
    client, racine, _ = studio
    (racine / "_docs" / "agents_permanents.json").unlink()
    vue = client.get("/api/permanents").get_json()
    assert vue["agents"] == []
    assert vue["message"]


@pytest.mark.parametrize("contenu", ["{abime", "[]", '{"agents": "x"}', '{"agents": [1, null, {"nom": "sans id"}]}'])
def test_registre_invalide(studio, contenu):
    client, racine, _ = studio
    (racine / "_docs" / "agents_permanents.json").write_text(contenu, encoding="utf-8")
    vue = client.get("/api/permanents").get_json()
    assert vue["agents"] == []
    if contenu == '{"agents": [1, null, {"nom": "sans id"}]}':
        assert vue["message"] is None
    else:
        assert vue["message"]


@pytest.mark.parametrize("declare,attendu", [
    ("en cours", "travaille"), ("en attente", "attend"), ("terminé", "attend"), ("bizarre", "inconnu")])
def test_etat_repris_de_l_activite(tmp_path, declare, attendu):
    racine, donnees = preparer(tmp_path, [fiche("veille")])
    ecrire_json(donnees / "activite.json", {"veille": {"tache": "x", "etat": declare, "depuis": "2026-12-17 18:00"}})
    vue = permanents.liste(racine, donnees, maintenant=datetime(2026, 12, 17, 18, 5))
    assert vue["agents"][0]["etat"] == attendu


def test_signal_ne_repond_pas(tmp_path):
    racine, donnees = preparer(tmp_path, [fiche("veille"), fiche("repos", actif=False)])
    premier = par_id(permanents.liste(racine, donnees, maintenant=datetime(2026, 12, 17, 18, 0)))
    assert premier["veille"]["signal"] is None
    assert premier["repos"]["signal"] is None
    second = par_id(permanents.liste(racine, donnees, maintenant=datetime(2026, 12, 17, 18, 11)))
    assert second["veille"]["signal"] == "ne répond pas"
    assert second["repos"]["signal"] is None
    ecrire_json(donnees / "activite.json",
                {"veille": {"tache": "reprise", "etat": "en cours", "depuis": "2026-12-17 18:12"}})
    troisieme = par_id(permanents.liste(racine, donnees, maintenant=datetime(2026, 12, 17, 18, 13)))
    assert troisieme["veille"]["signal"] is None
    assert troisieme["veille"]["etat"] == "travaille"
