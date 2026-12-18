import json

from flask import Flask

from versions_assets import brancher_versions, resume


def preparer(tmp_path):
    image = tmp_path / "a" / "apercu.png"
    image.parent.mkdir()
    image.write_bytes(b"\x89PNG\r\n\x1a\n")
    secret = tmp_path / "secret.txt"
    secret.write_text("x", encoding="utf-8")
    fichier = tmp_path / "assets_versions.json"
    fichier.write_text(json.dumps({
        "Seul": [{"date": "2026-12-15T22:00:00", "modele": "inconnu", "dossier": "D:/p/20261215-Seul", "apercu": None}],
        "Double": [{"date": "2026-12-17T10:00:00", "modele": "gpt-6.1-terra", "dossier": "D:/p/b", "apercu": str(secret)},
                   {"date": "2026-12-16T10:00:00", "modele": "gpt-6.3-astra", "dossier": "D:/p/a", "apercu": str(image)}],
    }), encoding="utf-8")
    return fichier


def test_resume_trie_par_nombre_de_versions_puis_par_date(tmp_path):
    vue = resume(preparer(tmp_path))
    assert [a["nom"] for a in vue["assets"]] == ["Double", "Seul"]
    assert [v["modele"] for v in vue["assets"][0]["versions"]] == ["gpt-6.3-astra", "gpt-6.1-terra"]
    assert [v["apercu"] for v in vue["assets"][0]["versions"]] == [True, False]
    assert vue["assets"][1]["versions"][0]["source"] == "20261215-Seul"


def test_releve_absent_ou_illisible(tmp_path):
    assert resume(tmp_path / "absent.json")["assets"] == []
    (tmp_path / "faux.json").write_text("[1]", encoding="utf-8")
    assert resume(tmp_path / "faux.json")["assets"] == []


def test_apercu_servi_seulement_pour_une_image_du_releve(tmp_path):
    app = Flask(__name__)
    brancher_versions(app, preparer(tmp_path))
    c = app.test_client()
    assert c.get("/api/versions-assets").get_json()["assets"][0]["nom"] == "Double"
    assert c.get("/api/versions-assets/Double/1/apercu").status_code == 200
    assert c.get("/api/versions-assets/Double/0/apercu").status_code == 404
    assert c.get("/api/versions-assets/Seul/0/apercu").status_code == 404
    assert c.get("/api/versions-assets/Double/9/apercu").status_code == 404
    assert c.get("/api/versions-assets/Inconnu/0/apercu").status_code == 404
