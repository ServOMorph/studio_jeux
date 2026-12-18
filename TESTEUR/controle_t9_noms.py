import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path("outils/studio").resolve()))
from documents import IGNORES, IMAGES, TEXTES, nom_sensible

ecartes = ["githubtoken.txt", "api_keys.txt", "mots_de_passe.txt", "apiKey.md", "mysecretfile.txt", ".env", "Mot de passe.txt",
           "motdepasse.txt", "motsdepasse.txt", "cles_api.txt", "clé privée.txt", "sshkey.txt", "cleapi.txt", "identifiants.txt"]
gardes = ["temps passé.txt", "tokenizer.md", "secretariat.md", "README.md", "keyboard.md", "monkey.md"]
print("passent encore", [n for n in ecartes if not nom_sensible(n)])
print("ecartes a tort", [n for n in gardes if nom_sensible(n)])
for d in ["Jeux_Claude", "Jeu pour Nino", "studio_jeux/jeux/coredive_3d", "Ponganoid_v6", "IA_Life", "Jeux_2D_Auto_Claude",
          "LoomKeeper_v3", "PixelArt_Jeux_Progressif", "studio_jeux/DESIGN"]:
    perdus = []
    for dossier, sous, fichiers in os.walk("D:/ServOMorph/" + d):
        sous[:] = [s for s in sous if s.lower() not in IGNORES]
        relatif = Path(dossier).relative_to("D:/ServOMorph/" + d).as_posix()
        for n in fichiers:
            if os.path.splitext(n)[1].lower() in TEXTES | set(IMAGES):
                if any(nom_sensible(p) for p in Path(relatif, n).parts):
                    perdus.append(f"{relatif}/{n}")
    print(d, len(perdus), perdus[:8])
