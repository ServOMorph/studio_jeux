# Brief CODEUR — tranche 4 (discussion vocale, préparée ; phases et métiers)

Cadre : `_docs/mission_appli_studio.md`. Dossier d'écriture : `outils/studio/` uniquement. Aucune installation, aucun commit.
Le TESTEUR contrôle la tranche 3 en ce moment : **ne modifie aucun fichier existant** de `outils/studio/` tant que je
ne t'ai pas dit que son contrôle est fini. Travaille dans de nouveaux fichiers et prépare un correctif d'intégration
(liste précise des lignes à ajouter dans `serveur.py`, `web/index.html`, `web/app.js`, `web/chat.js`) que tu appliqueras
à mon signal. Essais sur le port 4199 avec une copie si nécessaire.

## A. Discussion vocale (critère 5), préparée
État réel : VertIA est en « Pause utilisateur : oui » et la session `studio_jeux` n'est pas déclarée dans
`D:\ServOMorph\VertIA_v3\_orchestration\vram_lock.py` ; le portail refusera donc. Tu n'y touches pas, tu ne lèves pas la
pause, tu ne lances aucun moteur GPU hors portail, et tu n'utilises pas une autre session déclarée à la place.
- `voix.py` : `transcrire(wav) -> texte` et `synthetiser(texte) -> wav` par le portail
  `python D:\ServOMorph\VertIA_v3\vertia_gen.py <capacité> --session studio_jeux ...` (lire l'aide du portail et
  `outils/playtest/` pour les capacités et arguments réels : `moteur_voix.py`, `annoncer.py`, `transcrire_playtest.py` ;
  ne rien supposer). Refus, pause ou erreur : exception portant le message exact du portail.
- Interface : bouton micro dans le panneau Chat (enregistrement dans le navigateur, envoi du son au serveur),
  transcription placée dans la zone de saisie puis envoyée, réponse de Claude lue à voix haute (case « Lire les réponses »).
  Portail indisponible : message clair à l'écran reprenant la raison, le chat écrit continue de marcher.
- `GET /api/voix/etat` : dit si le portail accepte la session (appel sans calcul GPU si le portail le permet ; sinon
  « inconnu »).
- Tests avec un faux portail injectable. Un seul appel réel au portail, pour constater et me rapporter sa réponse exacte.

## B. Phases et métiers
Page « Studio » (menu) qui affiche, depuis un fichier de données `outils/studio/phases.json` que tu crées :
- les modes de chaque jeu, dans l'ordre fixé par l'utilisateur : solo (IA pour les autres joueurs si besoin), deux
  joueurs en écran scindé, deux joueurs à distance (ZeroTier), plus de joueurs si besoin ;
- les phases d'un jeu : cadrage des modes, prototype solo, production, écran scindé, distance, finition, publication ;
- les métiers et leur agent : chef de projet (Fable), design (zone design), code (zone codeur), tests (zone testeur),
  documentation (zone documentation) ; métiers sans agent affichés « à créer » : game design, art 2D, art 3D, son et
  musique, équilibrage, publication.
Ces listes sont une proposition du chef de projet, à valider par l'utilisateur : l'écran l'indique.
La fiche de chaque jeu lit ses modes dans le registre (`modes` par projet, valeurs « à définir » par défaut).

## Critère de fin
pytest de `outils/studio/tests` réussit ; correctif d'intégration prêt ; bilan avec la réponse exacte du portail.
