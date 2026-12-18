import json
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

B = "http://127.0.0.1:4100"


def appel(chemin, methode="GET", entetes=None, corps=None):
    r = urllib.request.Request(B + chemin, method=methode, headers=entetes or {}, data=corps)
    try:
        with urllib.request.urlopen(r, timeout=30) as rep:
            return rep.status, rep.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


code, texte = appel("/api/projets")
projets = json.loads(texte)
print("liste", code, len(projets), [p["id"] for p in projets])
for p in projets:
    print("detail", p["id"], appel("/api/projets/" + p["id"])[0])
print("host externe", appel("/api/projets", entetes={"Host": "exemple.org"})[0])
print("origine externe", appel("/api/projets/nuit_cendree/tester", "POST", {"Origin": "http://exemple.org"})[0])
for chemin, m in [("/api/projets/zzz", "GET"), ("/api/projets/zzz/lancer", "POST"), ("/api/projets/zzz/tester", "POST"),
                  ("/api/taches/zzz", "GET"), ("/api/projets/loomkeeper_v3/lancer", "POST"),
                  ("/img/..%2f..%2fcharte.md", "GET"), ("/web/..%2fserveur.py", "GET")]:
    c, t = appel(chemin, m)
    print("erreur", m, chemin, c, "Traceback" in t)

registre = json.loads(Path("outils/studio/projets.json").read_text(encoding="utf-8"))["projets"]
for p, r in zip(projets, registre):
    d = Path(r["dossier"])
    e = p["etat"]
    print("\n==", p["id"])
    g = subprocess.run(["git", "-C", str(d), "log", "-1", "--format=%cI", "--", "."], capture_output=True, text=True)
    print(" commit api", e["dernier_commit"], "| attendu", g.stdout.strip() or "-")
    for nom in ["_contexte/signals.md", "roadmap_dynamique.md", "roadmap.md", r["etat"]["tests_manuels"]]:
        f = d / nom
        if not f.is_file():
            print(" absent", nom)
            continue
        t = f.read_text(encoding="utf-8-sig", errors="replace")
        print(" present", nom, "titres:", [l.strip() for l in t.splitlines() if re.match(r"#{1,3} ", l)][:30])
        autres = [x.name for x in d.glob("roadmap*.md")]
    print(" roadmaps du dossier", [x.name for x in d.glob("roadmap*.md")])
    print(" api: actions", len(e["actions"]), "a_faire", len(e["a_faire"]), "tests_manuels", len(e["tests_manuels"]))
