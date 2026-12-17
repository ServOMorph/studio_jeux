import json
import sys
import time
from pathlib import Path

import pytest

from chat import commande_claude, modele_configure
from contexte import CONTEXTE_MAX, assembler
from permanent import Permanents
from serveur import creer_app

FAUX = [sys.executable, str(Path(__file__).with_name("faux_claude.py"))]
JEUX = {"id": "jeux", "titre": "Jeux"}


@pytest.fixture
def permanents(tmp_path):
    crees = []

    def creer(**options):
        options.setdefault("delai", 30)
        crees.append(Permanents(FAUX, tmp_path, **options))
        return crees[-1]

    yield creer
    for p in crees:
        p.arreter()


@pytest.fixture
def client(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text(json.dumps({"projets": [{"id": "nino", "nom": "Nino", "dossier": str(tmp_path),
                                                 "moteur": "Godot"}]}), encoding="utf-8")
    app = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=FAUX, racine=tmp_path)
    c = app.test_client()
    c.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return c


def finir(client, identifiant):
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["etat"] != "en_cours":
            return reponse
        time.sleep(0.1)
    pytest.fail("pas de reponse")


def demander(p, cle, texte, session=None):
    return p.demander(cle, texte, session, lambda partiel: None)


def test_le_processus_reste_ouvert(permanents):
    p = permanents()
    demander(p, "a", "un")
    processus = p.vivantes["a"].processus
    texte, rate, session, mesure = demander(p, "a", "deux")
    assert p.vivantes["a"].processus is processus and texte == "recu deux reprise s1" and not rate and session == "s1"
    assert (mesure["entree"], mesure["cache_cree"], mesure["cache_lu"], mesure["sortie"]) == (2, 3, 4, 5)
    assert 0 <= mesure["premier_mot"] <= mesure["duree"]


def test_mort_du_processus_relance_avec_reprise(permanents):
    p = permanents()
    demander(p, "a", "un")
    p.vivantes["a"].processus.kill()
    p.vivantes["a"].processus.wait()
    assert demander(p, "a", "deux", "s1")[0] == "recu deux reprise s1"
    texte, rate, session, _ = demander(p, "b", "meurs")
    assert rate and texte.startswith("Réponse impossible") and "mort voulue" in texte and session is None


def test_session_perdue_repart_sans_reprise(permanents):
    assert demander(permanents(), "a", "un", "perdue")[0] == "recu un reprise aucune"


def test_delai_depasse_arrete_le_processus(permanents):
    p = permanents(delai=1)
    texte, rate, _, _ = demander(p, "a", "lent")
    assert rate and "délai" in texte and not p.vivantes


def test_trois_vivantes_au_plus_et_inactivite(permanents):
    p = permanents()
    for cle in "abc":
        demander(p, cle, "x")
    premiere = p.vivantes["a"].processus
    demander(p, "d", "x")
    assert sorted(p.vivantes) == ["b", "c", "d"] and premiere.poll() is not None
    court = permanents(inactivite=0.4)
    demander(court, "a", "x")
    processus = court.vivantes["a"].processus
    for _ in range(50):
        if not court.vivantes:
            break
        time.sleep(0.1)
    processus.wait(timeout=5)
    assert not court.vivantes


def test_arret_propre(permanents):
    p = permanents()
    demander(p, "a", "x")
    processus = p.vivantes["a"].processus
    p.arreter()
    assert processus.poll() == 0 and not p.vivantes


def test_affichage_progressif_contexte_et_mesures(client):
    ecran = {"id": "jeux/nino", "titre": "Jeux : Nino"}
    identifiant = client.post("/api/chat", json={"message": "progressif", "ecran": ecran}).get_json()["id"]
    partiel = ""
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["texte"]:
            partiel = reponse
            break
        time.sleep(0.05)
    assert partiel["etat"] == "en_cours" and partiel["texte"] == "recu "
    texte = finir(client, identifiant)["texte"]
    assert "[Écran : Jeux : Nino (jeux/nino)]" in texte and "Projet : Nino (Godot)" in texte
    mesure = client.get("/api/chat/mesures").get_json()[0]
    assert mesure["ecran"] == "jeux/nino" and mesure["sortie"] == 5 and mesure["duree"] >= 1


def test_aiguillage(client):
    assert client.get("/api/chat/etat").get_json() == {"session": False}
    refus = client.post("/api/chat", json={"message": "a", "session": True})
    assert refus.status_code == 409 and "écoute" in refus.get_json()["erreur"]
    client.get("/api/chat/attente")
    assert client.get("/api/chat/etat").get_json() == {"session": True}
    seul = finir(client, client.post("/api/chat", json={"message": "a", "ecran": JEUX}).get_json()["id"])
    assert "via" not in seul and seul["etat"] == "terminee"
    identifiant = client.post("/api/chat", json={"message": "b", "ecran": JEUX, "session": True}).get_json()["id"]
    assert [m["id"] for m in client.get("/api/chat/attente").get_json()] == [identifiant]


def test_contexte_borne():
    bloc = assembler(JEUX, ["x" * 200] * 40)
    assert len(bloc) == CONTEXTE_MAX and bloc.startswith("[Écran : Jeux (jeux)]")


def test_modele_et_refus(tmp_path):
    fichier = tmp_path / "chat_config.json"
    assert modele_configure(fichier) == "haiku"
    fichier.write_text('{"modele": "sonnet"}', encoding="utf-8")
    assert modele_configure(fichier) == "sonnet"
    fichier.write_text('{"modele": "--dangerously-skip-permissions"}', encoding="utf-8")
    assert modele_configure(fichier) == "haiku"
    commande = commande_claude()
    reglages = json.loads(commande[commande.index("--settings") + 1])
    assert "Read(**/.env)" in reglages["permissions"]["deny"]
    assert commande[commande.index("--setting-sources") + 1] == ""
