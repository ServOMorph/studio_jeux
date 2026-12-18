import json
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

B = "http://127.0.0.1:4199"


def appel(chemin, corps=None):
    r = urllib.request.Request(B + chemin, data=None if corps is None else json.dumps(corps).encode(),
                               headers={"Content-Type": "application/json"}, method="GET" if corps is None else "POST")
    try:
        with urllib.request.urlopen(r, timeout=180) as rep:
            return rep.status, json.loads(rep.read() or b"null")
    except urllib.error.HTTPError as e:
        texte = e.read()
        try:
            return e.code, json.loads(texte)
        except ValueError:
            return e.code, texte[:100]


resume = appel("/api/assets")[1]
print("destinations", resume["destinations"])
tout = {}
for p in resume["projets"]:
    code, liste = appel("/api/assets/" + p["id"])
    tout[p["id"]] = liste
    print("\n==", p["id"], code, len(liste), dict(Counter(a["extension"] for a in liste)),
          dict(Counter(a["licence"]["statut"] for a in liste)), dict(Counter(a["contenu"] for a in liste if a["contenu"])))
    vus = set()
    for a in liste:
        cle = (a["licence"]["statut"], a["licence"]["fichier"])
        if cle not in vus and len(vus) < 9:
            vus.add(cle)
            print("  licence", cle, "ex:", a["chemin"])
    for ext in ("gltf", "obj"):
        for a in [a for a in liste if a["extension"] == ext][:2]:
            print(" ", ext, a["chemin"], "apercu", a["apercu"], a["licence"]["statut"], a["taille"])
json.dump(tout, open("TESTEUR/captures/t6_inventaire.json", "w", encoding="utf-8"), ensure_ascii=False)

premier = tout["nuit_cendree"][0]["chemin"]
print("\nrefus hors inventaire", appel("/api/assets/nuit_cendree/voir", {"chemin": "../../project.godot"}))
print("reglage invalide", appel("/api/assets/nuit_cendree/reglage", {"chemin": premier, "reglage": {"echelle": 0, "rotation": [0, 0, 0]}}))
print("rotation invalide", appel("/api/assets/nuit_cendree/reglage", {"chemin": premier, "reglage": {"echelle": 1, "rotation": [45, 0, 0]}}))
print("projet inconnu", appel("/api/assets/zzz")[0])
for statut in ("connue", "inconnue"):
    a = next((a for l in tout.values() for a in l if a["licence"]["statut"] == statut), None)
    ident = next(i for i, l in tout.items() if a in l)
    print("import", statut, appel(f"/api/assets/{ident}/import", {"chemin": a["chemin"], "jeu": "duel_clairiere"}))
