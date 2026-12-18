import os, sys
from pathlib import Path
DEPOT = Path(__file__).resolve().parents[1]
STUDIO = DEPOT / "outils/studio"
R = Path(r"C:/Users/raph6/AppData/Local/Temp/claude/s/431179668342/scratchpad/e7")
# Sauvegardes isolees : les jeux lances heritent de cet environnement.
os.environ.update(APPDATA=str(R / "appdata"), SDL_VIDEO_WINDOW_POS="2000,50")
sys.path.insert(0, str(STUDIO))
sys.dont_write_bytecode = True
import ecrans
(DEPOT / "TESTEUR/captures/e7_serveur.pid").write_text(str(os.getpid()))
from serveur import creer_app
ecrans.placer = lambda *a: None
ecrans.fenetres = lambda: [1]
ecrans.ecran_de_fenetre = lambda p: None
creer_app(registre=R / "projets.json", racine=R, donnees=R / "donnees", dossier_sorties=R / "taches", port=4199,
          commande_chat=[sys.executable, str(STUDIO / "tests" / "faux_claude.py")]).run(host="127.0.0.1", port=4199, threaded=True)
