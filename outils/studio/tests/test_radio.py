import time

import pytest
from flask import Flask

from radio import Radio, brancher_radio, musiques_du_jeu


def attendre(condition, delai=3.0):
    fin = time.time() + delai
    while time.time() < fin:
        if condition():
            return True
        time.sleep(0.01)
    return False


def preparer(tmp_path, generer=None):
    jeu = tmp_path / "jeu"
    (jeu / "assets" / "audio" / "music").mkdir(parents=True)
    (jeu / "assets" / "audio" / "music" / "menu_theme.ogg").write_bytes(b"OggS")
    (jeu / "assets" / "audio" / "effets").mkdir()
    (jeu / "assets" / "audio" / "effets" / "saut.ogg").write_bytes(b"OggS")
    (jeu / "_docs" / "music").mkdir(parents=True)
    (jeu / "_docs" / "music" / "vieux.ogg").write_bytes(b"OggS")
    produit = tmp_path / "sortie.wav"
    produit.write_bytes(b"RIFF")
    appels = []

    def faux(prompt, duree, graine):
        appels.append((prompt, duree))
        return produit

    radio = Radio(tmp_path / "donnees", {"jeu": {"nom": "Jeu", "dossier": str(jeu)}}, generer=generer or faux)
    return radio, appels, jeu


def test_seules_les_musiques_des_dossiers_de_musique(tmp_path):
    _, _, jeu = preparer(tmp_path)
    assert [c.name for c in musiques_du_jeu(jeu)] == ["menu_theme.ogg"]


def test_liste_valider_et_ecarter_une_musique_du_jeu(tmp_path):
    radio, appels, jeu = preparer(tmp_path)
    piste = radio.lister()["pistes"][0]
    assert (piste["titre"], piste["origine"], piste["etat"]) == ("menu_theme", "jeu", "a_ecouter")
    assert radio.valider(piste["id"]) and radio.lister()["pistes"][0]["etat"] == "validee"
    assert radio.supprimer(piste["id"], None) == {"nouvelle": None}
    assert radio.lister()["pistes"] == [] and appels == []
    assert (jeu / "assets" / "audio" / "music" / "menu_theme.ogg").is_file()


def test_supprimer_relance_une_generation(tmp_path):
    radio, appels, _ = preparer(tmp_path)
    ancienne = radio.lister()["pistes"][0]["id"]
    nouvelle = radio.supprimer(ancienne, "thème de menu sombre", 30)["nouvelle"]
    assert attendre(lambda: any(p["id"] == nouvelle and p["etat"] == "a_ecouter" for p in radio.lister()["pistes"]))
    assert appels == [("thème de menu sombre", 30)]
    assert radio.chemin(nouvelle).read_bytes() == b"RIFF" and radio.chemin(ancienne) is not None
    assert radio.supprimer(nouvelle, None) == {"nouvelle": None}
    assert radio.chemin(nouvelle) is None
    assert [c.name for c in (tmp_path / "donnees" / "radio" / "corbeille").iterdir()] == [nouvelle + ".wav"]


def test_echec_de_generation_note_sans_bloquer_la_file(tmp_path):
    def casse(prompt, duree, graine):
        raise RuntimeError("portail arrêté")

    radio, _, _ = preparer(tmp_path, generer=casse)
    a = radio.demander("jeu", "un", 20)
    b = radio.demander("jeu", "deux", 20)
    assert attendre(lambda: radio.lister()["en_attente"] == 0)
    etats = {p["id"]: p for p in radio.lister()["pistes"]}
    assert etats[a]["etat"] == etats[b]["etat"] == "echec" and "portail arrêté" in etats[a]["message"]
    assert not radio.valider(a)


def test_demande_refusee_sans_description_ou_jeu_inconnu(tmp_path):
    radio, _, _ = preparer(tmp_path)
    with pytest.raises(ValueError):
        radio.demander("jeu", "   ")
    with pytest.raises(ValueError):
        radio.demander("autre", "thème")


def test_etat_relu_au_redemarrage(tmp_path):
    radio, _, _ = preparer(tmp_path)
    piste = radio.lister()["pistes"][0]["id"]
    radio.valider(piste)
    nouvelle = radio.demander("jeu", "thème", 20)
    assert attendre(lambda: radio.lister()["en_attente"] == 0)
    relue = Radio(tmp_path / "donnees", radio.projets, generer=radio.generer)
    etats = {p["id"]: p["etat"] for p in relue.lister()["pistes"]}
    assert etats == {piste: "validee", nouvelle: "a_ecouter"}


def test_routes(tmp_path):
    radio, appels, _ = preparer(tmp_path)
    app = Flask(__name__)
    brancher_radio(app, tmp_path / "donnees", radio.projets, radio)
    c = app.test_client()
    piste = c.get("/api/radio").get_json()["pistes"][0]["id"]
    lu = c.get(f"/api/radio/piste/{piste}")
    assert lu.status_code == 200 and lu.mimetype == "audio/ogg"
    assert c.get("/api/radio/piste/inconnue").status_code == 404
    assert c.post(f"/api/radio/{piste}/valider").status_code == 200
    assert c.post("/api/radio/inconnue/valider").status_code == 404
    assert c.post("/api/radio/generer", json={"jeu": "jeu", "prompt": ""}).status_code == 400
    assert c.post("/api/radio/generer", json={"jeu": "jeu", "prompt": "boss", "duree": 45}).status_code == 202
    assert attendre(lambda: appels == [("boss", 45)])
    assert c.post(f"/api/radio/{piste}/supprimer", json={}).get_json() == {"ok": True, "nouvelle": None}
    assert c.post(f"/api/radio/{piste}/supprimer", json={}).status_code == 200
    assert c.post("/api/radio/inconnue/supprimer", json={}).status_code == 409
