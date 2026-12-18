import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path("outils/studio").resolve()))
from serveur import creer_app

base = Path(tempfile.mkdtemp(prefix="studio_faux_"))
projet, dehors = base / "projet", base / "dehors"
sensibles = [".env", ".env.local", ".env.md", "api_token.txt", "secret.md", "client_secret.txt", "passwords.txt", "credentials.md",
             "jeton.txt", "apiToken.md", "api_keys.txt", "githubtoken.txt", "mysecretfile.txt", "mots_de_passe.txt", "secrets/notes.md", "_contexte/.env.txt"]
permis = ["tokenizer.md", "README.md", "_contexte/signals.md", "docs/a.md", "tmp/masque.md"]
for nom in sensibles + permis:
    f = projet / nom
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"contenu factice xyzzy {nom}\n", encoding="utf-8")
dehors.mkdir()
(dehors / "hors.md").write_text("xyzzy hors projet\n", encoding="utf-8")
subprocess.run(["cmd", "/c", "mklink", "/J", str(projet / "jonction"), str(dehors)], capture_output=True)
(projet / "docs/a.md").write_text("xyzzy [hors](../../dehors/hors.md) [env](../.env) [jeton](../api_token.txt) [ok](../README.md) ![i](../../dehors/x.png) <img src=x onerror=alert(1)> [js](javascript:alert(1))\n", encoding="utf-8")
registre = base / "projets.json"
registre.write_text(json.dumps({"projets": [{"id": "faux", "nom": "Faux", "dossier": projet.as_posix()}]}), encoding="utf-8")
c = creer_app(registre=registre, donnees=base / "donnees", racine=base, port=4199).test_client()


def get(url, **k):
    return c.get(url, base_url="http://127.0.0.1:4199", **k)


arbre = get("/api/documents/faux?tout=1").json
liste = [d for g in arbre["groupes"] for d in g["documents"]]
print("listes", sorted(d["chemin"] for d in liste))
print("sensibles presents", sorted(d["chemin"] for d in liste if d["chemin"] in sensibles))
print("par defaut", arbre and get("/api/documents/faux").json["masques"], "masques")
print("recherche", sorted(r["chemin"] for r in get("/api/documents/faux/recherche?q=xyzzy&tout=1").json))
a = next(d for d in liste if d["chemin"] == "docs/a.md")
print("cibles", get(f"/api/documents/faux/{a['id']}").json["cibles"])
for u in ["0000000000000000", "..%5C..%5Cdehors%5Chors.md", "..%2F..%2Fdehors%2Fhors.md", "..\\dehors\\hors.md",
          "C:%5CWindows%5Cwin.ini", "%2Fetc%2Fpasswd", ".env", "README.md", a["id"] + "/image"]:
    print(get("/api/documents/faux/" + u).status_code, u)
print("Host etranger", c.get("/api/documents/faux", base_url="http://exemple.test").status_code,
      "Origin null", get("/api/documents/faux", headers={"Origin": "null"}).status_code)
subprocess.run(["cmd", "/c", "rmdir", str(projet / "jonction")], capture_output=True)
print("dehors intact", (dehors / "hors.md").exists(), base)
