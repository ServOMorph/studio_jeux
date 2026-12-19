from html.parser import HTMLParser

import pytest

import mise_en_page
from serveur import creer_app

GROUPES = [
    ("jeux", ["jeux", "tests", "consoles"]),
    ("creation", ["assets", "design", "titrage", "videos", "radio"]),
    ("agents", ["orchestrateur", "equipe", "rd", "prompts"]),
    ("pilotage", ["planning", "studio"]),
    ("reglages", ["miseenpage", "manette"]),
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.noeuds = []
        self.pile = []
        self.textes = {}

    def handle_starttag(self, tag, attrs):
        attributs = dict(attrs)
        noeud = {"tag": tag, "attrs": attributs, "parent": self.pile[-1] if self.pile else None,
                 "texte": ""}
        self.noeuds.append(noeud)
        if tag not in ("img", "meta", "link", "input", "br", "hr"):
            self.pile.append(noeud)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.pile and self.pile[-1]["tag"] == tag and tag not in ("img", "meta", "link", "input", "br", "hr"):
            self.pile.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.pile) - 1, -1, -1):
            if self.pile[i]["tag"] == tag:
                self.pile = self.pile[:i]
                return

    def handle_data(self, data):
        if self.pile:
            self.pile[-1]["texte"] += data


def ancetre(noeud, condition):
    parent = noeud["parent"]
    while parent:
        if condition(parent):
            return parent
        parent = parent["parent"]
    return None


def contient(ancetre_noeud, noeud):
    parent = noeud["parent"]
    while parent:
        if parent is ancetre_noeud:
            return True
        parent = parent["parent"]
    return False


@pytest.fixture(scope="module")
def page():
    app = creer_app()
    reponse = app.test_client().get("/")
    assert reponse.status_code == 200
    parseur = Page()
    parseur.feed(reponse.get_data(as_text=True))
    return parseur


def barre(page):
    return next(n for n in page.noeuds if n["tag"] == "aside" and n["attrs"].get("data-ui") == "barre")


def sous_onglets(page):
    return next(n for n in page.noeuds if n["tag"] == "nav" and n["attrs"].get("data-ui") == "sous-onglets")


def boutons(page, conteneur):
    return [n for n in page.noeuds if n["tag"] == "button" and contient(conteneur, n)]


def test_menu_lateral_cinq_groupes(page):
    menu = barre(page)
    assert "side" in menu["attrs"].get("class", "").split()
    boutons_menu = boutons(page, menu)
    assert len(boutons_menu) == 5
    assert [b["attrs"].get("data-groupe") for b in boutons_menu] == [g for g, _ in GROUPES]
    assert all("data-page" not in b["attrs"] for b in boutons_menu)
    for bouton in boutons_menu:
        libelle = next(n for n in page.noeuds if n["tag"] == "span"
                       and "repli" in n["attrs"].get("class", "").split() and contient(bouton, n))
        assert libelle["texte"].strip()
    with_icon = {b["attrs"]["data-groupe"] for b in boutons_menu
                 if any(n["tag"] == "img" and contient(b, n) for n in page.noeuds)}
    assert with_icon == {"jeux", "creation", "agents", "pilotage", "reglages"}


def test_barre_sous_onglets_au_dessus_du_contenu(page):
    nav = sous_onglets(page)
    assert nav["attrs"].get("role") == "tablist"
    contenu = next(n for n in page.noeuds if n["tag"] == "main" and n["attrs"].get("id") == "content")
    assert page.noeuds.index(nav) < page.noeuds.index(contenu)


def test_quinze_pages_rattachees_une_seule_fois_dans_l_ordre(page):
    nav = sous_onglets(page)
    onglets = boutons(page, nav)
    assert len(onglets) == 16
    pages = [b["attrs"].get("data-page") for b in onglets]
    assert len(set(pages)) == 16
    attendu = [(page_id, groupe) for groupe, liste in GROUPES for page_id in liste]
    assert [(b["attrs"].get("data-page"), b["attrs"].get("data-groupe")) for b in onglets] == attendu
    assert all(b["attrs"].get("role") == "tab" for b in onglets)
    selectionnes = [b["attrs"].get("data-page") for b in onglets
                    if b["attrs"].get("aria-selected") == "true"]
    assert selectionnes == ["jeux"]
    for bouton in onglets:
        assert ("hidden" in bouton["attrs"]) == (bouton["attrs"].get("data-groupe") != "jeux")


def test_sous_onglets_objet_commun_mise_en_page():
    assert "sous-onglets" in mise_en_page.COMMUNS
    assert mise_en_page.COMMUNS["sous-onglets"]["visuel"] is True
    assert sorted(mise_en_page.ECRANS) == [
        "assets", "consoles", "design", "equipe", "jeux", "manette", "orchestrateur",
        "planning", "prompts", "radio", "rd", "studio", "tests", "titrage", "videos",
    ]
