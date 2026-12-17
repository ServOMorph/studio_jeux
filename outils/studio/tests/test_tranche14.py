import os
import struct

import pytest

import videos
from serveur import creer_app


def boite(nom: bytes, contenu: bytes) -> bytes:
    return struct.pack(">I4s", len(contenu) + 8, nom) + contenu


def mp4(secondes: int) -> bytes:
    mvhd = boite(b"mvhd", struct.pack(">IIIII", 0, 0, 0, 1000, secondes * 1000))
    return boite(b"ftyp", b"isom0000") + boite(b"mdat", bytes(2000)) + boite(b"moov", mvhd)


@pytest.fixture
def studio(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    app = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=["commande_absente"], racine=tmp_path)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client, tmp_path / "outils" / "promo" / "sortie"


def test_dossier_absent_ou_vide(studio):
    client, dossier = studio
    assert client.get("/api/videos").get_json() == []
    dossier.mkdir(parents=True)
    assert client.get("/api/videos").get_json() == []


def test_liste_la_plus_recente_en_haut(studio):
    client, dossier = studio
    dossier.mkdir(parents=True)
    for rang, (nom, contenu) in enumerate((("ancien.mp4", mp4(75)), ("recent clip.MP4", mp4(12)))):
        (dossier / nom).write_bytes(contenu)
        os.utime(dossier / nom, (1_700_000_000 + rang * 100,) * 2)
    (dossier / "note.txt").write_text("x", encoding="utf-8")
    (dossier / "faux.mp4").mkdir()
    liste = client.get("/api/videos").get_json()
    assert [(v["nom"], v["duree"]) for v in liste] == [("recent clip.MP4", 12.0), ("ancien.mp4", 75.0)]
    assert liste[0]["date"] and liste[0]["taille"] == len(mp4(12))


def test_lecture_par_plages_et_refus(studio):
    client, dossier = studio
    dossier.mkdir(parents=True)
    (dossier / "a.mp4").write_bytes(mp4(3))
    (dossier.parent / "secret.mp4").write_bytes(mp4(3))
    entier = client.get("/api/videos/a.mp4")
    assert entier.status_code == 200 and entier.mimetype == "video/mp4" and entier.data == mp4(3)
    plage = client.get("/api/videos/a.mp4", headers={"Range": "bytes=4-11"})
    assert plage.status_code == 206 and plage.data == mp4(3)[4:12]
    assert plage.headers["Content-Range"] == f"bytes 4-11/{len(mp4(3))}"
    for chemin in ("..%2Fsecret.mp4", "..%5Csecret.mp4", "secret.mp4", "A.mp4", "a.mp4%00"):
        assert client.get(f"/api/videos/{chemin}").status_code == 404
    assert client.post("/api/videos").status_code == 405
    assert client.get("/api/videos/a.mp4", headers={"Origin": "http://exemple.invalid"}).status_code == 403


@pytest.mark.parametrize("contenu", [b"", b"pas une video", boite(b"moov", boite(b"mvhd", b"\x00")),
                                     struct.pack(">I4s", 3, b"moov")])
def test_duree_inconnue(tmp_path, contenu):
    (tmp_path / "x.mp4").write_bytes(contenu)
    assert videos.duree(tmp_path / "x.mp4") is None
    assert videos.lister(tmp_path)[0]["duree"] is None
