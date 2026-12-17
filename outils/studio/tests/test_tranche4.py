import json
import sys
from pathlib import Path

import pytest
from flask import Flask

from phases import charger, modes_projet
from routes_tranche4 import brancher
from voix import Portail, lisible, texte_parle

WAV = b"RIFF\x00\x00\x00\x00WAVE" + b"\x00" * 40
MESSAGE = '{"detail":{"motif_code":"session_inconnue","message":"Session inconnue."}}'


class FauxPortail(Portail):
    actif = True

    def joignable(self):
        return self.actif

    def _deposer(self, wav):
        self.depose = True
        return "voix_essai.wav"


@pytest.fixture
def studio(tmp_path, monkeypatch):
    monkeypatch.setenv("FAUX_PORTAIL", str(tmp_path))
    verrou = tmp_path / "vram_lock.py"
    verrou.write_text('SESSIONS = {"vertia", "studio_jeux"}\n', encoding="utf-8")
    portail = FauxPortail([sys.executable, str(Path(__file__).with_name("faux_portail.py"))], verrou=verrou)
    app = Flask(__name__)
    brancher(app, {"a": {"nom": "A", "modes": {"solo": "oui"}}}, portail)
    return app.test_client(), portail, tmp_path


def appel(dossier):
    return json.loads((dossier / "appel.json").read_text(encoding="utf-8"))


def test_transcrire(studio):
    client, portail, dossier = studio
    reponse = client.post("/api/voix/transcrire", data=WAV, content_type="audio/wav")
    assert reponse.get_json() == {"texte": "bonjour le studio"}
    assert appel(dossier)[:3] == ["voix.transcrire", "--session", "studio_jeux"]
    assert "source=voix_essai.wav" in appel(dossier)


def test_lire_sur_processeur(studio):
    client, _, dossier = studio
    reponse = client.post("/api/voix/lire", json={"texte": "- **Salut** `x`"})
    assert reponse.mimetype == "audio/wav" and reponse.data.startswith(b"RIFF")
    assert "moteur=piper" in appel(dossier) and "--prompt=- Salut x" in appel(dossier)
    assert client.get("/api/voix/etat").get_json()["etat"] == "acceptee"


def test_refus_reprend_le_message_du_portail_sans_depot(studio):
    client, portail, dossier = studio
    (dossier / "refus").write_text(MESSAGE, encoding="utf-8")
    portail.verrou.write_text('SESSIONS = {"vertia"}\n', encoding="utf-8")
    assert client.get("/api/voix/etat").get_json()["etat"] == "refusee"
    for reponse in (client.post("/api/voix/transcrire", data=WAV, content_type="audio/wav"),
                    client.post("/api/voix/lire", json={"texte": "salut"})):
        erreur = reponse.get_json()["erreur"]
        assert reponse.status_code == 503 and erreur.startswith("Session inconnue. Pour activer la voix")
        assert "vram_lock.py" in erreur and "{" not in erreur
    assert not getattr(portail, "depose", False)
    portail.verrou.write_text('SESSIONS = {"studio_jeux"}\n', encoding="utf-8")
    etat = client.get("/api/voix/etat").get_json()
    assert etat["etat"] == "refusee" and not etat.get("bloquant")


def test_portail_arrete_non_demarre(studio):
    client, portail, dossier = studio
    portail.actif = False
    assert client.get("/api/voix/etat").get_json()["etat"] == "arrete"
    assert client.post("/api/voix/lire", json={"texte": "salut"}).status_code == 503
    assert not (dossier / "appel.json").exists()


def test_saisies_refusees_et_occupation(studio):
    client, portail, _ = studio
    assert client.post("/api/voix/transcrire", data=b"abc", content_type="audio/wav").status_code == 400
    assert client.post("/api/voix/transcrire", data=WAV, content_type="text/plain").status_code == 415
    assert client.post("/api/voix/lire", json={"texte": " "}).status_code == 400
    with portail.occupe:
        assert client.post("/api/voix/lire", json={"texte": "salut"}).status_code == 409


def test_texte_parle_borne():
    assert texte_parle("a\n```\ncode\n```\nb") == "a (bloc de code) b"
    assert len(texte_parle("x" * 5000)) == 2000


def test_modes_et_page_studio(studio):
    client, _, _ = studio
    donnees = charger()
    assert [m["id"] for m in donnees["modes"]] == ["solo", "ecran_scinde", "distance", "plus"]
    assert donnees["phases"][0] == "Cadrage des modes" and "valider" in donnees["statut"]
    assert [m["valeur"] for m in modes_projet({})] == ["à définir"] * 4
    jeu = client.get("/api/studio").get_json()["jeux"][0]
    assert jeu["modes"][0]["valeur"] == "oui" and jeu["modes"][1]["valeur"] == "à définir"


def test_message_lisible():
    assert lisible("Portail VertIA arrêté.") == "Portail VertIA arrêté."
    assert lisible("{abime") == "Le portail a refusé la demande."
    assert lisible('{"detail": "introuvable"}') == "introuvable"
    assert "lever la pause" in lisible("pause")
