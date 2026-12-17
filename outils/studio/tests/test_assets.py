import json
import struct
import subprocess
from pathlib import Path

import pytest
from flask import Flask

from assets import classer, contenu, inventorier
from routes_assets import VISIONNEUSE, Visionneuse, brancher_assets

CONSOLE = Path("D:/Godot/godot_console.exe")


def ecrire(chemin: Path, contenu="x"):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(contenu, encoding="utf-8")


def glb_triangle(chemin: Path):
    positions = struct.pack("<9f", 0, 0, 0, 2, 0, 0, 0, 1, 0)
    document = json.dumps({
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "buffers": [{"byteLength": 36}], "bufferViews": [{"buffer": 0, "byteLength": 36}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [2, 1, 0]}]}).encode()
    document += b" " * (-len(document) % 4)
    total = 12 + 8 + len(document) + 8 + len(positions)
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(document), b"JSON")
                       + document + struct.pack("<I4s", len(positions), b"BIN\x00") + positions)


@pytest.fixture
def faux(tmp_path):
    jeu = tmp_path / "source"
    ecrire(jeu / "assets" / "LICENCES.md", "Le dossier `models/voitures/` : CC0.")
    ecrire(jeu / "assets" / "models" / "voitures" / "coupe.glb")
    ecrire(jeu / "assets" / "models" / "autre" / "caisse.obj")
    ecrire(jeu / "assets" / "models" / "arme" / "LICENSE.txt", "CC0")
    ecrire(jeu / "assets" / "models" / "arme" / "lame.gltf",
           json.dumps({"buffers": [{"uri": "lame.bin"}], "images": [{"uri": "../../../../secret.png"}]}))
    ecrire(jeu / "assets" / "models" / "arme" / "lame.bin")
    ecrire(jeu / "libre" / "nu.fbx")
    ecrire(jeu / "build" / "ignore.glb")
    ecrire(jeu / ".godot" / "ignore.glb")
    for nom in ("duel", "coredive_3d", "duel_clairiere"):
        (tmp_path / "jeux" / nom).mkdir(parents=True)
    return {"nom": "Source", "dossier": str(jeu)}


class FauxProcessus:
    def __init__(self, commande):
        self.commande = commande

    def poll(self):
        return None

    def wait(self, timeout=None):
        for argument in self.commande:
            if argument.startswith("--capture="):
                Path(argument.split("=", 1)[1]).write_bytes(b"\x89PNG")
        return 0


@pytest.fixture
def client(faux, tmp_path):
    appels = []

    def lancer(commande):
        appels.append(commande)
        return FauxProcessus(commande)

    app = Flask(__name__)
    brancher_assets(app, {"source": faux}, tmp_path / "donnees", tmp_path / "jeux",
                    Visionneuse("godot", tmp_path, lancer))
    return app.test_client(), appels, tmp_path


def test_inventaire_et_licences(faux):
    assets = {a["nom"]: a for a in inventorier(faux)}
    assert set(assets) == {"coupe.glb", "caisse.obj", "lame.gltf", "nu.fbx"}
    assert assets["coupe.glb"]["licence"] == {"statut": "libre", "fichier": "assets/LICENCES.md", "extrait": "Le dossier models/voitures/ : CC0."}
    assert assets["lame.gltf"]["licence"]["statut"] == "libre"
    assert assets["caisse.obj"]["licence"]["statut"] == "a_verifier" and not assets["caisse.obj"]["apercu"]
    assert assets["nu.fbx"]["licence"] == {"statut": "inconnue", "fichier": "", "extrait": ""}


def test_dossiers_limites_par_le_registre(faux):
    assert [a["nom"] for a in inventorier({**faux, "assets": ["libre", "../.."]})] == ["nu.fbx"]


def test_chemin_hors_inventaire_refuse(client):
    web, appels, _ = client
    for chemin in ("../secret.glb", "C:/Windows/notepad.exe", "build/ignore.glb", "assets/LICENCES.md"):
        for action in ("voir", "vignette"):
            assert web.post(f"/api/assets/source/{action}", json={"chemin": chemin}).status_code == 409
    assert web.post("/api/assets/inconnu/voir", json={"chemin": "a"}).status_code == 404
    assert appels == []


def test_voir_une_seule_fenetre_et_obj_refuse(client):
    web, appels, _ = client
    chemin = "assets/models/voitures/coupe.glb"
    assert web.post("/api/assets/source/voir", json={"chemin": chemin}).status_code == 200
    assert appels[0][:4] == ["godot", "--path", appels[0][2], "--"]
    assert appels[0][4].startswith("--modele=") and appels[0][-1] == f"--cle={chemin}"
    assert web.post("/api/assets/source/voir", json={"chemin": chemin}).status_code == 409
    assert web.post("/api/assets/source/voir", json={"chemin": "assets/models/autre/caisse.obj"}).status_code == 409
    assert len(appels) == 1


def test_vignette(client):
    web, _, _ = client
    chemin = "assets/models/voitures/coupe.glb"
    assert web.post("/api/assets/source/vignette", json={"chemin": chemin}).status_code == 200
    reponse = web.get("/api/assets/source/vignette", query_string={"chemin": chemin})
    assert reponse.data.startswith(b"\x89PNG")
    reponse.close()
    elements = web.get("/api/assets/source").get_json()["elements"]
    assert [a["vignette"] for a in elements if a["chemin"] == chemin] == [True]


def test_reglages_dans_le_studio(client):
    web, _, tmp = client
    chemin = "libre/nu.fbx"
    corps = {"chemin": chemin, "reglage": {"echelle": 0.01, "rotation": [0, 90, 0]}}
    assert web.post("/api/assets/source/reglage", json=corps).status_code == 200
    assert json.loads((tmp / "donnees" / "assets" / "source.json").read_text(encoding="utf-8"))[chemin]["echelle"] == 0.01
    for mauvais in ({"echelle": 0, "rotation": [0, 0, 0]}, {"echelle": 1, "rotation": [0, 45, 0]}, "x"):
        assert web.post("/api/assets/source/reglage", json={"chemin": chemin, "reglage": mauvais}).status_code == 409


def test_import_prepare_sans_copie(client):
    web, _, tmp = client
    lame = "assets/models/arme/lame.gltf"
    reponse = web.post("/api/assets/source/import", json={"chemin": lame, "jeu": "duel"}).get_json()
    assert "lame.bin" in reponse["commande"] and "secret.png" not in reponse["commande"]
    assert reponse["manquants"] == ["../../../../secret.png"]
    assert not (tmp / "jeux" / "duel" / "assets").exists()
    for chemin, jeu in (("libre/nu.fbx", "duel"), ("assets/models/autre/caisse.obj", "duel"), (lame, "..")):
        assert web.post("/api/assets/source/import", json={"chemin": chemin, "jeu": jeu}).status_code == 409


def test_jeux_intouchables_hors_destinations(client):
    web, _, tmp = client
    assert web.get("/api/assets").get_json()["destinations"] == ["duel"]
    lame = "assets/models/arme/lame.gltf"
    for jeu in ("coredive_3d", "duel_clairiere"):
        assert web.post("/api/assets/source/import", json={"chemin": lame, "jeu": jeu}).status_code == 409
    (tmp / "jeux" / "duel").rmdir()
    reponse = web.post("/api/assets/source/import", json={"chemin": lame, "jeu": "duel"})
    assert reponse.status_code == 409 and "Aucun jeu" in reponse.get_json()["erreur"]
    assert "commande" not in reponse.get_json()


def test_fichier_sans_geometrie(tmp_path, client):
    ecrire(tmp_path / "anim.fbx", "; FBX 7.4.0\nAnimationCurve: 1")
    ecrire(tmp_path / "forme.fbx", "; FBX 7.4.0\nPolygonVertexIndex: 1 AnimationCurve: 1")
    ecrire(tmp_path / "anim.gltf", json.dumps({"animations": [{}]}))
    glb_triangle(tmp_path / "forme.glb")
    assert [contenu(tmp_path / n) for n in ("anim.fbx", "forme.fbx", "anim.gltf", "forme.glb")] == [
        "animation seule", "", "animation seule", ""]
    web, appels, racine = client
    ecrire(racine / "source" / "libre" / "pas.gltf", json.dumps({"animations": [{}]}))
    assert web.post("/api/assets/source/vignette", json={"chemin": "libre/pas.gltf"}).status_code == 409
    assert appels == []


def medias(tmp):
    source = tmp / "source"
    ecrire(source / "art" / "LICENSE.txt", "CC0")
    ecrire(source / "art" / "heros.png", "png")
    ecrire(source / "art" / "logo.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")
    ecrire(source / "art" / "heros.png.import")
    ecrire(source / "vignettes" / "cache.png")
    ecrire(source / "bruit" / "pas.ogg", "ogg")


def lire(web, **parametres):
    return web.get("/api/assets/source", query_string=parametres).get_json()


def test_inventaire_2d_et_sons(client):
    web, _, tmp = client
    medias(tmp)
    images = lire(web, categorie="2d")
    assert [a["nom"] for a in images["elements"]] == ["heros.png", "logo.svg"]
    assert images["comptes"] == {"3d": 4, "2d": 2, "son": 1}
    assert images["elements"][0]["licence"]["statut"] == "libre"
    son = lire(web, categorie="son")["elements"][0]
    assert son["nom"] == "pas.ogg" and son["licence"]["statut"] == "inconnue"
    assert [a["nom"] for a in lire(web, categorie="2d", filtre="LOGO")["elements"]] == ["logo.svg"]
    assert web.get("/api/assets/source", query_string={"categorie": "x"}).status_code == 400


def test_pagination_et_actualisation(client):
    web, _, tmp = client
    for i in range(30):
        ecrire(tmp / "source" / "lot" / f"{i:02}.png")
    page = lire(web, categorie="2d", page=2)
    assert (page["total"], page["page"], page["pages"], len(page["elements"])) == (30, 2, 2, 6)
    assert lire(web, categorie="2d", page=99)["page"] == 2
    ecrire(tmp / "source" / "lot" / "30.png")
    assert lire(web, categorie="2d")["total"] == 30
    assert lire(web, categorie="2d", actualiser=1)["total"] == 31


def test_apercu_limite_a_l_inventaire(client):
    web, _, tmp = client
    medias(tmp)
    svg = lire(web, categorie="2d", filtre="logo")["elements"][0]
    reponse = web.get(f"/api/assets/source/fichier/{svg['id']}")
    assert reponse.status_code == 200 and reponse.mimetype == "image/svg+xml"
    assert reponse.headers["Content-Security-Policy"].startswith("sandbox")
    reponse.close()
    modele = lire(web)["elements"][0]["id"]
    for ident in ("inconnu", "..%2F..%2Fsecret.png", "art%2Fheros.png", modele):
        assert web.get(f"/api/assets/source/fichier/{ident}").status_code == 404
    assert web.get(f"/api/assets/inconnu/fichier/{svg['id']}").status_code == 404
    assert web.post("/api/assets/source/voir", json={"chemin": "art/heros.png"}).status_code == 409


def test_reglages_de_planche(client):
    web, _, tmp = client
    medias(tmp)
    image = lire(web, categorie="2d", filtre="heros")["elements"][0]
    son = lire(web, categorie="son")["elements"][0]
    planche = {"colonnes": 4, "lignes": 2, "ips": 8}
    envoyer = lambda ident, valeur: web.post("/api/assets/source/planche", json={"id": ident, "planche": valeur})
    assert envoyer(image["id"], planche).status_code == 200
    planche = {**planche, "images": 8}
    assert lire(web, categorie="2d", filtre="heros")["elements"][0]["reglage"] == planche
    assert json.loads((tmp / "donnees" / "assets" / "source.json").read_text(encoding="utf-8")) == {"art/heros.png": planche}
    assert envoyer(image["id"], {**planche, "images": 6}).get_json()["images"] == 6
    for ident, valeur in ((image["id"], {**planche, "ips": 0}), (image["id"], {**planche, "colonnes": 1.5}),
                          (image["id"], "x"), (image["id"], {**planche, "images": 9}),
                          (image["id"], {**planche, "images": 0}), (son["id"], planche), ("inconnu", planche)):
        assert envoyer(ident, valeur).status_code == 409


def test_dossiers_masques_par_defaut(client):
    web, _, tmp = client
    medias(tmp)
    for dossier in ("addons/gut", "_docs", "Tests", "_codex_a", "captures", ".claude"):
        ecrire(tmp / "source" / dossier / "hors.png")
    defaut = lire(web, categorie="2d")
    assert (defaut["total"], defaut["masques"], defaut["comptes"]["2d"]) == (2, 6, 2)
    assert lire(web, categorie="2d", filtre="logo")["masques"] == 0
    assert lire(web, categorie="2d", filtre="captures")["masques"] == 1
    complet = lire(web, categorie="2d", tout=1)
    assert (complet["total"], complet["masques"]) == (8, 0)


def test_champ_assets_prioritaire_sur_le_masquage(faux):
    ecrire(Path(faux["dossier"]) / "docs" / "modele.glb")
    assert [a["masque"] for a in inventorier({**faux, "assets": ["docs"]})] == [False]
    assert [a["masque"] for a in inventorier(faux) if a["nom"] == "modele.glb"] == [True]


@pytest.mark.parametrize("texte, statut", [
    ("CC0 1.0", "libre"), ("Licence MIT", "libre"), ("SIL Open Font License 1.1", "libre"), ("CC BY 4.0", "libre"),
    ("CC BY-NC-SA 4.0", "restreint"), ("MIT pour le code, CC-BY-NC pour les images", "restreint"),
    ("CC0 (déclarée), sans fichier de licence local", "a_verifier"), ("Usage non commercial", "restreint"),
    ("CC BY-SA 4.0", "a_verifier"), ("Mixamo, pas CC0", "a_verifier"), ("CC0 à vérifier", "a_verifier"),
    ("Merci à l'auteur", "a_verifier"),
])
def test_classement_des_licences(texte, statut):
    assert classer([texte])[0] == statut


def test_passage_qui_cite_le_fichier(tmp_path):
    ecrire(tmp_path / "LICENCES.md", "\n".join((
        "| `art/a/bras.glb` | CC BY-NC-SA 4.0 |", "| `art/b/bras.fbx` | CC0 |",
        "| `art/labo/*.glb` | sans fichier de licence |", "| `art/zombie_mixamo/corps.fbx` | Mixamo |")))
    for chemin in ("art/a/bras.glb", "art/b/bras.fbx", "art/labo/table.glb", "art/zombie/autre.glb"):
        ecrire(tmp_path / chemin)
    lus = {a["chemin"]: a["licence"] for a in inventorier({"dossier": str(tmp_path)})}
    assert lus["art/a/bras.glb"]["statut"] == "restreint" and "NC" in lus["art/a/bras.glb"]["extrait"]
    assert lus["art/b/bras.fbx"]["statut"] == "libre"
    assert lus["art/labo/table.glb"]["statut"] == "a_verifier" and lus["art/labo/table.glb"]["extrait"]
    assert lus["art/zombie/autre.glb"]["statut"] == "a_verifier" and lus["art/zombie/autre.glb"]["extrait"] == ""


def test_un_mot_ne_confirme_pas_un_dossier(tmp_path):
    ecrire(tmp_path / "LICENCES.md", "\n".join((
        "| `art/fonts/Cinzel.ttf` | Titres de l'interface | SIL Open Font License 1.1 |",
        "Les icones et le heros sont sous CC0.", "Police : https://exemple.org/art/titres/ sous CC0.", "Tout `art/` a ete relu, CC0.",
        "| `art/modeles/corps.fbx` et animations `marche` | Mixamo, ne pas redistribuer |",
        "| `art/sons/` | CC0 |", "Fichier boum.wav : CC0.")))
    for chemin in ("art/titres/chiffre_0.png", "art/icones/epee.png", "art/sprites/heros.png", "art/sons/pas.wav",
                   "art/effets/boum.wav", "art/modeles/marche.fbx"):
        ecrire(tmp_path / chemin)
    (tmp_path / "LICENCES.md").rename(tmp_path / "art" / "LICENCES.md")
    lus = {a["chemin"]: a["licence"]["statut"] for a in inventorier({"dossier": str(tmp_path)})}
    assert lus == {"art/titres/chiffre_0.png": "a_verifier", "art/icones/epee.png": "a_verifier",
                   "art/sprites/heros.png": "a_verifier", "art/sons/pas.wav": "libre", "art/effets/boum.wav": "libre",
                   "art/modeles/marche.fbx": "restreint"}


@pytest.mark.skipif(not CONSOLE.exists(), reason="Godot absent")
def test_godot_charge_un_glb_sans_fenetre(tmp_path):
    modele = tmp_path / "triangle.glb"
    glb_triangle(modele)
    resultat = subprocess.run(
        [str(CONSOLE), "--headless", "--path", str(VISIONNEUSE), "--", f"--modele={modele}", "--verifier"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    ligne = next(l for l in resultat.stdout.splitlines() if l.startswith("RESULTAT "))
    lu = json.loads(ligne[9:])
    assert resultat.returncode == 0 and lu["triangles"] == 1 and lu["dimensions"] == pytest.approx([2, 1, 0], abs=1e-3)


@pytest.mark.skipif(not CONSOLE.exists(), reason="Godot absent")
def test_godot_enregistre_le_reglage(tmp_path):
    modele = tmp_path / "triangle.glb"
    glb_triangle(modele)
    reglages = tmp_path / "reglages.json"
    reglages.write_text('{"autre": {"echelle": 2}}', encoding="utf-8")
    subprocess.run(
        [str(CONSOLE), "--headless", "--path", str(VISIONNEUSE), "--", f"--modele={modele}", "--verifier",
         "--enregistrer", "--echelle=0.5", "--rotation=0,90,0", f"--reglages={reglages}", "--cle=a/é.glb"],
        capture_output=True, timeout=90, check=True)
    lu = json.loads(reglages.read_text(encoding="utf-8"))
    assert lu["autre"] == {"echelle": 2}
    assert lu["a/é.glb"] == {"echelle": 0.5, "rotation": [0, 90, 0]}
