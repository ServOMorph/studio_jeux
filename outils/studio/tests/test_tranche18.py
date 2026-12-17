import json
import sys
import time
from pathlib import Path

import pytest

import captures
import chat_session
import rd
from serveur import creer_app

FAUX = [sys.executable, str(Path(__file__).with_name("faux_claude.py"))]
ECRAN = {"id": "tests", "titre": "Tests"}
ROADMAP = ("# Roadmap\r\n\r\n## Boîte d'entrée\r\nFormat : date · origine.\r\n\r\n- ancienne\r\n\r\n"
           "## En cours\r\n- tâche\r\n")


@pytest.fixture
def studio(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    roadmap = tmp_path / "roadmap_dynamique.md"
    roadmap.write_bytes(ROADMAP.encode("utf-8"))
    app = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=FAUX, racine=tmp_path)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client, roadmap, tmp_path / "donnees"


def envoyer(client, texte):
    identifiant = client.post("/api/chat", json={"message": texte, "ecran": ECRAN}).get_json()["id"]
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["etat"] != "en_cours":
            return reponse
        time.sleep(0.1)
    pytest.fail("pas de reponse")


def test_file_rd_ordonnee_et_persistante(studio):
    client, _, donnees = studio
    file = rd.FileRD(donnees)
    for entree in (
        {"id": "recente", "date": "2026-12-17T10:00:00"},
        {"id": "ancienne", "date": "2026-12-16T10:00:00"},
        {"id": "echeance_loin", "date": "2026-12-17T11:00:00", "echeance": "2026-12-20T10:00:00"},
        {"id": "echeance_proche", "date": "2026-12-17T12:00:00", "echeance": "2026-12-18T10:00:00"},
        {"id": "dep_ok", "date": "2026-12-15T10:00:00", "dependances": ["base_ok"]},
        {"id": "base_ok", "date": "2026-12-14T10:00:00", "etat": "termine"},
        {"id": "dep_bloquee", "date": "2026-12-10T10:00:00", "dependances": ["base_attente"]},
        {"id": "base_attente", "date": "2026-12-13T10:00:00"},
        {"id": "urgente", "date": "2026-12-17T13:00:00", "priorite": "urgent", "echeance": "2026-12-30T10:00:00"},
    ):
        file.ajouter(entree)
    attendu = ["urgente", "echeance_proche", "echeance_loin", "base_attente", "base_ok", "dep_ok",
               "ancienne", "recente", "dep_bloquee"]
    assert [e["id"] for e in client.get("/api/rd").get_json()] == attendu
    assert [e["id"] for e in json.loads((donnees / "rd.json").read_text(encoding="utf-8"))] == attendu
    assert client.post("/api/rd/base_attente/etat", json={"etat": "Terminé"}).get_json()["etat"] == "termine"
    assert [e["id"] for e in client.get("/api/rd").get_json()] == [
        "urgente", "echeance_proche", "echeance_loin", "dep_bloquee", "base_attente", "base_ok", "dep_ok",
        "ancienne", "recente"]
    assert client.post("/api/rd/base_attente/etat", json={"etat": "!!!"}).status_code == 400
    assert client.post("/api/rd/inconnu/etat", json={"etat": "en_cours"}).status_code == 404
    assert client.post("/api/rd/base_attente/etat", json={}).status_code == 400


def test_ordonner_dependance_puis_anciennete():
    entrees = [
        {"id": "jeune", "date": "2026-12-17T10:00:00"},
        {"id": "vieille_bloquee", "date": "2026-12-01T10:00:00", "dependances": ["absente"]},
        {"id": "vieille_ok", "date": "2026-12-02T10:00:00", "dependances": ["base"]},
        {"id": "base", "date": "2026-12-03T10:00:00", "etat": "livrée"},
        {"id": "sans_echeance", "date": "2026-12-04T10:00:00"},
        {"id": "echeance_invalide", "date": "2026-12-05T10:00:00", "echeance": "demain"},
    ]
    assert [e["id"] for e in rd.ordonner(entrees)] == [
        "vieille_ok", "base", "sans_echeance", "echeance_invalide", "jeune", "vieille_bloquee"]
    assert rd.normaliser_etat("En cours") == "en_cours"
    assert rd.normaliser_etat("En cours !") is None
    assert rd.normaliser_etat("") is None


def test_chat_recherche_absent_puis_present(studio):
    client, _, _ = studio
    assert client.get("/api/chat/etat?agent=recherche").get_json() == {"session": False}
    premier = client.post("/api/chat", json={"message": "bonjour recherche", "agent": "recherche"})
    assert premier.status_code == 202
    corps = premier.get_json()
    assert corps["statut"] == rd.ABSENT
    identifiant = corps["id"]
    historique = client.get("/api/chat?agent=recherche").get_json()
    assert [(m["role"], m["texte"]) for m in historique] == [("user", "bonjour recherche"), ("assistant", "")]
    assert historique[1]["etat"] == "en_cours" and historique[1]["relais"] == rd.ABSENT
    assert client.get("/api/chat").get_json() == []
    assert client.get("/api/chat/etat?agent=recherche").get_json() == {"session": False}
    attente = client.get("/api/chat/attente?agent=recherche").get_json()
    assert [(m["id"], m["texte"], m["ecran"], m["origine"]) for m in attente] == [
        (identifiant, "bonjour recherche", rd.ECRAN, "direct")]
    assert client.get("/api/chat/etat?agent=recherche").get_json() == {"session": True}
    assert client.get("/api/chat/etat").get_json() == {"session": False}
    assert client.get("/api/chat/attente").get_json() == []
    assert client.post(f"/api/chat/{identifiant}/reponse", json={"texte": "pong recherche"}).status_code == 200
    fini = client.get(f"/api/chat/{identifiant}").get_json()
    assert (fini["texte"], fini["etat"], fini["via"]) == ("pong recherche", "terminee", "session")
    assert client.get("/api/chat/attente?agent=recherche").get_json() == []
    suivant = client.post("/api/chat", json={"message": "encore recherche", "agent": "recherche"}).get_json()
    assert suivant["statut"] == "Transmis à l'agent R&D"
    assert "relais" not in client.get(f"/api/chat/{suivant['id']}").get_json()
    assert client.post("/api/chat", json={"message": "x", "agent": "autre"}).status_code == 400
    assert client.get("/api/chat?agent=autre").status_code == 400


def test_capture_recherche_exposee_en_chemin_absolu(studio):
    client, _, donnees = studio
    nom = client.post("/api/captures", data=captures.SIGNATURE + b"\x00" * 20,
                      content_type="image/png").get_json()["nom"]
    reponse = client.post("/api/chat", json={"message": "", "agent": "recherche", "captures": [nom]})
    assert reponse.status_code == 202
    attente = client.get("/api/chat/attente?agent=recherche").get_json()
    assert attente[0]["captures"] == [str((donnees / "captures" / nom).resolve())]
    assert client.get("/api/chat?agent=recherche").get_json()[0]["captures"] == [nom]


def test_message_recherche_garde_apres_redemarrage(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    donnees = tmp_path / "donnees"
    premier = creer_app(registre=registre, donnees=donnees, commande_chat=FAUX, racine=tmp_path).test_client()
    premier.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    identifiant = premier.post("/api/chat", json={"message": "a traiter recherche", "agent": "recherche"}).get_json()["id"]
    second = creer_app(registre=registre, donnees=donnees, commande_chat=FAUX, racine=tmp_path).test_client()
    second.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    attente = second.get("/api/chat/attente?agent=recherche").get_json()
    assert [(m["id"], m["texte"]) for m in attente] == [(identifiant, "a traiter recherche")]
    assert second.post(f"/api/chat/{identifiant}/reponse", json={"texte": "traite"}).status_code == 200
    assert second.get(f"/api/chat/{identifiant}").get_json()["texte"] == "traite"


def test_ecoutes_recherche_et_session_independantes(studio):
    client, _, _ = studio
    client.get("/api/chat/attente")
    assert client.get("/api/chat/etat").get_json() == {"session": True}
    assert client.get("/api/chat/etat?agent=recherche").get_json() == {"session": False}
    recherche = client.post("/api/chat", json={"message": "direct recherche", "agent": "recherche"}).get_json()
    assert recherche["statut"] == rd.ABSENT
    assert client.get("/api/chat?agent=recherche").get_json()[-1]["relais"] == rd.ABSENT
    assert client.post("/api/chat", json={"message": "session", "ecran": ECRAN, "session": True}).status_code == 202
    assert [m["texte"] for m in client.get("/api/chat/attente").get_json()] == ["session"]
    client.get("/api/chat/attente?agent=recherche")
    assert client.get("/api/chat/etat?agent=recherche").get_json() == {"session": True}
    assert [m["texte"] for m in client.get("/api/chat/attente").get_json()] == ["session"]


def test_marqueur_rd_entre_dans_la_file_avant_la_roadmap(studio):
    client, roadmap, donnees = studio
    reponse = envoyer(client, "recherche : ajoute un mode")
    assert (reponse["etat"], reponse["texte"], reponse["relais"], reponse["rd"]) == (
        "transmise", "", "Ajouté à la file R&D", True)
    assert "[RD]" not in json.dumps(reponse, ensure_ascii=False)
    assert roadmap.read_bytes().decode("utf-8") == ROADMAP
    assert client.get("/api/chat/demandes").get_json() == []
    assert client.get("/api/chat/attente").get_json() == []
    assert client.get("/api/orchestrateur").get_json()["demandes"]["total"] == 0
    file = client.get("/api/rd").get_json()
    assert len(file) == 1
    entree = file[0]
    assert (entree["id"], entree["texte"], entree["resume"], entree["priorite"], entree["etat"]) == (
        reponse["id"], "recherche : ajoute un mode", "Reformulation R&D.", "normale", "a_faire")
    assert entree["ecran"] == ECRAN and entree["dependances"] == [] and entree["echeance"] == ""
    assert json.loads((donnees / "rd.json").read_text(encoding="utf-8")) == file


def test_marqueur_rd_urgent_et_ailleurs(studio):
    client, roadmap, _ = studio
    urgente = envoyer(client, "URGENT recherche : corrige vite")
    assert urgente["relais"] == "Urgent : ajouté à la file R&D"
    assert client.get("/api/rd").get_json()[0]["priorite"] == "urgent"
    normale = envoyer(client, "recherche : plus tard")
    assert [e["priorite"] for e in client.get("/api/rd").get_json()] == ["urgent", "normale"]
    assert [e["id"] for e in client.get("/api/rd").get_json()] == [urgente["id"], normale["id"]]
    texte = envoyer(client, "cite [RD] tel quel")
    assert texte["etat"] == "terminee" and "[RD]" in texte["texte"]
    assert "relais" not in texte and "rd" not in texte
    assert len(client.get("/api/rd").get_json()) == 2
    assert roadmap.read_bytes().decode("utf-8") == ROADMAP


def test_marqueur_rd_jamais_affiche_pendant_le_streaming(studio):
    client, _, _ = studio
    identifiant = client.post("/api/chat", json={"message": "recherche progressif", "ecran": ECRAN}).get_json()["id"]
    time.sleep(0.3)
    partiel = client.get(f"/api/chat/{identifiant}").get_json()
    assert partiel["etat"] == "en_cours" and "[RD]" not in partiel["texte"] and partiel["texte"] == ""
    for _ in range(100):
        fini = client.get(f"/api/chat/{identifiant}").get_json()
        if fini["etat"] != "en_cours":
            break
        time.sleep(0.1)
    assert (fini["etat"], fini["texte"], fini["relais"]) == ("transmise", "", "Ajouté à la file R&D")
    assert len(client.get("/api/rd").get_json()) == 1


def test_relais_reste_direct_a_la_roadmap(studio):
    client, roadmap, _ = studio
    reponse = envoyer(client, "relaie : simple correctif")
    assert (reponse["etat"], reponse["texte"], reponse["relais"]) == ("transmise", "", "Rangé dans la roadmap")
    assert client.get("/api/rd").get_json() == []
    contenu = roadmap.read_bytes().decode("utf-8")
    assert "relaie : simple correctif" in contenu and "· relaie : simple correctif · à trier" in contenu


def test_commandes_rd_et_attente_recherche(monkeypatch, capsys):
    appels = []

    def appeler(url, corps=None):
        appels.append((url, corps))
        return [{"id": "x"}]

    monkeypatch.setattr(chat_session, "appeler", appeler)
    chat_session.attendre("recherche")
    assert appels == [(f"{chat_session.BASE}/attente?agent=recherche", None)]
    assert json.loads(capsys.readouterr().out) == [{"id": "x"}]
    chat_session.rd_liste()
    assert json.loads(capsys.readouterr().out) == [{"id": "x"}]
    chat_session.rd_etat("a/b", "En cours")
    assert appels[1:] == [(f"{chat_session.RACINE}/rd", None),
                          (f"{chat_session.RACINE}/rd/a%2Fb/etat", {"etat": "En cours"})]
