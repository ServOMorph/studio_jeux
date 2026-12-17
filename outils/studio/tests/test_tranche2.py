import json
import sys
import time
from pathlib import Path

import pytest

from activite import declarer
from chat import Chat, commande_claude
from retours import FichierIllisible, Retours
from serveur import ICI, charger_registre, creer_app

FAUX = [sys.executable, str(Path(__file__).with_name("faux_claude.py"))]


@pytest.fixture
def studio(tmp_path):
    jeu = tmp_path / "jeu_retours.json"
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [
        {"id": "simple", "dossier": str(tmp_path)},
        {"id": "externe", "dossier": str(tmp_path), "retours": str(jeu)},
    ]}), encoding="utf-8")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "zones.md").write_text(
        "| Alias | Dossier |\n|---|---|\n| racine | . |\n| codeur | CODEUR |\n", encoding="utf-8")
    (tmp_path / "CODEUR" / "_contexte").mkdir(parents=True)
    (tmp_path / "CODEUR" / "agent_role.md").write_text("# R\n## Rôle\nCode.\n## Autre\nnon\n", encoding="utf-8")
    (tmp_path / "CODEUR" / "_contexte" / "signals.md").write_text("## Actions ouvertes\n- tache\n", encoding="utf-8")
    donnees = tmp_path / "donnees"
    client = creer_app(registre, tmp_path / "sorties", donnees, FAUX, tmp_path).test_client()
    return client, jeu, donnees


def attendre(client, identifiant):
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["etat"] != "en_cours":
            return reponse
        time.sleep(0.1)
    pytest.fail("pas de reponse")


def test_registre_retours():
    projets = charger_registre(ICI / "projets.json")
    assert projets["nuit_cendree"]["retours"].endswith("retours.json")


def test_retour_par_defaut(studio):
    client, _, donnees = studio
    assert client.get("/api/projets/simple/retours").get_json() == []
    assert client.post("/api/projets/simple/retours", json={"titre": "", "texte": "é" * 100}).status_code == 201
    note = client.get("/api/projets/simple/retours").get_json()[0]
    assert note["statut"] == "nouveau" and len(note["titre"]) == 64 and note["reponses"] == []
    assert (donnees / "retours" / "simple.json").exists()


def test_ajout_au_fichier_du_jeu(studio):
    client, jeu, donnees = studio
    ancien = [{"id": "a", "content": "ancien", "extra": 1, "status": "resolved", "messages": [
        {"role": "user", "content": "ancien"}, {"role": "assistant", "content": "fait"}]}]
    jeu.write_text(json.dumps(ancien), encoding="utf-8")
    for texte in ("un", "deux"):
        assert client.post("/api/projets/externe/retours", json={"titre": "T", "texte": texte}).status_code == 201
    notes = json.loads(jeu.read_text(encoding="utf-8"))
    assert notes[0] == ancien[0]
    assert [n["content"] for n in notes] == ["ancien", "un", "deux"]
    assert set(notes[1]) == {"id", "created_at", "content", "title", "status", "messages"}
    assert notes[1]["id"] != notes[2]["id"]
    copies = list((donnees / "sauvegardes").iterdir())
    assert len(copies) == 1 and json.loads(copies[0].read_text(encoding="utf-8")) == ancien
    assert client.get("/api/projets/externe/retours").get_json()[0]["reponses"][0]["texte"] == "fait"


@pytest.mark.parametrize("contenu", ["{abime", '{"a": 1}'])
def test_fichier_illisible_non_ecrase(studio, contenu):
    client, jeu, _ = studio
    jeu.write_text(contenu, encoding="utf-8")
    assert client.post("/api/projets/externe/retours", json={"texte": "x"}).status_code == 409
    assert jeu.read_text(encoding="utf-8") == contenu
    with pytest.raises(FichierIllisible):
        Retours(jeu.parent).lister({"id": "externe", "retours": str(jeu)})


def test_saisies_refusees(studio):
    client, jeu, _ = studio
    for corps in ({"texte": "  "}, {"texte": 3}, ["x"], {"texte": "x" * 8001}):
        assert client.post("/api/projets/externe/retours", json=corps).status_code == 400
    assert client.post("/api/projets/externe/retours", data="texte=x").status_code == 400
    assert client.post("/api/chat", json={"message": ""}).status_code == 400
    assert not jeu.exists()


def test_chat_reprise_et_historique(studio):
    client, _, donnees = studio
    premier = attendre(client, client.post("/api/chat", json={"message": "bonjour é; & |"}).get_json()["id"])
    assert premier["texte"] == "recu bonjour é; & | reprise aucune"
    second = attendre(client, client.post("/api/chat", json={"message": "suite"}).get_json()["id"])
    assert second["texte"] == "recu suite reprise s1"
    assert len(client.get("/api/chat").get_json()) == 4
    assert json.loads((donnees / "chat.json").read_text(encoding="utf-8"))["permanents"] == {"jeux": "s1"}


def test_chat_une_reponse_a_la_fois_et_erreur(studio):
    client, _, _ = studio
    identifiant = client.post("/api/chat", json={"message": "attends echec"}).get_json()["id"]
    assert client.post("/api/chat", json={"message": "autre"}).status_code == 409
    assert attendre(client, identifiant)["etat"] == "erreur"
    assert client.get("/api/chat/inconnu").status_code == 404


def test_chat_delai(tmp_path):
    chat = Chat(tmp_path, tmp_path, FAUX, delai=1)
    identifiant = chat.envoyer("lent")
    for _ in range(100):
        if chat.reponse(identifiant)["etat"] != "en_cours":
            break
        time.sleep(0.1)
    assert chat.reponse(identifiant)["etat"] == "erreur"


def test_commande_reelle_en_lecture_seule():
    commande = commande_claude()
    assert commande[commande.index("--tools") + 1] == "Read,Glob,Grep"
    assert "--strict-mcp-config" in commande
    assert not any("dangerously" in a or a == "bypassPermissions" for a in commande)


def test_equipe_et_activite(studio):
    client, _, donnees = studio
    agent = client.get("/api/equipe").get_json()
    assert agent == [{"agent": "codeur", "role": "Code.", "actions": ["tache"], "activite": None}]
    declarer("CODEUR", "en cours", "tranche 2", donnees)
    assert client.get("/api/equipe").get_json()[0]["activite"]["tache"] == "tranche 2"
    with pytest.raises(ValueError):
        declarer("codeur", "perdu", "x", donnees)


def test_hote_du_port_choisi(tmp_path):
    client = creer_app(port=4199, donnees=tmp_path, dossier_sorties=tmp_path).test_client()
    assert client.get("/api/equipe", headers={"Host": "127.0.0.1:4199"}).status_code == 200
    assert client.get("/api/equipe", headers={"Host": "127.0.0.1:4100"}).status_code == 403


def test_statut_et_reponse_sur_copie(studio):
    client, jeu, donnees = studio
    ancien = [{"content": "sans id ni messages", "extra": 1}, {"id": "b", "content": "autre", "status": "new"}]
    jeu.write_text(json.dumps(ancien), encoding="utf-8")
    base = "/api/projets/externe/retours"
    assert client.post(f"{base}/ancien_0/statut", json={"statut": "resolved"}).status_code == 200
    assert client.post(f"{base}/ancien_0/reponses", json={"texte": "merci"}).status_code == 200
    notes = json.loads(jeu.read_text(encoding="utf-8"))
    assert notes[1] == ancien[1] and notes[0]["extra"] == 1 and notes[0]["status"] == "resolved"
    assert [m["content"] for m in notes[0]["messages"]] == ["sans id ni messages", "merci"]
    lu = client.get(base).get_json()[0]
    assert lu["statut_code"] == "resolved" and lu["reponses"][0]["texte"] == "merci"
    assert len(list((donnees / "sauvegardes").iterdir())) == 1
    assert client.post(f"{base}/inconnu/statut", json={"statut": "new"}).status_code == 404
    assert client.post(f"{base}/b/statut", json={"statut": "fini"}).status_code == 400
    assert client.post(f"{base}/b/reponses", json={"texte": " "}).status_code == 400
    jeu.write_text("{abime", encoding="utf-8")
    assert client.post(f"{base}/b/statut", json={"statut": "new"}).status_code == 409
    assert jeu.read_text(encoding="utf-8") == "{abime"


def test_nouvelle_conversation_archivee(studio):
    client, _, donnees = studio
    attendre(client, client.post("/api/chat", json={"message": "un"}).get_json()["id"])
    assert client.post("/api/chat/nouvelle").status_code == 200
    assert client.get("/api/chat").get_json() == []
    archives = list((donnees / "chat_archives").iterdir())
    assert len(json.loads(archives[0].read_text(encoding="utf-8"))["messages"]) == 2
    suite = attendre(client, client.post("/api/chat", json={"message": "deux"}).get_json()["id"])
    assert suite["texte"].endswith("reprise aucune")


@pytest.mark.skipif(sys.platform != "win32", reason="suivi des descendants propre a Windows")
def test_lancement_suivi_tant_que_le_jeu_tourne(tmp_path):
    lanceur = ("import subprocess, sys; "
               "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(3)'])")
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [
        {"id": "jeu", "dossier": str(tmp_path), "lancer": ["python", "-c", lanceur]}]}), encoding="utf-8")
    client = creer_app(registre, tmp_path / "sorties", tmp_path / "donnees", FAUX, tmp_path).test_client()
    tache = client.post("/api/projets/jeu/lancer").get_json()["tache"]
    time.sleep(1.5)
    etat = client.get(f"/api/taches/{tache}").get_json()
    assert etat["etat"] == "en_cours" and etat["code_retour"] is None
    assert client.post("/api/projets/jeu/lancer").status_code == 409
    assert [t["id"] for t in client.get("/api/taches").get_json()] == [tache]
    for _ in range(60):
        etat = client.get(f"/api/taches/{tache}").get_json()
        if etat["etat"] == "terminee":
            break
        time.sleep(0.1)
    assert etat["etat"] == "terminee" and etat["code_retour"] == 0


def test_version(tmp_path):
    from etat import version
    assert version(tmp_path / "absent") == {}
    lu = version(ICI)
    assert set(lu) == {"date", "commit"}
    client = creer_app(donnees=tmp_path, dossier_sorties=tmp_path).test_client()
    assert client.get("/api/version", headers={"Host": "localhost"}).get_json() == lu
