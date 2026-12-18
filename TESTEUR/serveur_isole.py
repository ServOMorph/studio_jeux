import shutil
import sys
import tempfile
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1] / "outils" / "studio"
sys.path.insert(0, str(STUDIO))
sys.dont_write_bytecode = True

from serveur import creer_app

donnees = Path(tempfile.mkdtemp(prefix="studio_testeur_"))
for nom in ("activite.json", "orchestrateur.json"):
  if (STUDIO / "donnees" / nom).exists():
    shutil.copy2(STUDIO / "donnees" / nom, donnees)
creer_app(donnees=donnees, port=4199).run(host="127.0.0.1", port=4199, threaded=True)
