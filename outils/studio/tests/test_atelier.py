import json
import re
from pathlib import Path

import pytest
from flask import Flask
from PIL import Image

from atelier import brancher_atelier
from test_assets import ecrire, glb_triangle

ATELIER_JS = Path(__file__).resolve().parents[1] / "web" / "atelier.js"
ATELIER_CSS = Path(__file__).resolve().parents[1] / "web" / "atelier.css"


@pytest.fixture
def client(tmp_path):
    source = tmp_path / "source"
    ecrire(source / "art" / "LICENSE.txt", "CC0")
    glb_triangle(source / "art" / "forme.glb")
    ecrire(source / "art" / "lame.gltf", json.dumps({"buffers": [{"uri": "lame.bin"}], "images": [{"uri": "../../secret.png"}]}))
    ecrire(source / "art" / "lame.bin", "bin")
    ecrire(tmp_path / "secret.png", "secret")
    Image.new("RGBA", (8, 4), (200, 100, 50, 255)).save(source / "art" / "heros.png")
    app = Flask(__name__)
    brancher_atelier(app, {"source": {"dossier": str(source)}}, tmp_path / "donnees")
    return app.test_client(), tmp_path


def lire(web, **parametres):
    return web.get("/api/atelier/source", query_string=parametres).get_json()


def ident(web, nom, categorie="3d"):
    return next(a["id"] for a in lire(web, categorie=categorie, texte=nom)["elements"])


def test_recherche_et_filtres(client):
    web, _ = client
    assert [a["nom"] for a in lire(web)["elements"]] == ["forme.glb", "lame.gltf"]
    assert lire(web, texte="art forme")["total"] == 1
    assert lire(web, licence="restreint")["total"] == 0 and lire(web, format="gltf")["total"] == 1
    page = lire(web, par_page=1, page=2)
    assert (page["pages"], page["elements"][0]["nom"], page["dossiers"]) == (2, "lame.gltf", ["art"])
    assert web.get("/api/atelier/autre").status_code == 404
    assert web.get("/api/atelier/source", query_string={"categorie": "x"}).status_code == 400


def test_modele_et_dependances_limites_au_projet(client):
    web, _ = client
    lame = ident(web, "lame")
    reponse = web.get(f"/api/atelier/source/modele/{ident(web, 'forme')}")
    assert reponse.data.startswith(b"glTF") and reponse.headers["Content-Security-Policy"].startswith("sandbox")
    reponse.close()
    dependance = lambda uri: web.get(f"/api/atelier/source/modele/{lame}/dependance", query_string={"uri": uri})
    reponse = dependance("lame.bin")
    assert reponse.data == b"bin"
    reponse.close()
    for uri in ("../../secret.png", "LICENSE.txt", ""):
        assert dependance(uri).status_code == 409
    assert web.get("/api/atelier/source/modele/inconnu").status_code == 409


def test_variante_3d_retrouvee_puis_supprimee(client):
    web, tmp = client
    avant = (tmp / "source" / "art" / "forme.glb").read_bytes()
    reglage = {"teinte": "#FF0000", "echelle": 2, "rotation": [0, 90, 0], "animation": "", "vitesse": 1}
    corps = {"asset": ident(web, "forme"), "nom": "  Grande   rouge ", "reglage": reglage}
    variante = web.post("/api/atelier/source/variantes", json=corps).get_json()
    assert variante["nom"] == "Grande rouge" and variante["reglage"]["teinte"] == "#ff0000"
    web.post("/api/atelier/source/variantes", json={**corps, "nom": "Revue", "variante": variante["id"]})
    assert [v["nom"] for v in web.get("/api/atelier/source/variantes").get_json()["variantes"]] == ["Revue"]
    for mauvais in ({**corps, "nom": ""}, {**corps, "reglage": {**reglage, "echelle": 0}},
                    {**corps, "reglage": {**reglage, "teinte": "rouge"}}, {**corps, "asset": "x"}):
        assert web.post("/api/atelier/source/variantes", json=mauvais).status_code == 409
    assert web.delete(f"/api/atelier/source/variantes/{variante['id']}").status_code == 200
    assert web.get("/api/atelier/source/variantes").get_json()["variantes"] == []
    assert (tmp / "source" / "art" / "forme.glb").read_bytes() == avant


def test_copie_2d_recadree_teintee_redimensionnee(client):
    web, tmp = client
    source = tmp / "source" / "art" / "heros.png"
    avant = source.read_bytes()
    reglage = {"recadrage": {"x": 2, "y": 0, "l": 4, "h": 4}, "teinte": "#ff0000", "largeur": 8, "hauteur": 8}
    corps = {"asset": ident(web, "heros", "2d"), "nom": "Héros rouge", "reglage": reglage}
    variante = web.post("/api/atelier/source/variantes", json=corps).get_json()
    reponse = web.get(f"/api/atelier/source/variantes/{variante['id']}/copie?telecharger=1")
    assert "attachment" in reponse.headers["Content-Disposition"]
    reponse.close()
    with Image.open(tmp / "donnees" / "atelier" / "copies" / "source" / f"{variante['id']}.png") as copie:
        assert copie.size == (8, 8) and copie.getpixel((0, 0)) == (200, 0, 0, 255)
    dehors = {**corps, "reglage": {**reglage, "recadrage": {"x": 6, "y": 0, "l": 4, "h": 4}}}
    assert web.post("/api/atelier/source/variantes", json=dehors).status_code == 409
    assert source.read_bytes() == avant
    web.delete(f"/api/atelier/source/variantes/{variante['id']}")
    assert web.get(f"/api/atelier/source/variantes/{variante['id']}/copie").status_code == 404


def test_onglet_versions_dans_atelier():
    source = ATELIER_JS.read_text(encoding="utf-8")
    onglets = next(ligne for ligne in source.splitlines() if ligne.startswith("const ONGLETS"))
    assert re.findall(r"'?(\w+)'?: '[^']+'", onglets) == ["3d", "2d", "son", "variantes", "versions"]
    assert "'Versions'" in onglets
    assert "/api/versions-assets" in source


def test_versions_rail_pagine_et_filtre_sans_defilement():
    source = ATELIER_JS.read_text(encoding="utf-8")
    assert "VERSIONS_PAR_PAGE = 12" in source
    assert 'data-at="version-asset"' in source
    assert "bouton('version-page'" in source
    assert "data-at=\"version-filtre\"" in source
    assert "Plusieurs versions seulement" in source
    assert "versionAsset: null" in source and "versionPage: 1" in source and "versionMulti: true" in source
    css = ATELIER_CSS.read_text(encoding="utf-8")
    regles = [ligne for ligne in css.splitlines() if ".at-versions" in ligne]
    assert regles and all("overflow:auto" not in ligne for ligne in regles)
    assert any(ligne.startswith("#assets-page>.at-versions{") for ligne in regles)
