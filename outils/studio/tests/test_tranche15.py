import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

import demandes
import ecrans
from serveur import creer_app

FAUX = [sys.executable, str(Path(__file__).with_name("faux_claude.py"))]
PLIER = Path(__file__).resolve().parents[1] / "web" / "plier.js"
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
    return client, roadmap


def envoyer(client, texte):
    identifiant = client.post("/api/chat", json={"message": texte, "ecran": ECRAN}).get_json()["id"]
    for _ in range(100):
        reponse = client.get(f"/api/chat/{identifiant}").get_json()
        if reponse["etat"] != "en_cours":
            return reponse
        time.sleep(0.1)
    pytest.fail("pas de reponse")


def lire_roadmap(chemin):
    return chemin.read_bytes().decode("utf-8")


def test_demande_non_urgente_rangee_dans_la_boite(studio):
    client, roadmap = studio
    reponse = envoyer(client, "relaie : ajoute\nun bouton")
    assert (reponse["etat"], reponse["texte"], reponse["relais"]) == ("transmise", "", "Rangé dans la roadmap")
    contenu = lire_roadmap(roadmap)
    ligne = next(x for x in contenu.split("\r\n") if "relaie" in x)
    assert ligne.startswith("- ") and ligne.endswith("moi (chat, écran Tests) · relaie : ajoute un bouton · à trier")
    assert contenu == ROADMAP.replace("- ancienne\r\n", f"- ancienne\r\n{ligne}\r\n")
    assert client.get("/api/chat/attente").get_json() == []
    demande = client.get("/api/chat/demandes").get_json()[0]
    assert demande["priorite"] == "normale" and demande["texte"] == "relaie : ajoute\nun bouton"
    assert demande["resume"] == "Reformulation pour la session." and demande["origine"] == "relais"
    assert client.get("/api/chat/mesures").get_json()[0]["relais"] is True
    assert client.get("/api/orchestrateur").get_json()["demandes"] == {"urgentes": 0, "rangees": 1, "total": 1}
    assert client.post("/api/chat", json={"message": "suite", "ecran": ECRAN}).status_code == 202


def test_urgente_session_absente_puis_de_retour(studio):
    client, roadmap = studio
    reponse = envoyer(client, "URGENT relaie ce correctif")
    assert reponse["relais"].startswith("La session n'écoute pas")
    assert lire_roadmap(roadmap) == ROADMAP
    attente = client.get("/api/chat/attente").get_json()
    assert [(m["texte"], m["priorite"], m["origine"], m["ecran"]) for m in attente] == [
        ("URGENT relaie ce correctif", "urgent", "relais", ECRAN)]
    assert client.post("/api/chat/nouvelle", json={"ecran": ECRAN}).status_code == 200
    assert client.get("/api/chat/attente").get_json() == attente
    url = f"/api/chat/{attente[0]['id']}/reponse"
    assert client.post(url, json={"texte": "fait"}).status_code == 200
    dernier = client.get("/api/chat").get_json()[-1]
    assert (dernier["texte"], dernier["via"], dernier["ecran"]) == ("fait", "session", ECRAN)
    assert client.get("/api/chat/attente").get_json() == []
    assert client.post(url, json={"texte": "encore"}).status_code == 404


def test_urgente_session_a_l_ecoute_repond_au_meme_endroit(studio):
    client, _ = studio
    client.get("/api/chat/attente")
    reponse = envoyer(client, "c'est une urgence, relaie")
    assert reponse["relais"] == "Urgent : transmis à la session"
    assert client.post(f"/api/chat/{reponse['id']}/reponse", json={"texte": "vu"}).status_code == 200
    messages = client.get("/api/chat").get_json()
    assert len(messages) == 2 and messages[-1]["texte"] == "vu" and messages[-1]["relais"] == reponse["relais"]


def test_marqueur_ailleurs_est_du_texte(studio):
    client, roadmap = studio
    reponse = envoyer(client, "cite [RELAIS] tel quel")
    assert reponse["etat"] == "terminee" and "[RELAIS]" in reponse["texte"] and "relais" not in reponse
    assert client.get("/api/chat/demandes").get_json() == [] and lire_roadmap(roadmap) == ROADMAP


def test_section_absente_demande_gardee_en_file(studio):
    client, roadmap = studio
    roadmap.write_text("# Roadmap\n## En cours\n", encoding="utf-8")
    avant = roadmap.read_bytes()
    reponse = envoyer(client, "relaie ceci")
    assert "introuvable" in reponse["relais"] and roadmap.read_bytes() == avant
    assert [m["priorite"] for m in client.get("/api/chat/attente").get_json()] == ["normale"]


@pytest.mark.parametrize("texte, attendu", [("Urgent : x", True), ("c'est URGENTE", True), ("une urgence", True),
                                            ("insurgent", False), ("urgentissime", False), ("rien", False)])
def test_mot_urgent(texte, attendu):
    assert demandes.urgente(texte) is attendu


def test_ligne_bornee_et_insertion_en_fin_de_fichier():
    assert len(demandes.ligne_boite("Tests", "a" * 900, "2026-12-17")) < 370
    assert demandes.inserer("## Boîte d'entrée", "- x") == "## Boîte d'entrée\n- x\n"
    assert demandes.inserer("rien", "- x") is None


def test_deux_demandes_simultanees(tmp_path):
    roadmap = tmp_path / "r.md"
    roadmap.write_bytes(ROADMAP.encode("utf-8"))
    fils = [threading.Thread(target=demandes.ranger, args=(roadmap, f"- n{i}")) for i in range(12)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join()
    contenu = lire_roadmap(roadmap)
    assert sorted(x for x in contenu.split("\r\n") if x.startswith("- n")) == sorted(f"- n{i}" for i in range(12))
    assert list(tmp_path.iterdir()) == [roadmap]


def test_repli_memorise():
    if not shutil.which("node"):
        pytest.skip("node absent")
    script = """
    const p = require(process.argv[1]);
    const m = {}; const magasin = { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = v; } };
    const s = [p.estReplie('a', false, magasin), p.estReplie('b', true, magasin)];
    p.noter('a', true, magasin); p.noter('b', false, magasin);
    s.push(p.estReplie('a', false, magasin), p.estReplie('b', true, magasin), p.nomStable('Actions ouvertes (19)'));
    m.plis = '{abime'; s.push(p.estReplie('a', false, magasin));
    console.log(JSON.stringify(s));
    """
    r = subprocess.run(["node", "-e", script, str(PLIER)], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [False, True, True, False, "Actions ouvertes", False]


def test_repartition_en_pages():
    if not shutil.which("node"):
        pytest.skip("node absent")
    script = """
    const p = require(process.argv[1]);
    const b = (haut, bas, titre) => ({ haut, bas, titre });
    console.log(JSON.stringify([
      p.repartir([], 100), p.repartir([b(0, 60), b(60, 90), b(90, 150), b(150, 400)], 100),
      p.repartir([b(0, 60), b(60, 80, true), b(80, 140)], 100)
    ]));
    """
    r = subprocess.run(["node", "-e", script, str(PLIER.with_name("pages.js"))], capture_output=True, text=True,
                       encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [[], [0, 0, 1, 2], [0, 1, 1]]


@pytest.mark.parametrize("corps", ["[" * 30000 + "]" * 30000,
                                   '{"id": "\\ud800", "controles": {"face_bas": {"type": "b", "index": 0}}}'],
                         ids=["imbrique", "substitut"])
def test_manette_refuse_sans_erreur_500(studio, corps):
    client, _ = studio
    assert client.post("/api/manette", data=corps, content_type="application/json").status_code == 400


def moniteur(poignee, x, principal=False):
    return {"poignee": poignee, "x": x, "y": 0, "largeur": 1920, "hauteur": 1080, "travail": (x, 0),
            "principal": principal}


def test_ecrans_simules(studio, monkeypatch):
    client, _ = studio
    branches = [moniteur(2, 1920), moniteur(1, 0, True)]
    deplacements = []
    monkeypatch.setattr(ecrans, "moniteurs", lambda: list(branches))
    monkeypatch.setattr(ecrans, "fenetres", lambda: [77])
    monkeypatch.setattr(ecrans, "ecran_de_fenetre", lambda f: deplacements[-1] if deplacements else 1)
    monkeypatch.setattr(ecrans, "placer", lambda f, e: deplacements.append(e["poignee"]))
    liste = client.get("/api/ecrans").get_json()
    assert [(e["numero"], e["x"], e["principal"], e["courant"]) for e in liste] == [(1, 0, True, True), (2, 1920, False, False)]
    for refus in [{"ecran": 3}, {"ecran": 0}, {"ecran": "2"}, {"ecran": True}, {}, [2]]:
        assert client.post("/api/ecrans", json=refus).status_code == 400
    assert deplacements == []
    assert client.post("/api/ecrans", json={"ecran": 2}).status_code == 200 and deplacements == [2]
    assert client.get("/api/ecrans").get_json()[1]["courant"]
    monkeypatch.setattr(ecrans, "fenetres", lambda: [])
    assert client.get("/api/ecrans").get_json()[1]["courant"]
    assert client.post("/api/ecrans", json={"ecran": 1}).status_code == 409
    del branches[0]
    assert client.get("/api/ecrans").get_json() == [{"numero": 1, "x": 0, "y": 0, "largeur": 1920, "hauteur": 1080,
                                                      "principal": True, "courant": True}]


@pytest.mark.parametrize("presente, statut", [(True, "Urgent : transmis"), (False, "La session n'écoute pas")])
def test_bouton_urgent(studio, presente, statut):
    client, roadmap = studio
    if presente:
        client.get("/api/chat/attente")
    reponse = client.post("/api/chat", json={"message": "regarde ce bouton", "ecran": ECRAN, "urgent": True})
    assert reponse.status_code == 202
    identifiant = reponse.get_json()["id"]
    assert client.get(f"/api/chat/{identifiant}").get_json()["relais"].startswith(statut)
    attente = client.get("/api/chat/attente").get_json()
    assert [(m["texte"], m["priorite"], m["origine"]) for m in attente] == [("regarde ce bouton", "urgent", "bouton")]
    assert client.get("/api/chat/mesures").get_json() == [] and lire_roadmap(roadmap) == ROADMAP
    assert client.post(f"/api/chat/{identifiant}/reponse", json={"texte": "vu"}).status_code == 200
    file = client.get("/api/orchestrateur/demandes").get_json()
    assert [(d["texte"], bool(d["repondue"])) for d in file] == [("regarde ce bouton", True)]
    assert client.get("/api/orchestrateur").get_json()["demandes"]["urgentes"] == 0


def test_jeux_en_cours_de_developpement():
    projets = json.loads(PLIER.parents[1].joinpath("projets.json").read_text(encoding="utf-8"))["projets"]
    assert {p["id"] for p in projets if p.get("en_dev")} == {"nuit_cendree", "ia_life", "coredive_3d"}
