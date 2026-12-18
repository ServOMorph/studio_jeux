import collections
import json
import urllib.error
import urllib.request

B = "http://127.0.0.1:4199"


def appel(url, corps=None):
    r = urllib.request.Request(B + url, data=json.dumps(corps).encode() if corps is not None else None,
                               headers={"Content-Type": "application/json"} if corps is not None else {})
    try:
        with urllib.request.urlopen(r, timeout=180) as x:
            d = x.read()
            return x.status, dict(x.headers), d
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def tout(projet, cat, tout_=True):
    els, page = [], 1
    while True:
        d = json.loads(appel(f"/api/assets/{projet}?categorie={cat}&page={page}&tout={int(tout_)}")[2])
        els += d["elements"]
        if page >= d["pages"]:
            return els, d
        page += 1


nuit = []
for cat in ("3d", "2d", "son"):
    e, d = tout("nuit_cendree", cat)
    f, df = tout("nuit_cendree", cat, False)
    print(cat, "tout", len(e), "par defaut", len(f), "masques", df["masques"], "pages", df["pages"], collections.Counter(a["licence"]["statut"] for a in e))
    nuit += e
json.dump(nuit, open("TESTEUR/captures/t7_nuit.json", "w", encoding="utf-8"), ensure_ascii=False)
for statut in ("libre", "restreint", "a_verifier", "inconnue"):
    groupes = {}
    for a in nuit:
        if a["licence"]["statut"] == statut:
            groupes.setdefault((a["dossier"], a["licence"]["fichier"], a["licence"]["extrait"][:110]), []).append(a["nom"])
    print("==", statut, len(groupes), "groupes")
    for (dos, fic, ex), noms in list(groupes.items())[:45]:
        print(f"  {dos} [{len(noms)}] {noms[0]} <{fic}> {ex}")
print("== refus route")
ok = tout("nino_2d", "2d")[0][0]
for url in ("/api/assets/nino_2d/fichier/0000000000000000", "/api/assets/nino_2d/fichier/..%2F..%2Fsecret",
            "/api/assets/nino_2d/fichier/" + ok["chemin"], "/api/assets/inconnu/fichier/" + ok["id"],
            "/api/assets/nuit_cendree/fichier/" + ok["id"], "/api/assets/nuit_cendree/fichier/" + [a for a in nuit if a["categorie"] == "3d"][0]["id"],
            "/api/assets/nino_2d/fichier/" + ok["id"]):
    s, h, d = appel(url)
    print(s, url[:80], h.get("Content-Type"), h.get("X-Content-Type-Options", ""))
