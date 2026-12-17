import pytest

import monde
from serveur import creer_app
from stockage import ecrire_json

ROADMAP = ("# Roadmap\n\n## Boîte d'entrée\nFormat.\n\n- (aucune)\n\n- ancienne · à trier\n\n"
           "## En cours\n- **Appli** en cours.\n\n## Terminé\n- fini\n")


@pytest.fixture
def studio(tmp_path, monkeypatch):
    monkeypatch.setattr(monde, "ETAT_VIBEOBS", tmp_path / "agents_monde_absent.json")
    zones = "| Alias | Dossier |\n|---|---|\n| studio_jeux | . |\n| codeur | CODEUR |\n| design | DESIGN |\n| fantome | ABSENT |\n"
    for dossier in (".claude", "CODEUR/_contexte", "DESIGN", "_contexte"):
        (tmp_path / dossier).mkdir(parents=True)
    ecrire = lambda chemin, texte: (tmp_path / chemin).write_bytes(texte.encode("utf-8"))
    ecrire(".claude/zones.md", zones)
    ecrire("CODEUR/agent_role.md", "## Rôle\nCode.\n\n## Méta\n- Zone parente : studio_jeux\n")
    ecrire("DESIGN/agent_role.md", "## Rôle\nDessine.\n")
    ecrire("roadmap_dynamique.md", ROADMAP)
    ecrire("_contexte/journal_session.md", "2026-12-17 10:00 | action | CODEUR lancé\n2026-12-17 10:05 | action | autre\n")
    ecrire("CODEUR/_contexte/journal_session.md", "2026-12-17 11:00 | fichier | propre\n")
    ecrire("projets.json", '{"projets": []}')
    ecrire_json(tmp_path / "donnees" / "activite.json", {
        "codeur": {"tache": "Tranche 16", "etat": "en cours", "depuis": "2026-12-17 15:00"},
        "codeur/tests": {"tache": "pytest", "etat": "terminé", "depuis": "2026-12-17 15:01"},
        "scout": {"tache": "cherche", "etat": "bizarre"},
    })
    app = creer_app(registre=tmp_path / "projets.json", donnees=tmp_path / "donnees",
                    commande_chat=["commande_absente"], racine=tmp_path)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client, tmp_path


def agents(client):
    return {a["id"]: a for a in client.get("/api/monde").get_json()["agents"]}


def envoyer(client, agent="codeur", texte="Corriger le duel", **options):
    return client.post("/api/monde/travail", json={"agent": agent, "texte": texte}, **options)


def test_repertoire(studio):
    client, _ = studio
    lus = agents(client)
    assert set(lus) == {"studio_jeux", "orchestrateur", "codeur", "design", "claude_rapide", "codeur/tests", "scout", "vibeobs"}
    assert lus["codeur"]["etat"] == "travaille" and lus["codeur"]["parent"] == "studio_jeux"
    assert lus["codeur"]["role"] == "Code." and lus["codeur"]["equipe_pilote"]
    assert lus["design"]["etat"] == "inconnu" and lus["design"]["tache"] == ""
    assert lus["studio_jeux"]["etat"] == "inconnu" and lus["studio_jeux"]["parent"] is None
    assert lus["orchestrateur"]["nom"] == "PILOTE" and lus["orchestrateur"]["etat"] == "travaille"
    assert lus["claude_rapide"]["etat"] == "attend"
    assert (lus["codeur/tests"]["parent"], lus["codeur/tests"]["nom"], lus["codeur/tests"]["etat"]) == ("codeur", "tests", "attend")
    assert lus["scout"]["parent"] == "orchestrateur" and lus["scout"]["etat"] == "inconnu"
    assert [x["texte"] for x in lus["codeur"]["journal"]] == ["propre", "CODEUR lancé"]
    assert lus["design"]["journal"] == []


@pytest.mark.parametrize("fin", ["\n", "\r\n"])
def test_insertion_dans_la_boite_seulement(studio, fin):
    client, racine = studio
    roadmap = racine / "roadmap_dynamique.md"
    avant = "﻿" + ROADMAP.replace("\n", fin)
    roadmap.write_bytes(avant.encode("utf-8"))
    reponse = envoyer(client, texte="  Corriger\nle duel  ")
    assert reponse.status_code == 201
    ligne = reponse.get_json()["ligne"]
    assert ligne.startswith("- ") and ligne.endswith("· moi (monde, agent CODEUR) · Corriger le duel · à trier")
    repere = "- ancienne · à trier" + fin
    assert roadmap.read_bytes() == avant.replace(repere, repere + ligne + fin).encode("utf-8")
    assert not list(racine.glob("*.tmp"))


def test_section_en_fin_de_fichier():
    assert monde.inserer("## Boîte d’entrée\n- a", "- b") == "## Boîte d’entrée\n- a\n- b\n"


@pytest.mark.parametrize("texte", ["# Roadmap\n## En cours\n- x\n", None])
def test_section_introuvable_sans_ecriture(studio, texte):
    client, racine = studio
    roadmap = racine / "roadmap_dynamique.md"
    roadmap.unlink() if texte is None else roadmap.write_text(texte, encoding="utf-8")
    avant = None if texte is None else roadmap.read_bytes()
    reponse = envoyer(client)
    assert reponse.status_code == 409 and "introuvable" in reponse.get_json()["erreur"]
    assert (roadmap.read_bytes() if roadmap.exists() else None) == avant


def test_ecriture_concurrente_relue(studio, monkeypatch):
    _, racine = studio
    roadmap = racine / "roadmap_dynamique.md"
    inserer, appels = monde.inserer, []

    def gener(texte, ligne):
        if not appels:
            roadmap.write_text(ROADMAP + "- ajout d'une autre session\n", encoding="utf-8")
        appels.append(1)
        return inserer(texte, ligne)

    monkeypatch.setattr(monde, "inserer", gener)
    monde.mettre_en_file(roadmap, "CODEUR", "travail")
    final = roadmap.read_text(encoding="utf-8")
    assert len(appels) == 2 and "autre session" in final and "travail · à trier" in final


def test_refus(studio):
    client, racine = studio
    avant = (racine / "roadmap_dynamique.md").read_bytes()
    assert envoyer(client, texte="x" * 301).status_code == 400
    assert envoyer(client, texte="  \n ").status_code == 400
    assert envoyer(client, agent="inconnu").status_code == 404
    assert envoyer(client, texte=3).status_code == 400
    assert envoyer(client, headers={"Origin": "http://exemple.test"}).status_code == 403
    assert envoyer(client, headers={"Host": "exemple.test"}).status_code == 403
    assert client.get("/api/monde", headers={"Host": "exemple.test"}).status_code == 403
    assert (racine / "roadmap_dynamique.md").read_bytes() == avant
    assert envoyer(client, texte="x" * 300).status_code == 201


def test_page(studio):
    client, _ = studio
    page = client.get("/").get_data(as_text=True)
    assert "/web/monde.js" in page and "/web/monde.css" in page
    for nom in ("monde.js", "monde.css"):
        assert client.get(f"/web/{nom}").status_code == 200


def test_vibeobs_present_dans_le_monde(studio):
    client, racine = studio
    vibeobs = agents(client)["vibeobs"]
    assert vibeobs["nom"] == "VibeObs" and vibeobs["parent"] == "studio_jeux" and vibeobs["genre"] == "zone"
    assert vibeobs["etat"] == "inconnu" and "épicier" in vibeobs["role"]
    ecrire_json(racine / "donnees" / "activite.json", {"vibeobs": {"tache": "Patchs", "etat": "en cours"}})
    assert agents(client)["vibeobs"]["etat"] == "travaille"


def test_agents_de_vibeobs_lus_dans_son_fichier(tmp_path):
    import json
    from datetime import datetime
    etat = tmp_path / "agents_monde.json"
    etat.write_text(json.dumps({"maj": "2026-12-17T20:25:00", "agents": [
        {"id": "vibeobs", "nom": "VibeObs", "parent": None, "etat": "en cours", "tache": "Kit"},
        {"id": "epicier", "nom": "Épicier VibeObs", "parent": "vibeobs", "role": "Teste", "etat": "en attente"},
        {"id": "aide", "parent": "epicier", "etat": "termine"}, "invalide"]}), encoding="utf-8")
    frais = monde.agents_vibeobs(None, etat, datetime(2026, 12, 17, 20, 28))
    assert [a["id"] for a in frais] == ["vibeobs", "vibeobs/epicier", "vibeobs/aide"]
    assert frais[0]["etat"] == "travaille" and frais[0]["pont"] == "Com SV" and frais[0]["parent"] == "studio_jeux"
    assert frais[1]["parent"] == "vibeobs" and frais[1]["etat"] == "attend" and frais[1]["genre"] == "sous-agent"
    assert frais[2]["parent"] == "vibeobs/epicier"
    vieux = monde.agents_vibeobs(None, etat, datetime(2026, 12, 17, 20, 40))
    assert [a["etat"] for a in vieux] == ["inconnu"] * 3
    etat.write_text("{", encoding="utf-8")
    assert [a["id"] for a in monde.agents_vibeobs({"etat": "en cours"}, etat)] == ["vibeobs"]
