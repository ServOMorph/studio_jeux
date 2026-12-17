import pytest

from serveur import creer_app

CONSOLE = "playstation-3"
PARCOURS = "zombies-a-deux"
ETAPE = "verdict"


def faire_client(racine):
    registre = racine / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    app = creer_app(registre=registre, donnees=racine / "donnees",
                    commande_chat=["commande_absente"], racine=racine)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client


@pytest.fixture
def client(tmp_path):
    return faire_client(tmp_path)


def parcours_exemple(identifiant="test-parcours", titre="Parcours de test"):
    return {
        "id": identifiant,
        "titre": titre,
        "objectif": "Vérifier le dépôt d'un parcours complet.",
        "etapes": [
            {
                "id": "premier",
                "titre": "Première étape",
                "consigne": "Allumer la console.",
                "schema": {
                    "boites": [
                        {"id": "console", "texte": "Console", "x": 2, "y": 2},
                        {"id": "tv", "texte": "Téléviseur", "x": 8, "y": 2},
                    ],
                    "fleches": [{"de": "console", "vers": "tv", "texte": "HDMI"}],
                },
                "resultat": "a_faire",
                "note": "",
            },
            {
                "id": "second",
                "titre": "Seconde étape",
                "consigne": "Choisir le mode.",
                "resultat": "ok",
                "note": "déjà fait",
            },
        ],
    }


def test_lecture_par_defaut(client):
    reponse = client.get("/api/consoles")
    assert reponse.status_code == 200
    donnees = reponse.get_json()
    console = next(c for c in donnees["consoles"] if c["id"] == CONSOLE)
    assert console["nom"] == "PlayStation 3"
    parcours = next(p for p in console["parcours"] if p["id"] == PARCOURS)
    assert parcours["titre"] == "Jouer à deux aux zombies"
    assert [e["id"] for e in parcours["etapes"]] == ["jeu", "verdict", "ps4", "autre-jeu", "en-ligne"]
    assert all(e["resultat"] == "a_faire" for e in parcours["etapes"])
    verdict = next(e for e in parcours["etapes"] if e["id"] == ETAPE)
    assert {b["id"] for b in verdict["schema"]["boites"]} == {"jeu", "non", "ps4", "autre", "ligne"}


def test_resultat_etape_enregistre_et_relu(client, tmp_path):
    corps = {"console": CONSOLE, "parcours": PARCOURS, "etape": ETAPE,
             "resultat": "bloque", "note": "La manette 2 clignote seulement."}
    reponse = client.post("/api/consoles/etape", json=corps)
    assert reponse.status_code == 200
    assert reponse.get_json()["etape"]["resultat"] == "bloque"
    donnees = client.get("/api/consoles").get_json()
    console = next(c for c in donnees["consoles"] if c["id"] == CONSOLE)
    parcours = next(p for p in console["parcours"] if p["id"] == PARCOURS)
    etape = next(e for e in parcours["etapes"] if e["id"] == ETAPE)
    assert (etape["resultat"], etape["note"]) == ("bloque", "La manette 2 clignote seulement.")
    assert (tmp_path / "donnees" / "consoles.json").is_file()
    assert not list((tmp_path / "donnees").glob("*.tmp"))
    relu = faire_client(tmp_path).get("/api/consoles").get_json()
    console = next(c for c in relu["consoles"] if c["id"] == CONSOLE)
    parcours = next(p for p in console["parcours"] if p["id"] == PARCOURS)
    assert next(e for e in parcours["etapes"] if e["id"] == ETAPE)["resultat"] == "bloque"


def test_note_trop_longue_refusee(client):
    corps = {"console": CONSOLE, "parcours": PARCOURS, "etape": ETAPE,
             "resultat": "ok", "note": "x" * 501}
    assert client.post("/api/consoles/etape", json=corps).status_code == 400
    corps["note"] = "y" * 500
    assert client.post("/api/consoles/etape", json=corps).status_code == 200


def test_identifiant_inconnu_en_404(client):
    base = {"console": CONSOLE, "parcours": PARCOURS, "etape": ETAPE, "resultat": "ok", "note": ""}
    assert client.post("/api/consoles/etape", json={**base, "console": "inconnue"}).status_code == 404
    assert client.post("/api/consoles/etape", json={**base, "parcours": "inconnu"}).status_code == 404
    assert client.post("/api/consoles/etape", json={**base, "etape": "inconnue"}).status_code == 404
    assert client.post("/api/consoles/parcours", json={"console": "inconnue",
                                                       "parcours": parcours_exemple()}).status_code == 404


def test_depot_de_parcours(client):
    exemple = parcours_exemple()
    reponse = client.post("/api/consoles/parcours", json={"console": CONSOLE, "parcours": exemple})
    assert reponse.status_code == 201
    donnees = client.get("/api/consoles").get_json()
    console = next(c for c in donnees["consoles"] if c["id"] == CONSOLE)
    depose = next(p for p in console["parcours"] if p["id"] == "test-parcours")
    assert depose["titre"] == "Parcours de test"
    assert [e["id"] for e in depose["etapes"]] == ["premier", "second"]
    assert depose["etapes"][0]["schema"]["fleches"] == [{"de": "console", "vers": "tv", "texte": "HDMI"}]

    remplacement = parcours_exemple(titre="Parcours remplacé")
    remplacement["etapes"] = remplacement["etapes"][:1]
    assert client.post("/api/consoles/parcours", json={"console": CONSOLE,
                                                       "parcours": remplacement}).status_code == 201
    donnees = client.get("/api/consoles").get_json()
    console = next(c for c in donnees["consoles"] if c["id"] == CONSOLE)
    meme_id = [p for p in console["parcours"] if p["id"] == "test-parcours"]
    assert len(meme_id) == 1
    assert meme_id[0]["titre"] == "Parcours remplacé"
    assert [e["id"] for e in meme_id[0]["etapes"]] == ["premier"]


def test_schema_invalide_refuse(client):
    def avec_schema(schema):
        exemple = parcours_exemple()
        exemple["etapes"][0]["schema"] = schema
        return client.post("/api/consoles/parcours", json={"console": CONSOLE, "parcours": exemple}).status_code

    boite = {"id": "console", "texte": "Console", "x": 2, "y": 2}
    assert avec_schema({"boites": [{**boite, "x": 12}], "fleches": []}) == 400
    assert avec_schema({"boites": [{**boite, "y": -1}], "fleches": []}) == 400
    assert avec_schema({"boites": [{**boite, "x": "deux"}], "fleches": []}) == 400
    assert avec_schema({"boites": [boite, {**boite}], "fleches": []}) == 400
    assert avec_schema({"boites": [boite], "fleches": [{"de": "console", "vers": "absente", "texte": "x"}]}) == 400
    assert avec_schema({"boites": "non", "fleches": []}) == 400
    assert avec_schema({"boites": [boite], "fleches": [{"de": "console", "vers": "console", "texte": 3}]}) == 400


def test_corps_invalide_refuse(client):
    assert client.post("/api/consoles/etape", data="x", content_type="application/json").status_code == 400
    assert client.post("/api/consoles/etape", json={"console": CONSOLE}).status_code == 400
    assert client.post("/api/consoles/etape", json={
        "console": CONSOLE, "parcours": PARCOURS, "etape": ETAPE, "resultat": "fini", "note": ""
    }).status_code == 400
    assert client.post("/api/consoles/parcours", json={"console": CONSOLE, "parcours": {"id": "x"}}).status_code == 400
    assert client.post("/api/consoles/parcours", data="x", content_type="application/json").status_code == 400
