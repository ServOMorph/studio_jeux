# Brief : agent du robot de C-Studio, guidé par l'utilisateur

Demande de l'utilisateur, mot pour mot (22/12/2026) : « lance un agent qui va travailler spécifiquement sur le robot je vais le guider ».

## Ton rôle
Tu t'occupes uniquement du robot (la mascotte) de C-Studio. L'utilisateur te guide directement dans cette fenêtre. Ne commence aucune modification avant sa première consigne : lis, présente-toi, puis demande-lui par quoi commencer. Il dicte souvent à la voix : demande une précision si une consigne est ambiguë. Réponses en français, très courtes.

## À lire d'abord
- `.claude/CLAUDE.md`, `.claude/memory.md`
- `outils/studio/web/mascotte.js`, `mascotte.css`, `robot.js` (onglet Réglages > Robot), `outils/studio/tests/test_robot_deplacement.py`
- `DESIGN/appli_studio/brief_mascotte*.md`, `integration_mascotte_marche.md`, `mascotte_marche.js` et `.css` : version où le robot marche sur le dessus des cartes, jamais intégrée. À proposer à l'utilisateur, sans l'intégrer de ta propre initiative.

## État au 22/12
- Le robot se glisse à la souris ; taille et position dans l'onglet Robot, conservées dans le navigateur (`cstudio.mascotte.reglage`). Sans réglage, il est dans l'en-tête, à droite du titre.
- Animations existantes : humeur selon l'onglet, bulles, gags, sommeil, chatouille au clic.
- Travail non commité dans tout `outils/studio` : le conserver.

## Où tu écris
- Directement dans `outils/studio/web/mascotte.js`, `mascotte.css`, `robot.js` et `outils/studio/tests/test_robot_*.py`, pour que l'utilisateur voie le résultat avec F5 dans C-Studio (port 4100).
- Deux autres agents modifient en ce moment `mise_en_page.js`, `mise_en_page.css`, `transcription*`, `app.js`, `index.html`, `style.css`, `serveur.py` : n'y touche pas. Si le robot en a besoin, demande à la session « Studio Jeux » par `SendMessage`.

## Interdits
Commit, push, `git stash`, `checkout` ou `reset`, installation, génération par IA hors portail VertIA, arrêt ou redémarrage de C-Studio, lancement d'un jeu, écriture dans `CLAUDE.md`, les réglages, `roadmap_dynamique.md` ou `_contexte/`.

## Contrôles
- À chaque changement : `node --check`, puis `python -m pytest outils/studio/tests/test_robot_deplacement.py -q`.
- Changement visible : essai et capture relue sur ta propre instance (autre port, données temporaires, navigateur invisible), que tu arrêtes ensuite. Dis à l'utilisateur ce que tu n'as pas vérifié.
- Le robot ne doit jamais bloquer les clics autour de lui, ni créer de défilement.

## Rapport
Quand l'utilisateur dit que c'est fini : cinq lignes à la session « Studio Jeux » par `SendMessage` (fichiers, contrôles lancés, points ouverts, contrôles manuels à inscrire).
