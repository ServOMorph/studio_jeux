# Brief : corriger le guide des versions d'assets

`DOCUMENTATION/20_guides/appli_studio_versions_assets.md` décrit l'onglet Versions de `outils/studio/web/assets.js`, alors que `outils/studio/web/index.html` charge `atelier.js` (3D, 2D, Sons, Mes variantes).

1. Lire `outils/studio/web/index.html`, `outils/studio/web/atelier.js`, `outils/studio/versions_assets.py`, `outils/studio/routes_assets.py` et établir ce que l'appli charge réellement.
2. Réécrire le guide pour qu'il décrive seulement ce qui est atteignable dans l'appli telle qu'elle est chargée. Si `assets.js` n'est plus chargé, le dire en une ligne, sans décrire son interface.
3. Garder le frontmatter, `maj: 2026-12-19`, 40 à 80 lignes, français sobre, sans emoji. Ajuster sa ligne dans `DOCUMENTATION/INDEX.md` si la description change.

Ne modifier aucun autre fichier. Commandes de lecture seulement.

Terminer par `STATUT : terminé` ou `STATUT : bloqué` avec la raison, et trois lignes sur ce qui a changé.
