import json
import sys
import time
from pathlib import Path

import pytest

import captures
from serveur import creer_app

FAUX = [sys.executable, str(Path(__file__).with_name("faux_claude.py"))]
PNG = captures.SIGNATURE + b"\x00" * 100
NINO = {"id": "jeux/nino_2d", "titre": "Jeux : Nino"}
TESTS = {"id": "tests", "titre": "Tests"}


@pytest.fixture
def studio(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": [{"id": "nino_2d", "nom": "Nino", "dossier": "."}]}', encoding="utf-8")

    def creer(commande=("commande_absente",)):
        app = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=list(commande), racine=tmp_path)
        client = app.test_client()
        client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
        return client

    return creer, tmp_path / "donnees"


def envoyer_png(client, image=PNG, mimetype="image/png"):
    return client.post("/api/captures", data=image, content_type=mimetype)


def finir(client, identifiant):
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["etat"] != "en_cours":
            return reponse
        time.sleep(0.1)
    pytest.fail("pas de reponse")


def test_capture_enregistree_et_servie(studio):
    creer, donnees = studio
    client = creer()
    reponse = envoyer_png(client)
    nom = reponse.get_json()["nom"]
    assert reponse.status_code == 201 and (donnees / "captures" / nom).read_bytes() == PNG
    servie = client.get(f"/api/captures/{nom}")
    assert servie.mimetype == "image/png" and servie.data == PNG
    assert client.get("/api/captures/..%2Fchat.json").status_code == 404
    assert client.get("/api/captures/autre.png").status_code == 404


def test_captures_refusees(studio):
    creer, donnees = studio
    client = creer()
    assert envoyer_png(client, b"GIF89a" + b"\x00" * 20).status_code == 400
    assert envoyer_png(client, PNG, "text/plain").status_code == 415
    assert envoyer_png(client, captures.SIGNATURE + b"\x00" * captures.CAPTURE_MAX).status_code == 413
    assert envoyer_png(client, captures.SIGNATURE + b"\x00" * 200 * 1024).status_code == 201
    assert client.post("/api/chat", json={"message": "x" * 70000}).status_code in (400, 413)
    assert len(list((donnees / "captures").iterdir())) == 1
    externe = {"Origin": "http://exemple.invalid"}
    assert client.post("/api/captures", data=PNG, content_type="image/png", headers=externe).status_code == 403
    assert client.post("/api/capture/ouvrir", headers=externe).status_code == 403
    assert client.post("/api/chat/ecrire", json={"ecran": "jeux", "texte": "a"}, headers=externe).status_code == 403


def test_ouverture_de_la_selection(studio, monkeypatch):
    creer, _ = studio
    appels = []
    monkeypatch.setattr(captures.os, "startfile", appels.append, raising=False)
    assert creer().post("/api/capture/ouvrir").status_code == 200
    assert appels == ["ms-screenclip:"]

    def refus(_):
        raise OSError("absent")

    monkeypatch.setattr(captures.os, "startfile", refus, raising=False)
    assert creer().post("/api/capture/ouvrir").status_code == 500


def test_une_conversation_par_ecran_et_attente(studio):
    creer, donnees = studio
    client = creer()
    client.get("/api/chat/attente")
    nom = envoyer_png(client).get_json()["nom"]
    corps = {"message": "", "ecran": NINO, "captures": [nom], "session": True}
    assert client.post("/api/chat", json=corps).status_code == 202
    assert client.post("/api/chat", json={"message": "encore", "ecran": NINO}).status_code == 409
    assert client.post("/api/chat", json={"message": "ailleurs", "ecran": TESTS, "session": True}).status_code == 202
    attente = client.get("/api/chat/attente").get_json()
    assert [(m["ecran"], m["texte"], m["captures"]) for m in attente] == [
        (NINO, "", [str((donnees / "captures" / nom).resolve())]), (TESTS, "ailleurs", [])]
    assert client.post("/api/chat/nouvelle", json={"ecran": NINO}).status_code == 409
    client.post(f"/api/chat/{attente[0]['id']}/reponse", json={"texte": "vu"})
    assert client.post("/api/chat/nouvelle", json={"ecran": NINO}).status_code == 200
    assert [m["ecran"]["id"] for m in client.get("/api/chat").get_json()] == ["tests", "tests"]
    archive = json.loads(next((donnees / "chat_archives").iterdir()).read_text(encoding="utf-8"))
    assert archive["ecran"] == NINO["id"] and len(archive["messages"]) == 2


def test_message_sans_attente_et_non_lu_persistant(studio):
    creer, _ = studio
    client = creer()
    assert client.post("/api/chat/ecrire", json={"ecran": "jeux/nino_2d", "texte": "c'est fait"}).status_code == 201
    message = creer().get("/api/chat").get_json()[-1]
    assert (message["texte"], message["via"], message["etat"], message["lu"]) == ("c'est fait", "session", "terminee", False)
    assert message["ecran"] == NINO
    assert client.post("/api/chat/lu", json={"ecran": "tests"}).status_code == 200
    assert client.get("/api/chat").get_json()[-1]["lu"] is False
    autre = creer()
    assert autre.post("/api/chat/lu", json={"ecran": "jeux/nino_2d"}).status_code == 200
    assert creer().get("/api/chat").get_json()[-1]["lu"] is True
    for corps in ({"ecran": "ailleurs", "texte": "a"}, {"ecran": "jeux", "texte": ""}, {"texte": "a"}):
        assert client.post("/api/chat/ecrire", json=corps).status_code == 400


def test_commande_ecrire(studio, monkeypatch):
    import chat_session
    envois = []
    monkeypatch.setattr(chat_session, "appeler", lambda url, corps=None: envois.append((url, corps)))
    import io
    import runpy
    monkeypatch.setattr(sys, "argv", ["chat_session.py", "ecrire", "tests"])
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO("fait é".encode("utf-8")), encoding="utf-8"))
    import urllib.request

    class Reponse(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def ouvrir(requete, timeout):
        envois.append((requete.full_url, json.loads(requete.data)))
        return Reponse(b"{}")

    monkeypatch.setattr(urllib.request, "urlopen", ouvrir)
    runpy.run_path(chat_session.__file__, run_name="__main__")
    assert envois == [("http://127.0.0.1:4100/api/chat/ecrire", {"ecran": "tests", "texte": "fait é"})]


def test_saisies_de_chat_refusees(studio):
    creer, _ = studio
    client = creer()
    for corps in ({"message": ""}, {"message": "a", "captures": ["0" * 32 + ".png"]},
                  {"message": "a", "captures": "x"}, {"message": "a", "ecran": {"id": "../x", "titre": "t"}},
                  {"message": "a", "ecran": "jeux"}):
        assert client.post("/api/chat", json=corps).status_code == 400
    noms = [envoyer_png(client).get_json()["nom"] for _ in range(5)]
    assert client.post("/api/chat", json={"message": "a", "captures": noms}).status_code == 400


def test_repli_une_session_par_ecran_avec_entete(studio):
    creer, donnees = studio
    client = creer(FAUX)
    nom = envoyer_png(client).get_json()["nom"]
    corps = {"message": "bonjour", "ecran": NINO, "captures": [nom]}
    premier = finir(client, client.post("/api/chat", json=corps).get_json()["id"])
    assert premier["texte"].startswith("recu [Écran : Jeux : Nino (jeux/nino_2d)]")
    assert str((donnees / "captures" / nom).resolve()) in premier["texte"] and premier["texte"].endswith("reprise aucune")
    ailleurs = finir(client, client.post("/api/chat", json={"message": "un", "ecran": TESTS}).get_json()["id"])
    assert ailleurs["texte"].endswith("reprise aucune")
    suite = finir(client, client.post("/api/chat", json={"message": "deux", "ecran": NINO}).get_json()["id"])
    assert suite["texte"].endswith("reprise s1")
    assert json.loads((donnees / "chat.json").read_text(encoding="utf-8"))["permanents"] == {"jeux/nino_2d": "s1", "tests": "s1"}


def test_anciens_messages_restent_a_l_accueil_sans_reprise(studio):
    creer, donnees = studio
    donnees.mkdir()
    anciens = [{"role": "user", "date": "2026-12-17T10:00:00", "texte": "avant"},
               {"role": "assistant", "id": "a", "date": "2026-12-17T10:00:00", "texte": "ok", "etat": "terminee"}]
    (donnees / "chat.json").write_text(json.dumps({"session_id": "ancienne", "messages": anciens}), encoding="utf-8")
    client = creer(FAUX)
    assert client.post("/api/chat/nouvelle", json={"ecran": TESTS}).status_code == 200
    assert client.get("/api/chat").get_json() == anciens
    accueil = {"id": "jeux", "titre": "Jeux"}
    reponse = finir(client, client.post("/api/chat", json={"message": "suite", "ecran": accueil}).get_json()["id"])
    assert reponse["texte"].endswith("reprise aucune")
