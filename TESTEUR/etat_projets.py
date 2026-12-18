import json
import os
import sys
from pathlib import Path

registre = json.loads((Path(__file__).resolve().parents[1] / "outils" / "studio" / "projets.json").read_text(encoding="utf-8"))
etat = {}
for projet in registre["projets"]:
    for dossier, sous, fichiers in os.walk(projet["dossier"]):
        sous[:] = [d for d in sous if d != ".git"]
        for nom in fichiers:
            chemin = os.path.join(dossier, nom)
            try:
                s = os.stat(chemin)
            except OSError:
                continue
            etat[chemin.replace("\\", "/")] = [s.st_size, int(s.st_mtime)]

reference = Path(sys.argv[1])
if not reference.exists():
    reference.write_text(json.dumps(etat), encoding="utf-8")
    print("etat releve :", len(etat), "fichiers")
else:
    avant = json.loads(reference.read_text(encoding="utf-8"))
    for titre, liste in (("supprimes", [k for k in avant if k not in etat]),
                         ("modifies", [k for k in avant if k in etat and avant[k] != etat[k]]),
                         ("crees", [k for k in etat if k not in avant])):
        print(titre, len(liste), liste[:12])
