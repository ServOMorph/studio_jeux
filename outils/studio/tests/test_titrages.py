import json

import pytest
from flask import Flask

import chat_session
from titrages import brancher_titrages

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 8


def ecrire(chemin, contenu=""):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(contenu, bytes):
        chemin.write_bytes(contenu)
    else:
        chemin.write_text(contenu, encoding="utf-8")


def source_exemple():
    return {
        "moteur": "Qwen",
        "sortie": "maquette/img/titrage/<version>/<cle>.png",
        "traitement": "Détourer le fond magenta.",
        "versions": [
            {
                "numero": 1,
                "nom": "Enluminure",
                "direction": "Manuscrit médiéval enluminé.",
                "titres": [
                    {"cle": "jeux", "texte": "Jeux", "usage": "entete",
                     "fichier": "maquette/img/titrage/1/jeux.png", "prompt": "Prompt Jeux"},
                    {"cle": "nino", "texte": "Jeu pour Nino 2D et 3D", "usage": "fiche",
                     "fichier": "maquette/img/titrage/1/nino.png", "prompt": "Prompt Nino"},
                ],
            },
            {
                "numero": 2,
                "nom": "Pinceau d'aventure",
                "direction": "Lettrage peint à la brosse.",
                "titres": [
                    {"cle": "jeux", "texte": "Jeux", "usage": "entete",
                     "fichier": "maquette/img/titrage/2/jeux.png", "prompt": "Prompt 2"},
                ],
            },
        ],
    }


@pytest.fixture
def studio(tmp_path):
    design = tmp_path / "DESIGN"
    dossier = design / "appli_studio"
    ecrire(dossier / "titrages.json", json.dumps(source_exemple(), ensure_ascii=False))
    ecrire(dossier / "maquette" / "img" / "titrage" / "1" / "jeux.png", PNG)
    ecrire(dossier / "maquette" / "img" / "titrage" / "2" / "jeux.png", PNG)
    donnees = tmp_path / "donnees"
    app = Flask(__name__)
    brancher_titrages(app, donnees, design)
    return app.test_client(), design, donnees


def test_liste_par_police(studio):
    client, _, _ = studio
    reponse = client.get("/api/titrages")
    assert reponse.status_code == 200
    corps = reponse.get_json()
    assert corps["erreur"] == ""
    polices = corps["polices"]
    assert [p["numero"] for p in polices] == [1, 2]
    premiere = polices[0]
    assert (premiere["nom"], premiere["direction"]) == ("Enluminure", "Manuscrit médiéval enluminé.")
    assert (premiere["nombre"], premiere["manquants"], premiere["exemple"]) == (2, 1, "jeux")
    assert [t["cle"] for t in premiere["titres"]] == ["jeux", "nino"]
    jeux, nino = premiere["titres"]
    assert jeux == {
        "cle": "jeux", "texte": "Jeux", "usage": "entete", "prompt": "Prompt Jeux",
        "image": "/api/titrages/image/1/jeux.png", "present": True,
    }
    assert nino["present"] is False and nino["image"] == "/api/titrages/image/1/nino.png"
    seconde = polices[1]
    assert (seconde["nombre"], seconde["manquants"], seconde["exemple"]) == (1, 0, "jeux")


def test_image_servie(studio):
    client, _, _ = studio
    reponse = client.get("/api/titrages/image/1/jeux.png")
    assert reponse.status_code == 200
    assert reponse.mimetype == "image/png"
    assert reponse.data == PNG


def test_image_manquante_en_404(studio):
    client, _, _ = studio
    assert client.get("/api/titrages/image/1/nino.png").status_code == 404
    assert client.get("/api/titrages/image/9/jeux.png").status_code == 404


def test_sortie_de_dossier_refusee(studio):
    client, design, _ = studio
    ecrire(design / "appli_studio" / "maquette" / "img" / "secret.png", PNG)
    for chemin in (
        "/api/titrages/image/x/jeux.png",
        "/api/titrages/image/1/Jeux.png",
        "/api/titrages/image/1/..%5C..%5Csecret.png",
        "/api/titrages/image/1/..%2F..%2Fsecret.png",
        "/api/titrages/image/../secret.png",
    ):
        assert client.get(chemin).status_code == 404, chemin


def test_source_absente_ou_invalide(tmp_path):
    design = tmp_path / "DESIGN"
    donnees = tmp_path / "donnees"
    app = Flask(__name__)
    brancher_titrages(app, donnees, design)
    client = app.test_client()
    corps = client.get("/api/titrages").get_json()
    assert corps["polices"] == []
    assert "introuvable" in corps["erreur"]

    ecrire(design / "appli_studio" / "titrages.json", "{pas du json")
    corps = client.get("/api/titrages").get_json()
    assert corps["polices"] == []
    assert "invalide" in corps["erreur"]

    ecrire(design / "appli_studio" / "titrages.json", json.dumps({"versions": "non"}))
    corps = client.get("/api/titrages").get_json()
    assert corps["polices"] == []
    assert "invalide" in corps["erreur"]


def test_trois_types_de_demande(studio):
    client, design, donnees = studio
    demandes = [
        {"type": "nouveau_titre", "police": 1, "texte": "Titre neuf"},
        {"type": "modifier_police", "police": 1, "direction": "Direction modifiée"},
        {"type": "nouvelle_police", "nom": "Gothique", "direction": "Lettrage gothique"},
    ]
    identifiants = []
    for corps in demandes:
        reponse = client.post("/api/titrages/demande", json=corps)
        assert reponse.status_code == 201
        propre = reponse.get_json()["demande"]
        identifiants.append(propre["id"])
        assert propre["etat"] == "a_faire" and propre["date"]
        assert propre["type"] == corps["type"]
    liste = client.get("/api/titrages/demandes").get_json()
    assert [d["id"] for d in liste] == identifiants
    assert [d["type"] for d in liste] == [d["type"] for d in demandes]
    assert (liste[0]["police"], liste[0]["texte"]) == (1, "Titre neuf")
    assert (liste[1]["police"], liste[1]["direction"]) == (1, "Direction modifiée")
    assert (liste[2]["nom"], liste[2]["direction"]) == ("Gothique", "Lettrage gothique")
    fichier = json.loads((donnees / "titrages_demandes.json").read_text(encoding="utf-8"))
    assert fichier == liste
    assert not list(donnees.glob("*.tmp"))

    app = Flask(__name__)
    brancher_titrages(app, donnees, design)
    relu = app.test_client().get("/api/titrages/demandes").get_json()
    assert [d["id"] for d in relu] == identifiants


def test_demandes_invalides_refusees(studio):
    client, _, _ = studio
    assert client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": 1, "texte": "x" * 61}).status_code == 400
    assert client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": 1, "texte": "x" * 60}).status_code == 201
    assert client.post("/api/titrages/demande", json={
        "type": "modifier_police", "police": 1, "direction": "x" * 601}).status_code == 400
    assert client.post("/api/titrages/demande", json={
        "type": "modifier_police", "police": 1, "direction": "x" * 600}).status_code == 201
    assert client.post("/api/titrages/demande", json={
        "type": "nouvelle_police", "nom": "x" * 121, "direction": "d"}).status_code == 400
    assert client.post("/api/titrages/demande", json={
        "type": "nouvelle_police", "nom": "x" * 120, "direction": "d"}).status_code == 201
    assert client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": 1, "texte": "   "}).status_code == 400
    assert client.post("/api/titrages/demande", json={"type": "autre"}).status_code == 400
    assert client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": 99, "texte": "Titre"}).status_code == 404
    assert client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": "1", "texte": "Titre"}).status_code == 400
    assert client.post("/api/titrages/demande", json=["liste"]).status_code == 400
    assert client.post("/api/titrages/demande", data="x", content_type="application/json").status_code == 400


def test_changement_etat(studio):
    client, _, _ = studio
    identifiant = client.post("/api/titrages/demande", json={
        "type": "nouveau_titre", "police": 1, "texte": "Titre"}).get_json()["demande"]["id"]
    reponse = client.post("/api/titrages/demande/etat", json={"id": identifiant, "etat": "fait"})
    assert reponse.status_code == 200
    assert reponse.get_json()["demande"]["etat"] == "fait"
    assert client.get("/api/titrages/demandes").get_json()[0]["etat"] == "fait"
    assert client.post("/api/titrages/demande/etat", json={
        "id": identifiant, "etat": "abandonne"}).status_code == 200
    assert client.post("/api/titrages/demande/etat", json={
        "id": identifiant, "etat": "fini"}).status_code == 400
    assert client.post("/api/titrages/demande/etat", json={
        "id": "inconnu", "etat": "fait"}).status_code == 404
    assert client.post("/api/titrages/demande/etat", json={"id": identifiant}).status_code == 400
    assert client.post("/api/titrages/demande/etat", json={}).status_code == 400


def test_police_nouvelle_a_valider_sans_redemarrage(studio):
    client, design, donnees = studio
    corps = client.get("/api/titrages").get_json()
    assert corps["a_valider"] == 2
    assert all(p["etat"] == "a_valider" for p in corps["polices"])
    assert not (donnees / "titrages_etats.json").exists()

    source = source_exemple()
    source["versions"].append({
        "numero": 3,
        "nom": "Astrolabe",
        "direction": "Art déco céleste.",
        "titres": [{"cle": "jeux", "texte": "Jeux", "usage": "entete",
                    "fichier": "maquette/img/titrage/3/jeux.png", "prompt": "Prompt 3"}],
    })
    ecrire(design / "appli_studio" / "titrages.json", json.dumps(source, ensure_ascii=False))
    ecrire(design / "appli_studio" / "maquette" / "img" / "titrage" / "3" / "jeux.png", PNG)

    corps = client.get("/api/titrages").get_json()
    assert [p["numero"] for p in corps["polices"]] == [1, 2, 3]
    assert corps["a_valider"] == 3
    assert corps["polices"][2]["etat"] == "a_valider"


def test_validation_police(studio):
    client, _, donnees = studio
    reponse = client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "validee", "motif": "Bonne lisibilité"})
    assert reponse.status_code == 200
    assert reponse.get_json()["etat"] == "validee"

    corps = client.get("/api/titrages").get_json()
    assert corps["a_valider"] == 1
    assert {p["numero"]: p["etat"] for p in corps["polices"]} == {1: "validee", 2: "a_valider"}
    fichier = json.loads((donnees / "titrages_etats.json").read_text(encoding="utf-8"))
    assert fichier["1"]["etat"] == "validee"
    assert fichier["1"]["motif"] == "Bonne lisibilité"
    assert not list(donnees.glob("*.tmp"))


def test_invalidation_masque_police_et_cree_une_seule_demande(studio):
    client, design, _ = studio
    reponse = client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee", "motif": "Lettres peu lisibles"})
    assert reponse.status_code == 200
    corps = reponse.get_json()
    assert corps["etat"] == "invalidee"
    demande = corps["demande"]
    assert demande["type"] == "regenerer_police"
    assert (demande["police"], demande["nom"], demande["direction"]) == (
        1, "Enluminure", "Manuscrit médiéval enluminé.")
    assert demande["motif"] == "Lettres peu lisibles"
    assert demande["etat"] == "a_faire"

    liste = client.get("/api/titrages").get_json()
    assert [p["numero"] for p in liste["polices"]] == [2]
    assert liste["a_valider"] == 1
    assert client.get("/api/titrages/image/1/jeux.png").status_code == 404
    assert client.get("/api/titrages/image/2/jeux.png").status_code == 200
    assert (design / "appli_studio" / "maquette" / "img" / "titrage" / "1" / "jeux.png").is_file()

    demandes = client.get("/api/titrages/demandes").get_json()
    assert [d["id"] for d in demandes] == [demande["id"]]
    encore = client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee", "motif": "Toujours illisible"})
    assert encore.status_code == 200
    assert len(client.get("/api/titrages/demandes").get_json()) == 1


def test_retour_a_valider_quand_regeneration_fait(studio):
    client, _, _ = studio
    demande = client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee"}).get_json()["demande"]
    assert demande["motif"] == ""
    assert client.get("/api/titrages/image/1/jeux.png").status_code == 404

    reponse = client.post("/api/titrages/demande/etat", json={"id": demande["id"], "etat": "fait"})
    assert reponse.status_code == 200
    liste = client.get("/api/titrages").get_json()
    assert {p["numero"]: p["etat"] for p in liste["polices"]} == {1: "a_valider", 2: "a_valider"}
    assert liste["a_valider"] == 2
    assert client.get("/api/titrages/image/1/jeux.png").status_code == 200


def test_etat_police_motif_trop_long_et_police_inconnue(studio):
    client, _, donnees = studio
    assert client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee", "motif": "x" * 301}).status_code == 400
    assert client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee", "motif": 12}).status_code == 400
    assert client.get("/api/titrages").get_json()["a_valider"] == 2
    assert not (donnees / "titrages_etats.json").exists()
    assert client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "validee", "motif": "x" * 300}).status_code == 200
    assert client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "invalidee", "motif": "x" * 301}).status_code == 400
    assert client.post("/api/titrages/police/etat", json={
        "police": 99, "etat": "validee"}).status_code == 404
    assert client.post("/api/titrages/police/etat", json={
        "police": 1, "etat": "a_valider"}).status_code == 400
    assert client.post("/api/titrages/police/etat", json={
        "police": "1", "etat": "validee"}).status_code == 400
    assert client.post("/api/titrages/police/etat", json={}).status_code == 400
    assert client.post("/api/titrages/police/etat", json=["liste"]).status_code == 400
    assert client.post("/api/titrages/police/etat", data="x",
                       content_type="application/json").status_code == 400


def test_commandes_chat_session_titrages(monkeypatch, capsys):
    appels = []

    def appeler(url, corps=None):
        appels.append((url, corps))
        return [{"id": "x"}]

    monkeypatch.setattr(chat_session, "appeler", appeler)
    assert chat_session.main(["titrages", "demandes"]) == 0
    assert json.loads(capsys.readouterr().out) == [{"id": "x"}]
    assert chat_session.main(["titrages", "etat", "abc", "fait"]) == 0
    assert appels == [
        (f"{chat_session.RACINE}/titrages/demandes", None),
        (f"{chat_session.RACINE}/titrages/demande/etat", {"id": "abc", "etat": "fait"}),
    ]
