import pytest
from playwright.sync_api import sync_playwright

import parcours_auto

PAGE = """<style>
body{margin:0}.app{position:relative;width:400px;height:300px;overflow:clip}
.boite{width:200px;height:100px;overflow:hidden}.long{height:5000px;width:50px}
</style><div class="app">%s</div>"""


@pytest.fixture(scope="module")
def page():
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        yield navigateur.new_page(viewport={"width": 800, "height": 600})
        navigateur.close()


def debords(page, contenu):
    page.set_content(PAGE % contenu)
    return page.evaluate(parcours_auto.DEBORD_JS)


def test_contenu_dans_le_cadre(page):
    assert debords(page, '<p id="ok">texte</p>') == []


def test_debordement_reel_signale(page):
    assert "div#large" in debords(page, '<div id="large" style="width:900px;height:20px">x</div>')


def test_details_replie_ignore(page):
    assert debords(page, '<details><summary>liste</summary><ul class="long"><li>a</li></ul></details>') == []


def test_details_ouvert_signale(page):
    assert "ul.long" in debords(page, '<details open><summary>liste</summary><ul class="long"><li>a</li></ul></details>')


def test_contenu_rogne_par_un_parent_ignore(page):
    assert debords(page, '<div class="boite"><div class="long">x</div></div>') == []


def test_parent_rogneur_hors_cadre_signale(page):
    assert "div.boite" in debords(page, '<div class="boite" style="margin-left:300px"><div class="long">x</div></div>')


def test_lecture_video_interrompue_ignoree():
    assert parcours_auto.lecture_interrompue("media", "net::ERR_ABORTED")
    assert not parcours_auto.lecture_interrompue("media", "net::ERR_CONNECTION_REFUSED")
    assert not parcours_auto.lecture_interrompue("fetch", "net::ERR_ABORTED")
    assert not parcours_auto.lecture_interrompue("media", None)
