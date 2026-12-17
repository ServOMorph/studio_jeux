import json
import re
from pathlib import Path

import pytest
from flask import Flask

from prompts import MODELES_DEPART, brancher_prompts


@pytest.fixture
def studio(tmp_path):
    donnees = tmp_path / "donnees"
    app = Flask(__name__)
    brancher_prompts(app, donnees)
    return app.test_client(), donnees


def test_modeles_de_depart_presents(studio):
    client, _ = studio
    reponse = client.get("/api/prompts")
    assert reponse.status_code == 200
    corps = reponse.get_json()
    assert corps["historique"] == []
    modeles = corps["modeles"]
    assert len(modeles) == len(MODELES_DEPART)
    ids = [m["id"] for m in modeles]
    assert ids == [
        "claude-plan-implementation",
        "images-4-propositions",
        "images-decliner",
        "brief-agent-code",
        "recherche-documentaire",
    ]
    for modele in modeles:
        assert modele["nom"] and modele["destinataire"] and modele["description"]
        assert modele["gabarit"].strip()
        assert len(modele["gabarit"]) <= 8000
        cles = {champ["cle"] for champ in modele["champs"]}
        for champ in modele["champs"]:
            assert set(champ) == {"cle", "libelle", "aide", "defaut", "long"}
            assert isinstance(champ["long"], bool)
        for cle in re.findall(r"\{\{([A-Za-z0-9_-]+)\}\}", modele["gabarit"]):
            assert cle in cles


def test_fichier_donnees_livre():
    donnees = Path(__file__).resolve().parents[1] / "donnees"
    valeur = json.loads((donnees / "prompts.json").read_text(encoding="utf-8"))
    assert [m["id"] for m in valeur["modeles"]] == [m["id"] for m in MODELES_DEPART]
    app = Flask(__name__)
    brancher_prompts(app, donnees)
    corps = app.test_client().get("/api/prompts").get_json()
    assert [m["id"] for m in corps["modeles"]] == [m["id"] for m in MODELES_DEPART]


def test_modeles_de_depart_composables(studio):
    client, _ = studio
    modeles = client.get("/api/prompts").get_json()["modeles"]
    for modele in modeles:
        reponse = client.post("/api/prompts/composer", json={"modele": modele["id"], "valeurs": {}})
        assert reponse.status_code == 200, modele["id"]
        corps = reponse.get_json()
        assert corps["inconnus"] == []
        assert "{{" not in corps["texte"]
        assert corps["texte"].strip()


def test_composition_remplacement_defaut_et_inconnu(studio):
    client, _ = studio
    reponse = client.post("/api/prompts/composer", json={
        "modele": "claude-plan-implementation",
        "valeurs": {"sujet": "Application de recettes", "application": "Web locale", "regles": "Rester simple"}
    })
    assert reponse.status_code == 200
    corps = reponse.get_json()
    texte = corps["texte"]
    assert "Sujet : Application de recettes" in texte
    assert "Web locale" in texte
    assert "Rester simple" in texte
    assert "Poser les questions une par une" in texte
    assert "{{sujet}}" not in texte and "{{application}}" not in texte
    assert corps["inconnus"] == []
    assert corps["entree"]["modele"] == "claude-plan-implementation"
    assert corps["entree"]["valeurs"]["sujet"] == "Application de recettes"

    creation = client.post("/api/prompts/modele", json={
        "nom": "Avec inconnu",
        "destinataire": "Test",
        "gabarit": "Bonjour {{nom}}, voici {{absent}}.",
        "champs": [{"cle": "nom", "libelle": "Nom", "aide": "", "defaut": "", "long": False}]
    })
    assert creation.status_code == 200
    identifiant = creation.get_json()["modele"]["id"]
    reponse = client.post("/api/prompts/composer", json={
        "modele": identifiant, "valeurs": {"nom": "Nino"}
    })
    assert reponse.status_code == 200
    corps = reponse.get_json()
    assert corps["texte"] == "Bonjour Nino, voici {{absent}}."
    assert corps["inconnus"] == ["absent"]


def test_historique_borne_a_100(studio):
    client, donnees = studio
    for rang in range(105):
        reponse = client.post("/api/prompts/composer", json={
            "modele": "brief-agent-code", "valeurs": {"objectif": f"Objectif {rang}"}
        })
        assert reponse.status_code == 200
    corps = client.get("/api/prompts").get_json()
    historique = corps["historique"]
    assert len(historique) == 100
    assert "Objectif 5" in historique[0]["texte"]
    assert "Objectif 104" in historique[-1]["texte"]
    fichier = json.loads((donnees / "prompts.json").read_text(encoding="utf-8"))
    assert len(fichier["historique"]) == 100
    assert not list(donnees.glob("*.tmp"))


def test_creation_modification_suppression_modele(studio):
    client, donnees = studio
    creation = client.post("/api/prompts/modele", json={
        "nom": "Mon modèle spécial",
        "destinataire": "Un ami",
        "description": "Essai",
        "gabarit": "Fais {{chose}} pour {{cible}}.",
        "champs": [{"cle": "chose", "libelle": "Chose", "aide": "", "defaut": "ceci", "long": False}]
    })
    assert creation.status_code == 200
    modele = creation.get_json()["modele"]
    assert modele["id"] == "mon-modele-special"
    assert [c["cle"] for c in modele["champs"]] == ["chose"]
    assert modele["champs"][0]["libelle"] == "Chose"

    modification = client.post("/api/prompts/modele", json={
        "id": modele["id"],
        "nom": "Mon modèle spécial",
        "destinataire": "Un ami",
        "description": "Essai modifié",
        "gabarit": "Fais {{chose}}.",
        "champs": [{"cle": "chose", "libelle": "Chose", "aide": "", "defaut": "autre", "long": False}]
    })
    assert modification.status_code == 200
    modifie = modification.get_json()["modele"]
    assert modifie["description"] == "Essai modifié"
    assert modifie["gabarit"] == "Fais {{chose}}."
    assert len(modifie["champs"]) == 1
    liste = client.get("/api/prompts").get_json()["modeles"]
    assert sum(1 for m in liste if m["id"] == modele["id"]) == 1

    par_nom = client.post("/api/prompts/modele", json={
        "nom": "Mon modèle spécial", "destinataire": "Un ami", "description": "Encore", "gabarit": "Simple."
    })
    assert par_nom.status_code == 200
    assert par_nom.get_json()["modele"]["id"] == "mon-modele-special"
    assert par_nom.get_json()["modele"]["description"] == "Encore"

    suppression = client.post("/api/prompts/modele/supprimer", json={"id": modele["id"]})
    assert suppression.status_code == 200
    assert suppression.get_json()["ok"] is True
    ids = [m["id"] for m in client.get("/api/prompts").get_json()["modeles"]]
    assert modele["id"] not in ids
    assert len(ids) == len(MODELES_DEPART)
    assert not list(donnees.glob("*.tmp"))


def test_gabarit_trop_long_refuse(studio):
    client, _ = studio
    trop = client.post("/api/prompts/modele", json={
        "nom": "Trop long", "destinataire": "Test", "gabarit": "x" * 8001
    })
    assert trop.status_code == 400
    limite = client.post("/api/prompts/modele", json={
        "nom": "Limite", "destinataire": "Test", "gabarit": "x" * 8000
    })
    assert limite.status_code == 200
    ids = [m["id"] for m in client.get("/api/prompts").get_json()["modeles"]]
    assert "trop-long" not in ids and "limite" in ids


def test_modele_inconnu_en_404(studio):
    client, _ = studio
    assert client.post("/api/prompts/composer", json={"modele": "inconnu", "valeurs": {}}).status_code == 404
    assert client.post("/api/prompts/modele", json={
        "id": "inconnu", "nom": "X", "destinataire": "Y", "gabarit": "Z"
    }).status_code == 404
    assert client.post("/api/prompts/modele/supprimer", json={"id": "inconnu"}).status_code == 404


def test_entrees_invalides_refusees(studio):
    client, _ = studio
    assert client.post("/api/prompts/composer", json={"modele": "brief-agent-code", "valeurs": ["x"]}).status_code == 400
    assert client.post("/api/prompts/composer", json={"modele": "brief-agent-code", "valeurs": {"objectif": 12}}).status_code == 400
    assert client.post("/api/prompts/composer", json={"modele": "", "valeurs": {}}).status_code == 400
    assert client.post("/api/prompts/composer", json=["x"]).status_code == 400
    assert client.post("/api/prompts/modele", json={"nom": "", "destinataire": "X", "gabarit": "Y"}).status_code == 400
    assert client.post("/api/prompts/modele", json={"nom": "X", "destinataire": "Y", "gabarit": "   "}).status_code == 400
    assert client.post("/api/prompts/modele", json={"nom": "X", "destinataire": "Y", "gabarit": "Z", "champs": "non"}).status_code == 400
    assert client.post("/api/prompts/modele", json={
        "nom": "X", "destinataire": "Y", "gabarit": "Z",
        "champs": [{"cle": "Mauvaise", "libelle": "M", "aide": "", "defaut": "", "long": False}]
    }).status_code == 400
    assert client.post("/api/prompts/modele/supprimer", json={"id": "Mauvais"}).status_code == 400
    assert client.post("/api/prompts/modele/supprimer", json={}).status_code == 400
    assert client.post("/api/prompts/modele/supprimer", json=["x"]).status_code == 400


def test_persistance_et_fichier_donnees(studio):
    client, donnees = studio
    assert not (donnees / "prompts.json").exists()
    creation = client.post("/api/prompts/modele", json={
        "nom": "Persistant", "destinataire": "Test", "gabarit": "Salut {{qui}}."
    })
    assert creation.status_code == 200
    assert (donnees / "prompts.json").is_file()
    client.post("/api/prompts/composer", json={"modele": "persistant", "valeurs": {"qui": "Nino"}})

    app = Flask(__name__)
    brancher_prompts(app, donnees)
    second = app.test_client()
    corps = second.get("/api/prompts").get_json()
    assert any(m["id"] == "persistant" for m in corps["modeles"])
    assert len(corps["historique"]) == 1
    assert corps["historique"][0]["texte"] == "Salut Nino."
