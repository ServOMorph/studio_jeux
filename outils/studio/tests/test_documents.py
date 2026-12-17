from pathlib import Path

import pytest
from flask import Flask

from documents import Documents, nom_sensible, references
from routes_documents import brancher_documents


def ecrire(chemin: Path, contenu="x"):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(contenu, encoding="utf-8")


@pytest.fixture
def client(tmp_path):
    jeu = tmp_path / "jeu"
    ecrire(jeu / "README.md", "# Titre\n[suite](docs/regles.md#combat) ![vue](docs/vue.png) [web](https://exemple.org)\n"
                              "[dehors](../secret.md) [env](.env)")
    ecrire(jeu / "docs" / "regles.md", "## Combat\nLe Gardien attaque.")
    ecrire(jeu / "docs" / "vue.png", "png")
    ecrire(jeu / "_contexte" / "signals.md", "## Actions ouvertes\n- Tester le jeu\n  - réf: `tests_manuels.md`, `absent.md`.\n- Autre\n")
    ecrire(jeu / "tests_manuels.md", "## Sons\n- [ ] écouter")
    for nom in (".env", ".env.local.md", "mes_secrets.md", "API_TOKEN.txt", "jeton.md", "password.txt", "Credentials/a.md"):
        ecrire(jeu / nom, "Gardien")
    ecrire(jeu / ".godot" / "cache.md")
    ecrire(jeu / "node_modules" / "a.md")
    ecrire(tmp_path / "secret.md", "hors du projet")
    design = tmp_path / "studio" / "DESIGN"
    ecrire(design / "maquette" / "index.html", "<img src='img/a.png'>")
    ecrire(design / "maquette" / "img" / "a.png", "png")
    ecrire(design / "charte.md", "# Charte")
    app = Flask(__name__)
    projet = {"nom": "Jeu", "dossier": str(jeu),
              "etat": {"signals": "_contexte/signals.md", "tests_manuels": "tests_manuels.md"}}
    brancher_documents(app, {"jeu": projet}, tmp_path / "studio")
    return app.test_client()


def documents(client, projet="jeu"):
    arbre = client.get(f"/api/documents/{projet}").get_json()
    return {d["chemin"]: d for g in arbre["groupes"] for d in g["documents"]}


def test_inventaire_groupes_et_exclusions(client):
    arbre = client.get("/api/documents/jeu").get_json()
    assert {g["nom"]: [d["chemin"] for d in g["documents"]] for g in arbre["groupes"]} == {
        "À la racine": ["README.md", "tests_manuels.md"], "Contexte": ["_contexte/signals.md"],
        "Conception": ["docs/regles.md"]}


@pytest.mark.parametrize("nom", [
    ".env", ".env.local", "api_token.txt", "apiToken.md", "APIToken.md", "apitoken.md", "mes_secrets.md", "clientSecret.txt",
    "secretkey.md", "Credentials", "password-2.txt", "jeton.md", "tokens.md",
    "githubtoken.txt", "api_keys.txt", "mots_de_passe.txt", "apikey.md", "PrivateKey.txt", "cle_api.md", "cl\u00e9s.txt",
    "mdp.txt", "pwd.md", "auth.md", "journal_priv\u00e9.md", "id_rsa", "serveur.pem", "client.pfx", "cert.key",
    "mytokenizersecret.txt"])
def test_noms_exclus(nom):
    assert nom_sensible(nom)


@pytest.mark.parametrize("nom", ["tokenizer.md", "tokenization.txt", "tokenize.py.md", "tokens_usage.md", "secretariat.md", "secr\u00e9taire.md",
                                 "jetonnier.md", "README.md", "envoi.md", "keyboard.md", "monkey.png", "authors.md", "article.md",
                                 "passage.md", "temps pass\u00e9.txt"])
def test_noms_gardes(nom):
    assert not nom_sensible(nom)


def test_outillage_et_archives_masques(tmp_path):
    for dossier in (".claude", "_codex_a", ".agents", ".opencode", "archives", "_Archives", "tmp", "scratch"):
        ecrire(tmp_path / dossier / "hors.md", "Gardien")
    ecrire(tmp_path / "_contexte" / "signals.md", "Gardien")
    lecture = Documents({"p": tmp_path})
    defaut = lecture.arborescence("p")
    assert (defaut["total"], defaut["masques"]) == (1, 8)
    complet = lecture.arborescence("p", tout=True)
    assert (complet["total"], complet["masques"]) == (9, 0)
    assert len(lecture.rechercher("p", "gardien")) == 1 and len(lecture.rechercher("p", "gardien", tout=True)) == 9


def test_lecture_liens_et_images(client):
    liste = documents(client)
    lu = client.get(f"/api/documents/jeu/{liste['README.md']['id']}").get_json()
    assert set(lu["cibles"]) == {"docs/regles.md#combat", "docs/vue.png"}
    assert lu["cibles"]["docs/regles.md#combat"] == {"id": liste["docs/regles.md"]["id"], "image": False, "ancre": "combat"}
    image = client.get(f"/api/documents/jeu/{lu['cibles']['docs/vue.png']['id']}/image")
    assert image.status_code == 200 and image.headers["Content-Security-Policy"].startswith("sandbox")
    image.close()


def test_identifiant_inconnu_ou_chemin_refuse(client):
    identifiant = documents(client)["README.md"]["id"]
    for adresse in ("jeu/inconnu", "jeu/..%2Fsecret.md", "jeu/README.md", "autre", f"jeu/{identifiant}/image",
                    f"design/maquette/{identifiant}/"):
        assert client.get(f"/api/documents/{adresse}").status_code == 404


def test_fichier_hors_projet_refuse(tmp_path):
    ecrire(tmp_path / "p" / "a.md")
    ecrire(tmp_path / "dehors.md")
    lecture = Documents({"p": tmp_path / "p"})
    identifiant = lecture.arborescence("p")["groupes"][0]["documents"][0]["id"]
    lecture.cache["p"][0][identifiant]["chemin"] = "../dehors.md"
    assert client_refuse(lecture, identifiant)


def client_refuse(lecture, identifiant):
    from documents import Introuvable
    with pytest.raises(Introuvable):
        lecture.lire("p", identifiant)
    return True


def test_gros_dossier_resume(tmp_path, monkeypatch):
    monkeypatch.setattr("documents.FICHIERS_MAX", 2)
    for i in range(3):
        ecrire(tmp_path / "lot" / f"{i}.md")
    arbre = Documents({"p": tmp_path}).arborescence("p")
    assert arbre["total"] == 0 and arbre["resumes"] == [{"dossier": "lot", "fichiers": 3}]


def test_recherche(client):
    trouves = client.get("/api/documents/jeu/recherche", query_string={"q": "gardien"}).get_json()
    assert [r["chemin"] for r in trouves] == ["docs/regles.md"] and trouves[0]["extraits"] == ["Le Gardien attaque."]
    assert client.get("/api/documents/jeu/recherche", query_string={"q": "g"}).get_json() == []


def test_renvois_de_la_fiche(client):
    liste = documents(client)
    lu = client.get("/api/documents/jeu/fiche").get_json()
    assert lu["tests"] == liste["tests_manuels.md"]["id"]
    assert [[d["chemin"] for d in a] for a in lu["actions"]] == [["tests_manuels.md"], []]
    assert references("## Autre\n- a réf: `x.md`") == []


def test_design_et_maquette(client):
    liste = documents(client, "design")
    assert {c: d["genre"] for c, d in liste.items()} == {
        "charte.md": "texte", "maquette/img/a.png": "image", "maquette/index.html": "maquette"}
    base = f"/api/documents/design/maquette/{liste['maquette/index.html']['id']}/"
    page = client.get(base)
    assert page.status_code == 200 and "sandbox allow-scripts" in page.headers["Content-Security-Policy"]
    assert "allow-same-origin" not in page.headers["Content-Security-Policy"]
    page.close()
    image = client.get(base + "img/a.png")
    assert image.status_code == 200
    image.close()
    for dehors in ("../../../jeu/README.md", "..%2F..%2F..%2Fsecret.md", "img/absent.png"):
        assert client.get(base + dehors).status_code == 404
