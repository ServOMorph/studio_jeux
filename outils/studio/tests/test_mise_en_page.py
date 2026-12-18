import json
import re
from pathlib import Path

import pytest
from flask import Flask

import serveur
from mise_en_page import COMMUNS, ECRANS, EDITABLES, OBJETS_ENTETE, PROPRES, brancher_mise_en_page

ICI = Path(__file__).resolve().parents[1]
VIDE = {"version": 1, "ecrans": {}, "theme": {}}


def document(ecrans=None, **autres):
    return {"version": 1, "ecrans": ecrans or {}, "theme": {}, **autres}


def nouveau_client(donnees):
    app = Flask(__name__)
    brancher_mise_en_page(app, donnees)
    return app.test_client()


@pytest.fixture
def studio(tmp_path):
    donnees = tmp_path / "donnees"
    return nouveau_client(donnees), donnees / "mise_en_page.json"


def test_lecture_sans_fichier(studio):
    client, fichier = studio
    corps = client.get("/api/mise_en_page").get_json()
    assert corps["reglages"] == VIDE
    assert "erreur" not in corps
    assert corps["catalogue"]["ecrans"] == EDITABLES
    assert corps["catalogue"]["entete"] == list(OBJETS_ENTETE)
    assert list(EDITABLES)[0] == "entete"
    assert corps["catalogue"]["communs"] == COMMUNS
    assert corps["catalogue"]["propres"] == PROPRES
    assert corps["bornes"]["largeur"] == [0.01, 1, 4]
    assert not fichier.parent.exists()


def test_enregistrement_normalise_et_relu(studio):
    client, fichier = studio
    envoye = document({"jeux": {"chat": {"x": 0.012345, "largeur": 0.2, "pile": 3, "texte": 18.04,
                                         "opacite": 0.555, "masque": True}}},
                      theme={"creme": "#FADBA4", "police": "Arial"})
    reponse = client.post("/api/mise_en_page", json=envoye)
    assert reponse.status_code == 200
    reglages = reponse.get_json()["reglages"]
    assert reglages["ecrans"]["jeux"]["chat"] == {
        "x": round(0.012345, 4), "largeur": 0.2, "pile": 3, "texte": 18.0,
        "opacite": round(0.555, 2), "masque": True}
    assert reglages["theme"] == {"creme": "#fadba4", "police": "Arial"}
    assert json.loads(fichier.read_text(encoding="utf-8")) == reglages
    assert not list(fichier.parent.glob("*.tmp"))
    assert nouveau_client(fichier.parent).get("/api/mise_en_page").get_json()["reglages"] == reglages


@pytest.mark.parametrize("envoye", [
    document({"inconnu": {"chat": {"x": 0}}}),
    document({"jeux": {"xyz": {"x": 0}}}),
    document({"jeux": {"monde": {"x": 0}}}),
    document({"jeux": {"chat": {"rotation": 1}}}),
    document({"jeux": {"chat": {"largeur": 0}}}),
    document({"jeux": {"chat": {"largeur": 1.01}}}),
    document({"jeux": {"chat": {"x": -1.01}}}),
    document({"jeux": {"chat": {"x": True}}}),
    document({"jeux": {"chat": {"x": "0.5"}}}),
    document({"jeux": {"chat": {"x": 10 ** 400}}}),
    document({"jeux": {"chat": {"pile": 1.5}}}),
    document({"jeux": {"chat": {"masque": False}}}),
    document({"entete": {"logo": {"texte": 20}}}),
    document({"jeux": {"chat": 3}}),
    document({"jeux": []}),
    document(theme={"or": "#12345"}),
    document(theme={"or": "red"}),
    document(theme={"or": "#GGGGGG"}),
    document(theme={"or": "url(x)"}),
    document(theme={"police": "Comic Sans MS"}),
    document(theme={"ombre": "#000000"}),
    document(autre=1),
    {"version": 2, "ecrans": {}},
    {"version": True, "ecrans": {}},
    {"ecrans": {}},
    ["liste"],
])
def test_refus_sans_toucher_au_fichier(studio, envoye):
    client, fichier = studio
    assert client.post("/api/mise_en_page", json=document({"jeux": {"chat": {"x": 0.1}}})).status_code == 200
    avant = fichier.read_bytes()
    reponse = client.post("/api/mise_en_page", json=envoye)
    assert reponse.status_code == 400
    assert reponse.get_json()["erreur"]
    assert fichier.read_bytes() == avant


@pytest.mark.parametrize("brut", [
    '{"version":1,"ecrans":{"jeux":{"chat":{"x":NaN}}}}',
    '{"version":1,"ecrans":{"jeux":{"chat":{"x":Infinity}}}}',
    "pas du json",
])
def test_refus_json_brut(studio, brut):
    client, fichier = studio
    assert client.post("/api/mise_en_page", data=brut, content_type="application/json").status_code == 400
    assert not fichier.exists()


def test_bornes_exactes(studio):
    client, _ = studio
    envoye = document({"jeux": {"chat": {"x": -1, "y": 1, "largeur": 0.01, "hauteur": 1, "pile": 50}}})
    reponse = client.post("/api/mise_en_page", json=envoye)
    assert reponse.status_code == 200
    assert reponse.get_json()["reglages"]["ecrans"] == envoye["ecrans"]


def test_masquage_objet(studio):
    client, _ = studio
    reponse = client.post("/api/mise_en_page", json=document({"jeux": {"chat": {"masque": True}}}))
    assert reponse.status_code == 200
    assert reponse.get_json()["reglages"]["ecrans"] == {"jeux": {"chat": {"masque": True}}}
    assert client.get("/api/mise_en_page").get_json()["reglages"]["ecrans"]["jeux"]["chat"] == {"masque": True}


def test_pile_objet(studio):
    client, fichier = studio
    assert client.post("/api/mise_en_page", json=document({"jeux": {"chat": {"pile": 3}}})).get_json()["reglages"]["ecrans"]["jeux"]["chat"] == {"pile": 3}
    assert client.post("/api/mise_en_page", json=document({"jeux": {"chat": {"pile": 0}}})).status_code == 400
    assert client.post("/api/mise_en_page", json=document({"jeux": {"chat": {"pile": 51}}})).status_code == 400
    assert json.loads(fichier.read_text(encoding="utf-8"))["ecrans"]["jeux"]["chat"] == {"pile": 3}


@pytest.mark.parametrize("ecran", sorted(ECRANS))
def test_refus_barre_et_contenu_masques_ensemble(studio, ecran):
    client, fichier = studio
    reponse = client.post("/api/mise_en_page", json=document({ecran: {"barre": {"masque": True}, "contenu": {"masque": True}}}))
    assert reponse.status_code == 400
    assert "barre" in reponse.get_json()["erreur"].lower()
    assert not fichier.exists()
    assert client.post("/api/mise_en_page", json=document({ecran: {"barre": {"masque": True}}})).status_code == 200


def test_objets_et_ecrans_vides_retires(studio):
    client, _ = studio
    reponse = client.post("/api/mise_en_page", json=document({"jeux": {"chat": {}}, "tests": {}}))
    assert reponse.get_json()["reglages"] == VIDE


def test_reinitialiser(studio):
    client, _ = studio
    client.post("/api/mise_en_page", json=document(
        {"jeux": {"chat": {"x": 0.1}, "version": {"y": 0.1}}, "tests": {"chat": {"x": 0.2}}},
        theme={"or": "#000000"}))

    def remettre(**corps):
        return client.post("/api/mise_en_page/reinitialiser", json=corps)

    assert set(remettre(portee="objet", ecran="jeux", objet="chat").get_json()["reglages"]["ecrans"]["jeux"]) == {"version"}
    assert remettre(portee="objet", ecran="jeux", objet="chat").status_code == 200
    assert set(remettre(portee="ecran", ecran="jeux").get_json()["reglages"]["ecrans"]) == {"tests"}
    assert remettre(portee="ecran", ecran="xyz").status_code == 404
    assert remettre(portee="objet", ecran="jeux", objet="monde").status_code == 404
    assert remettre(portee="ecran").status_code == 404
    assert remettre(portee="monde").status_code == 400
    assert client.post("/api/mise_en_page/reinitialiser", json=["tout"]).status_code == 400
    assert remettre(portee="tout").get_json()["reglages"] == VIDE


def test_fichier_invalide_non_reecrit(studio):
    client, fichier = studio
    fichier.parent.mkdir(parents=True)
    for contenu in ("{pas du json", json.dumps(document({"jeux": {"xyz": {"x": 0}}}))):
        fichier.write_text(contenu, encoding="utf-8")
        corps = client.get("/api/mise_en_page").get_json()
        assert corps["reglages"] == VIDE
        assert "illisibles" in corps["erreur"]
        assert fichier.read_text(encoding="utf-8") == contenu


def test_catalogue_annote_dans_l_interface():
    sources = [ICI / "web" / "index.html", *(ICI / "web").glob("*.js")]
    texte = "\n".join(f.read_text(encoding="utf-8") for f in sources if f.name != "mise_en_page.js")
    identifiants = set(COMMUNS).union(*PROPRES.values())
    for identifiant in sorted(identifiants):
        assert re.fullmatch(r"[a-z0-9-]{1,32}", identifiant)
        assert f'data-ui="{identifiant}"' in texte or f"dataset.ui = '{identifiant}'" in texte, identifiant


def test_page_connue_du_studio(tmp_path):
    assert serveur.PAGES["miseenpage"] == "Mise en page"
    assert set(ECRANS) == set(serveur.PAGES) - {"miseenpage"}
    app = serveur.creer_app(donnees=tmp_path / "donnees", dossier_sorties=tmp_path / "sorties")
    client = app.test_client()
    entetes = {"Host": "127.0.0.1:4100"}
    assert client.post("/api/chat/lu", json={"ecran": "miseenpage"}, headers=entetes).status_code == 200
    assert client.get("/api/mise_en_page", headers=entetes).status_code == 200
    assert client.get("/api/mise_en_page", headers={"Host": "ailleurs"}).status_code == 403


def test_entete_regle_une_fois_pour_tous_les_onglets(studio):
    client, _ = studio
    envoye = document({"entete": {"logo": {"x": 0.02}, "titre": {"texte": 30}},
                       "videos": {"logo": {"x": 0.5}, "titre": {"texte": 12}, "chat": {"x": 0.1}}})
    reglages = client.post("/api/mise_en_page", json=envoye).get_json()["reglages"]
    assert reglages["ecrans"] == {"entete": {"logo": {"x": 0.02}, "titre": {"texte": 30.0}}, "videos": {"chat": {"x": 0.1}}}
    assert client.post("/api/mise_en_page", json=document({"entete": {"chat": {"x": 0.1}}})).status_code == 400
    remis = client.post("/api/mise_en_page/reinitialiser", json={"portee": "objet", "ecran": "entete", "objet": "logo"})
    assert remis.get_json()["reglages"]["ecrans"]["entete"] == {"titre": {"texte": 30.0}}
    assert client.post("/api/mise_en_page/reinitialiser", json={"portee": "objet", "ecran": "jeux", "objet": "logo"}).status_code == 404

