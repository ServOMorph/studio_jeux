import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import chat_session
import vitesses
from serveur import creer_app


@pytest.fixture
def client(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    c = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=["commande_absente"],
                  racine=tmp_path).test_client()
    c.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return c


def par_alias(vue):
    return {a["alias"]: a for a in vue["agents"]}


def test_fichier_absent_et_groupes_par_defaut(client, tmp_path):
    vue = client.get("/api/vitesses").get_json()
    assert vue["general"] == "normal"
    assert [g["nom"] for g in vue["groupes"]] == ["Appli", "Jeux", "Recherche", "Délégués"]
    appli = next(g for g in vue["groupes"] if g["id"] == "appli")
    assert appli["agents"] == ["codeur", "testeur", "design", "documentation"]
    assert appli["consigne"] == "herite"
    assert not (tmp_path / "donnees" / "vitesses.json").exists()
    agents = par_alias(vue)
    assert set(agents) == set(vitesses.reglables(tmp_path / "donnees"))
    assert all(a["consigne"] == "normal" and a["origine"] == "general" for a in agents.values())
    assert agents["codeur"]["groupe"] == "appli"
    assert next(g for g in vue["groupes"] if g["id"] == "delegues")["agents"] == ["opencode", "codex"]

    (tmp_path / "donnees").mkdir(parents=True, exist_ok=True)
    (tmp_path / "donnees" / "rythme.json").write_text('{"consigne": "boost"}', encoding="utf-8")
    assert client.get("/api/vitesses").get_json()["general"] == "boost"
    (tmp_path / "donnees" / "vitesses.json").write_text("{abime", encoding="utf-8")
    assert client.get("/api/vitesses").get_json()["general"] == "boost"


def test_heritage_agent_groupe_general_et_stop(client, tmp_path):
    assert client.post("/api/vitesses/general", json={"consigne": "boost"}).status_code == 200
    assert json.loads((tmp_path / "donnees" / "rythme.json").read_text(encoding="utf-8")) == {"consigne": "boost"}
    assert client.post("/api/vitesses/groupes/appli/consigne", json={"consigne": "ralenti"}).status_code == 200
    assert client.post("/api/vitesses/agents/codeur", json={"consigne": "stop"}).status_code == 200
    agents = par_alias(client.get("/api/vitesses").get_json())
    assert (agents["codeur"]["consigne"], agents["codeur"]["origine"]) == ("stop", "agent")
    assert (agents["testeur"]["consigne"], agents["testeur"]["origine"]) == ("ralenti", "groupe")
    assert (agents["orchestrateur"]["consigne"], agents["orchestrateur"]["origine"]) == ("boost", "general")

    assert client.post("/api/vitesses/groupes/appli/consigne", json={"consigne": "herite"}).status_code == 200
    agents = par_alias(client.get("/api/vitesses").get_json())
    assert (agents["testeur"]["consigne"], agents["testeur"]["origine"]) == ("boost", "general")
    assert (agents["codeur"]["consigne"], agents["codeur"]["origine"]) == ("stop", "agent")

    assert client.post("/api/vitesses/general", json={"consigne": "stop"}).status_code == 200
    agents = par_alias(client.get("/api/vitesses").get_json())
    assert all(a["consigne"] == "stop" and a["origine"] == "general" for a in agents.values())

    assert client.post("/api/vitesses/general", json={"consigne": "normal"}).status_code == 200
    assert client.post("/api/vitesses/agents/codeur", json={"consigne": "herite"}).status_code == 200
    agents = par_alias(client.get("/api/vitesses").get_json())
    assert (agents["codeur"]["consigne"], agents["codeur"]["origine"]) == ("normal", "general")
    assert agents["codeur"]["propre"] == "herite"


def test_valeur_refusee_et_origin(client):
    for corps in ({"consigne": "turbo"}, {"consigne": ""}, {"consigne": None}, {}, {"consigne": ["stop"]}):
        assert client.post("/api/vitesses/general", json=corps).status_code == 400
        assert client.post("/api/vitesses/groupes/appli/consigne", json=corps).status_code == 400
        assert client.post("/api/vitesses/agents/codeur", json=corps).status_code == 400
    assert client.post("/api/vitesses/general", json={"consigne": "herite"}).status_code == 400
    assert client.post("/api/vitesses/general", json="boost").status_code == 400
    assert client.post("/api/vitesses/groupes/appli/consigne", json={"consigne": "turbo"}).status_code == 400
    assert client.post("/api/vitesses/agents/inconnu", json={"consigne": "stop"}).status_code == 400
    assert client.post("/api/vitesses/groupes/inconnu/consigne", json={"consigne": "stop"}).status_code == 400
    assert client.post("/api/vitesses/groupes", json={"nom": "   "}).status_code == 400
    assert client.post("/api/vitesses/groupes", json={"nom": "x" * 100}).status_code == 400
    assert client.post("/api/vitesses/agents/codeur/groupe", json={"groupe": "inconnu"}).status_code == 400
    assert client.post("/api/vitesses/agents/inconnu/groupe", json={"groupe": "appli"}).status_code == 400
    assert client.post("/api/vitesses/general", json={"consigne": "boost"}).status_code == 200

    externe = {"Origin": "http://exemple.invalid"}
    assert client.post("/api/vitesses/general", json={"consigne": "stop"}, headers=externe).status_code == 403
    assert client.post("/api/vitesses/groupes", json={"nom": "X"}, headers=externe).status_code == 403
    assert client.get("/api/vitesses", headers=externe).status_code == 403
    assert client.post("/api/vitesses/general", json={"consigne": "stop"},
                       headers={"Host": "exemple.invalid"}).status_code == 403


def test_creation_renommage_suppression_et_deplacement(client):
    reponse = client.post("/api/vitesses/groupes", json={"nom": "Contrôle qualité"})
    assert reponse.status_code == 200
    groupe = reponse.get_json()["groupe"]
    assert groupe["id"] == "controle-qualite" and groupe["nom"] == "Contrôle qualité"
    assert client.post("/api/vitesses/groupes", json={"nom": "Contrôle qualité"}).get_json()["groupe"]["id"] != groupe["id"]

    assert client.post(f"/api/vitesses/agents/codeur/groupe", json={"groupe": groupe["id"]}).status_code == 200
    vue = client.get("/api/vitesses").get_json()
    cible = next(g for g in vue["groupes"] if g["id"] == groupe["id"])
    assert cible["agents"] == ["codeur"]
    assert all("codeur" not in g["agents"] for g in vue["groupes"] if g["id"] != groupe["id"])
    assert client.post(f"/api/vitesses/groupes/{groupe['id']}/agents", json={"agent": "testeur"}).status_code == 200
    cible = next(g for g in client.get("/api/vitesses").get_json()["groupes"] if g["id"] == groupe["id"])
    assert cible["agents"] == ["codeur", "testeur"]

    assert client.post(f"/api/vitesses/groupes/{groupe['id']}/renommer", json={"nom": "Qualité"}).status_code == 200
    assert next(g for g in client.get("/api/vitesses").get_json()["groupes"] if g["id"] == groupe["id"])["nom"] == "Qualité"

    assert client.post("/api/vitesses/general", json={"consigne": "boost"}).status_code == 200
    assert client.post(f"/api/vitesses/groupes/{groupe['id']}/consigne", json={"consigne": "stop"}).status_code == 200
    assert par_alias(client.get("/api/vitesses").get_json())["codeur"]["consigne"] == "stop"

    assert client.post(f"/api/vitesses/groupes/{groupe['id']}/supprimer").status_code == 200
    vue = client.get("/api/vitesses").get_json()
    assert all(g["id"] != groupe["id"] for g in vue["groupes"])
    assert par_alias(vue)["codeur"]["consigne"] == "boost"
    assert client.post(f"/api/vitesses/groupes/{groupe['id']}/supprimer").status_code == 400

    assert client.post("/api/vitesses/agents/codeur/groupe", json={"groupe": None}).status_code == 200
    assert par_alias(client.get("/api/vitesses").get_json())["codeur"]["groupe"] is None


def test_commande_vitesse(tmp_path, capsys):
    donnees = tmp_path / "donnees"
    donnees.mkdir()
    assert vitesses.lire_vitesse(donnees, "codeur") == "normal"
    vitesses.regler_general(donnees, "ralenti")
    vitesses.regler_groupe(donnees, "appli", "boost")
    vitesses.regler_agent(donnees, "codeur", "stop")
    assert chat_session.main(["vitesse", "codeur"], donnees) == 0
    assert capsys.readouterr().out.strip() == "stop"
    assert chat_session.main(["vitesse", "testeur"], donnees) == 0
    assert capsys.readouterr().out.strip() == "boost"
    assert chat_session.main(["vitesse", "orchestrateur"], donnees) == 0
    assert capsys.readouterr().out.strip() == "ralenti"
    assert chat_session.main(["vitesse", "inconnu"], donnees) == 0
    assert capsys.readouterr().out.strip() == "ralenti"
    vitesses.regler_general(donnees, "stop")
    assert chat_session.main(["vitesse", "codeur"], donnees) == 0
    assert capsys.readouterr().out.strip() == "stop"
    assert Path(donnees / "vitesses.json").is_file()


def quotas_repere(jauge=28, remise="17/12 21:00", perime=False):
    return {
        "services": [{"nom": "claude", "niveau": "OK", "mesures": {
            "5h": {"pourcent": jauge, "remise_a_zero": remise}}}],
        "releve": None,
        "ageSecondes": 60,
        "perime": perime,
    }


def test_rythme_repere_cinq_cas():
    assert vitesses.rythme_repere(None, 50) == "ralenti"
    assert vitesses.rythme_repere(50, None) == "ralenti"
    assert vitesses.rythme_repere(60, 50) == "stop"
    assert vitesses.rythme_repere(50, 50) == "ralenti"
    assert vitesses.rythme_repere(52, 50) == "ralenti"
    assert vitesses.rythme_repere(48, 50) == "ralenti"
    assert vitesses.rythme_repere(45, 50) == "normal"
    assert vitesses.rythme_repere(40, 50) == "normal"
    assert vitesses.rythme_repere(39, 50) == "boost"


def test_repere_5h_trois_formats_et_illisible():
    paris = timezone(timedelta(hours=1))
    assert vitesses.repere_5h("Dec 17, 9pm (Europe/Paris)",
                              datetime(2026, 12, 17, 17, 30, tzinfo=paris)) == 30
    assert vitesses.repere_5h("17/12 21:15", datetime(2026, 12, 17, 17, 30)) == 25
    assert vitesses.repere_5h("2026-12-17T21:00:00+01:00",
                              datetime(2026, 12, 17, 17, 30, tzinfo=paris)) == 30
    assert vitesses.repere_5h("bientôt", datetime(2026, 12, 17, 17, 30)) is None
    assert vitesses.repere_5h(None, datetime(2026, 12, 17, 17, 30)) is None
    assert vitesses.repere_5h("31/02 21:15", datetime(2026, 12, 17, 17, 30)) is None


def test_consigne_repere_heritee_et_route(client, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(vitesses, "lire_quotas", lambda *a, **k: quotas_repere(28))
    monkeypatch.setattr(vitesses, "_maintenant", lambda: datetime(2026, 12, 17, 17, 30))
    assert client.post("/api/vitesses/general", json={"consigne": "repere"}).status_code == 200
    assert client.post("/api/vitesses/groupes/appli/consigne", json={"consigne": "repere"}).status_code == 200
    assert client.post("/api/vitesses/agents/codeur", json={"consigne": "repere"}).status_code == 200

    vue = client.get("/api/vitesses").get_json()
    assert vue["general"] == "repere"
    assert vue["repere5h"] == {"jauge": 28, "repere": 30.0, "ecart": -2.0, "rythme": "ralenti", "frais": True}
    agents = par_alias(vue)
    assert (agents["codeur"]["consigne"], agents["codeur"]["origine"]) == ("ralenti", "agent")
    assert agents["codeur"]["propre"] == "repere"
    assert (agents["testeur"]["consigne"], agents["testeur"]["origine"]) == ("ralenti", "groupe")
    assert (agents["orchestrateur"]["consigne"], agents["orchestrateur"]["origine"]) == ("ralenti", "general")

    donnees = tmp_path / "donnees"
    assert chat_session.main(["vitesse", "codeur"], donnees) == 0
    assert capsys.readouterr().out.strip() == "ralenti"

    assert client.post("/api/vitesses/general", json={"consigne": "stop"}).status_code == 200
    agents = par_alias(client.get("/api/vitesses").get_json())
    assert all(a["consigne"] == "stop" and a["origine"] == "general" for a in agents.values())


def test_repere5h_perime_ou_absent(client, monkeypatch):
    monkeypatch.setattr(vitesses, "lire_quotas", lambda *a, **k: quotas_repere(10, perime=True))
    monkeypatch.setattr(vitesses, "_maintenant", lambda: datetime(2026, 12, 17, 17, 30))
    info = client.get("/api/vitesses").get_json()["repere5h"]
    assert info["jauge"] == 10 and info["repere"] == 30.0 and info["rythme"] == "ralenti"
    assert info["frais"] is False

    monkeypatch.setattr(vitesses, "lire_quotas", lambda *a, **k: {"services": [], "perime": False})
    info = client.get("/api/vitesses").get_json()["repere5h"]
    assert info == {"jauge": None, "repere": None, "ecart": None, "rythme": "ralenti", "frais": True}
