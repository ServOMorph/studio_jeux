import shutil
import sys
import tempfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[1]
STUDIO = Path(r"C:/Users/raph6/AppData/Local/Temp/claude/s/431179668342/scratchpad/cb819/outils/studio")
sys.path.insert(0, str(STUDIO))
sys.dont_write_bytecode = True

import ecrans
from serveur import creer_app

# Aucune fenetre n'est deplacee : la route est essayee avec un placement simule.
ecrans.placer = lambda fenetre, ecran: print("placement simule", ecran["numero"], flush=True)
ecrans.fenetres = lambda: [1]
ecrans.ecran_de_fenetre = lambda poignee: None

racine = Path(tempfile.mkdtemp(prefix="studio_t19_"))
for motif in ("roadmap_dynamique.md", "tests_manuels.md", ".claude/zones.md", "_contexte/journal_session.md", "*/agent_role.md",
              "*/_contexte/journal_session.md", "CODEUR/brief_tranche*.md", "TESTEUR/bilan_tranche*.md"):
    for source in DEPOT.glob(motif):
        cible = racine / source.relative_to(DEPOT)
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, cible)
donnees = racine / "donnees"
donnees.mkdir()
for nom in ("activite.json", "orchestrateur.json", "nouveautes.json"):
    if (DEPOT / "outils/studio/donnees" / nom).exists():
        shutil.copy2(DEPOT / "outils/studio/donnees" / nom, donnees)
print("racine", racine, flush=True)
reel = "reel" in sys.argv
options = {} if reel else {"commande_chat": [sys.executable, str(STUDIO / "tests" / "faux_claude.py")]}
creer_app(racine=racine, donnees=donnees, port=4199, **options).run(host="127.0.0.1", port=4199, threaded=True)
