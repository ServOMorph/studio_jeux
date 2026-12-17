import json

import serveur


def test_image_manquante_donne_un_champ_vide(tmp_path, monkeypatch):
    (tmp_path / "capture-a.jpg").write_bytes(b"x")
    monkeypatch.setattr(serveur, "IMAGES", tmp_path)
    assert serveur.image_presente("capture-a.jpg") == "capture-a.jpg"
    assert serveur.image_presente("capture-absente.jpg") == ""
    assert serveur.image_presente("") == ""


def test_registre_pointe_les_captures():
    projets = json.loads((serveur.ICI / "projets.json").read_text(encoding="utf-8"))["projets"]
    attendu = {p["id"]: f"capture-{p['id']}.jpg" for p in projets}
    attendu.update(ia_life="", loomkeeper_v3="")
    assert {p["id"]: p["image"] for p in projets} == attendu


def test_nom_titre_et_navigation():
    page = (serveur.ICI / "web" / "index.html").read_text(encoding="utf-8")
    assert "<title>C-Studio</title>" in page and 'alt="C-Studio"' in page
    assert "Studio Jeux" not in page and "STUDIO JEUX" not in page and 'class="tab' not in page
    for nom in ("jeux", "tests", "equipe", "studio", "assets", "design"):
        assert f'<button data-page="{nom}" title=' in page
