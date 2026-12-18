import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path("outils/studio").resolve()))
from serveur import creer_app

d = Path(tempfile.mkdtemp(prefix="studio_faux_"))
c = creer_app(donnees=d, port=4199, commande_chat=[sys.executable, "-c", "pass"]).test_client()
B = "http://127.0.0.1:4199"
PNG = b"\x89PNG\r\n\x1a\n"


def env(corps, type_="image/png", **k):
    return c.post("/api/captures", data=corps, content_type=type_, base_url=B, **k)


ok = env(PNG + b"x" * 100)
print("png", ok.status_code, "| signature seule + dechets acceptee", ok.status_code == 201)
print("faux png (texte)", env(b"<script>alert(1)</script>").status_code, "| jpeg nomme png", env(b"\xff\xd8\xff" + b"x").status_code,
      "| type jpeg", env(PNG, "image/jpeg").status_code, "| vide", env(b"").status_code)
print("10 Mo pile", env(PNG + b"0" * (10 * 1024 * 1024 - 8)).status_code, "| 10 Mo + 1", env(PNG + b"0" * (10 * 1024 * 1024 - 7)).status_code)
print("origine externe", env(PNG, headers={"Origin": "http://exemple.test"}).status_code)
nom = ok.json["nom"]
r = c.get("/api/captures/" + nom, base_url=B)
print("lecture", r.status_code, r.content_type)
for n in ["..%2Fchat.json", "..%5Cchat.json", "%2E%2E%2F%2E%2E%2Fprojets.json", "C:%5CWindows%5Cwin.ini", nom.upper(), "0" * 32 + ".png", nom[1:], "chat.json"]:
    print(c.get("/api/captures/" + n, base_url=B).status_code, n[:45])
for libelle, captures in (("nom inconnu", ["0" * 32 + ".png"]), ("chemin", ["../chat.json"]), ("cinq", [nom] * 5), ("pas une liste", "x"), ("objet", [{}])):
    print("message", libelle, c.post("/api/chat", json={"message": "a", "captures": captures}, base_url=B).status_code)
for e in ({"id": "../x", "titre": "t"}, {"id": "admin", "titre": "t"}, {"id": "jeux/../..", "titre": "t"}, "jeux"):
    print("ecran", e, c.post("/api/chat", json={"message": "a", "ecran": e}, base_url=B).status_code)
import shutil

shutil.rmtree(d, ignore_errors=True)
