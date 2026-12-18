import logging
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "outils/studio")
from serveur import creer_app

logging.disable(logging.CRITICAL)
B = "http://127.0.0.1:4199"


def mp4(secondes):
    mvhd = struct.pack(">I4sIIIII", 32, b"mvhd", 0, 0, 0, 1000, secondes * 1000)
    return struct.pack(">I4s", 12, b"ftyp") + b"isom" + struct.pack(">I4s", 8 + len(mvhd), b"moov") + mvhd


def client(racine):
    return creer_app(racine=racine, donnees=Path(tempfile.mkdtemp()), port=4199).test_client()


vide = Path(tempfile.mkdtemp())
c = client(vide)
print("dossier absent", c.get("/api/videos", base_url=B).get_json(), c.get("/api/videos/a.mp4", base_url=B).status_code)
(vide / "outils/promo/sortie").mkdir(parents=True)
print("dossier vide", c.get("/api/videos", base_url=B).get_json())

r = Path(tempfile.mkdtemp())
s = r / "outils/promo/sortie"
s.mkdir(parents=True)
(s / "a.mp4").write_bytes(mp4(83))
(s / "é # ?% '.mp4".replace("?", "")).write_bytes(mp4(5))
(s / "MAJ.MP4").write_bytes(b"pas un mp4")
(s / "vide.mp4").write_bytes(b"")
(s / "boucle.mp4").write_bytes(struct.pack(">I4s", 4, b"moov"))
(s / "secret.txt").write_text("secret")
(s / "dossier.mp4").mkdir()
(r / "outils/promo/hors.mp4").write_bytes(mp4(1))
c = client(r)
liste = c.get("/api/videos", base_url=B).get_json()
print("liste", [(v["nom"], v["duree"], v["taille"]) for v in liste])
from urllib.parse import quote
print("noms listés servis", [c.get("/api/videos/" + quote(v["nom"]), base_url=B).status_code for v in liste])
for u in ["secret.txt", "dossier.mp4", "..%2Fhors.mp4", "..%5Chors.mp4", "../hors.mp4", "%2e%2e%2fhors.mp4", "A.MP4", "a.mp4%20", "a.mp4.", "a.mp4::$DATA",
          "a.mp4%00", "C:%5CWindows%5Cwin.ini", "inconnu.mp4", "a.mp4/x"]:
    print(c.get("/api/videos/" + u, base_url=B).status_code, u, end=" ; ")
print()
taille = len(mp4(83))
for plage in ["bytes=0-3", "bytes=4-", "bytes=-5", f"bytes={taille}-", "bytes=5-2", "bytes=abc", "bytes=0-1,4-5", "bytes=0-999999"]:
    x = c.get("/api/videos/a.mp4", base_url=B, headers={"Range": plage})
    print(plage, x.status_code, x.headers.get("Content-Range"), len(x.data))
x = c.get("/api/videos/a.mp4", base_url=B)
print("entier", x.status_code, x.content_type, x.headers.get("Accept-Ranges"), x.data == mp4(83))
print("vide.mp4 avec plage", c.get("/api/videos/vide.mp4", base_url=B, headers={"Range": "bytes=0-"}).status_code)
print("hôte", c.get("/api/videos", base_url="http://exemple.test").status_code, "origine", c.get("/api/videos/a.mp4", base_url=B, headers={"Origin": "http://exemple.test"}).status_code,
      "POST", c.post("/api/videos", base_url=B).status_code, "DELETE", c.delete("/api/videos/a.mp4", base_url=B).status_code)
