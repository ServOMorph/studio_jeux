import json
import shutil
import sys
import tempfile
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1] / "outils" / "studio"
sys.path.insert(0, str(STUDIO))
sys.dont_write_bytecode = True

from serveur import creer_app

donnees = Path(tempfile.mkdtemp(prefix="studio_testeur_"))
faux = donnees / "faux_claude.py"
faux.write_text("""import json,os,sys,time
def sortie(d):
    d['session_id'] = 'faux-' + str(os.getpid())
    print(json.dumps(d), flush=True)
reprise = sys.argv[sys.argv.index('--resume') + 1] if '--resume' in sys.argv else 'aucune'
for ligne in sys.stdin:
    for mot in ['Debut', 'milieu', 'fin', 'pid=%d' % os.getpid(), 'reprise=' + reprise]:
        sortie({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'text': mot + ' '}}})
        time.sleep(1)
    sortie({'type': 'result', 'usage': {'input_tokens': 1, 'output_tokens': 2}})
""", encoding="utf-8")
registre = json.loads((STUDIO / "projets.json").read_text(encoding="utf-8"))
for p in registre["projets"]:
    if p.get("lancer"):
        p["lancer"] = [sys.executable, "-c", "print('lancement simule')"]
    if p.get("tester"):
        p["tester"] = [sys.executable, "-c", "print('test simule'*40)"]
(donnees / "projets.json").write_text(json.dumps(registre), encoding="utf-8")
creer_app(registre=donnees / "projets.json", donnees=donnees, dossier_sorties=donnees / "sorties", port=4199,
          commande_chat=[sys.executable, str(faux)]).run(host="127.0.0.1", port=4199, threaded=True)
