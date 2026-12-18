import json
import subprocess
import sys
import time

sys.path.insert(0, "TESTEUR")
from parcours_t11_outils import appel, descendants


def envoyer(texte, ecran):
    appel("/api/chat", {"message": texte, "ecran": {"id": ecran, "titre": ecran}})


def derniere():
    return [m for m in appel("/api/chat") if m["role"] == "assistant"][-1]


def attendre():
    for _ in range(90):
        if all(m.get("etat") != "en_cours" for m in appel("/api/chat") if m["role"] == "assistant"):
            return
        time.sleep(1)


if sys.argv[1] == "faux":
    envoyer("prechauffe", "studio")
    attendre()
    print("avant :", derniere()["texte"])
    s, d = descendants()
    pids = [p for p, parent, _ in d if parent == s]
    envoyer("mort en cours", "studio")
    partiel = ""
    for _ in range(40):
        partiel = derniere()["texte"]
        if partiel:
            break
        time.sleep(0.1)
    for pid in pids:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("tué pendant :", repr(partiel), derniere().get("etat"))
    attendre()
    print("après :", derniere()["texte"], derniere().get("etat"))
    for ecran in ("tests", "equipe", "jeux"):
        envoyer("vivant " + ecran, ecran)
        attendre()
s, d = descendants()
json.dump({"serveur": s, "enfants": [p for p, _, _ in d]}, open("TESTEUR/captures/t12_pids.json", "w"))
print("serveur", s, "descendants", [(n, p) for p, _, n in d])
