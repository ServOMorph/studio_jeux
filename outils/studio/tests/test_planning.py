from pathlib import Path

import pytest
from flask import Flask

import mise_en_page
import serveur
from planning import brancher_planning

ROADMAP = (
    "# Roadmap dynamique\n\n"
    "## En cours\n- tranche 30 en cours\n\n"
    "## Cap\nIntroduction du cap.\n\n"
    "- Mardi 2026-12-22 : tout le studio opérationnel\n\n"
    "## Terminé\n- ancienne tâche\n"
)


@pytest.fixture
def studio(tmp_path):
    racine = tmp_path / "racine"
    racine.mkdir()
    app = Flask(__name__)
    brancher_planning(app, racine)
    return app.test_client(), racine


def test_roadmap_absente(studio):
    client, _ = studio
    reponse = client.get("/api/planning")
    assert reponse.status_code == 200
    assert reponse.get_json() == {"sections": [], "erreur": "roadmap absente"}


def test_sections_elements_et_paragraphe(studio):
    client, racine = studio
    (racine / "roadmap_dynamique.md").write_text(ROADMAP, encoding="utf-8")
    reponse = client.get("/api/planning")
    assert reponse.status_code == 200
    corps = reponse.get_json()
    assert corps["plafond"] == 150
    assert corps["lignes"] == len(ROADMAP.splitlines())
    assert corps["modifie"]
    titres = [section["titre"] for section in corps["sections"]]
    assert titres == ["En cours", "Cap", "Terminé"]
    en_cours, cap, termine = corps["sections"]
    assert en_cours["cle"] == "en-cours"
    assert en_cours["elements"] == ["tranche 30 en cours"]
    assert en_cours["texte"] == ""
    assert cap["elements"] == ["Mardi 2026-12-22 : tout le studio opérationnel"]
    assert "Introduction du cap." in cap["texte"]
    assert termine["elements"] == ["ancienne tâche"]


def test_tableau_markdown_conserve(studio):
    client, racine = studio
    contenu = "## Boîte d'entrée\n| Colonne | Valeur |\n|---|---|\n| a | b |\n"
    (racine / "roadmap_dynamique.md").write_text(contenu, encoding="utf-8")
    corps = client.get("/api/planning").get_json()
    section = corps["sections"][0]
    assert section["titre"] == "Boîte d'entrée"
    assert section["cle"] == "boite-d-entree"
    assert "| Colonne | Valeur |" in section["texte"]
    assert "|---|---|" in section["texte"]
    assert "| a | b |" in section["texte"]


def test_nombre_de_lignes(studio):
    client, racine = studio
    (racine / "roadmap_dynamique.md").write_text("## Cap\n- a\n- b\n- c\n", encoding="utf-8")
    corps = client.get("/api/planning").get_json()
    assert corps["lignes"] == 4
    assert corps["plafond"] == 150


def test_hote_refuse_et_lecture_seule(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    app = serveur.creer_app(registre=registre, donnees=tmp_path / "donnees",
                            commande_chat=["commande_absente"], racine=tmp_path)
    client = app.test_client()
    entetes = {"Host": "127.0.0.1:4100"}
    assert client.get("/api/planning", headers=entetes).status_code == 200
    assert client.get("/api/planning", headers={"Host": "ailleurs"}).status_code == 403
    assert client.post("/api/planning", headers=entetes, json={"x": 1}).status_code in (404, 405)
    assert client.put("/api/planning", headers=entetes).status_code in (404, 405)


def test_pages_declarees():
    assert "planning" in serveur.PAGES
    assert serveur.PAGES["planning"] == "Planning"
    assert "planning" in mise_en_page.ECRANS
    assert "planning" in mise_en_page.PROPRES
    assert "panneau" in mise_en_page.PROPRES["planning"]
