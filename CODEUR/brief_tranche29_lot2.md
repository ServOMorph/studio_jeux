# Brief : tranche 29, lot 2 — onglet de mise en page de C-Studio

## Où travailler
Uniquement dans `D:\ServOMorph\studio_jeux\CODEUR\atelier_editeur_ui\studio` (copie de l'appli). Jamais dans `outils\studio`. Aucun commit, aucune installation, aucun accès web, aucun secret. Ne touche pas au port 4100 ; pour un essai, lance `python serveur.py --port 4129` depuis ce dossier et arrête-le ensuite.

## Ce qu'il faut lire d'abord
`LIVRAISON_tranche29.md` dans ce dossier, en entier : sections 1 à 9 (plan, pièges) et « Ce qui a été fait » (le lot 1 est écrit : `mise_en_page.py`, `web/mise_en_page.js`, `web/mise_en_page.css`, `tests/test_mise_en_page.py`). Lis ensuite ces quatre fichiers.

## Travail demandé : le lot 2 du plan (section 8, « Lot 2 »), rien d'autre
- `data-ui` sur tous les objets du tableau 3.2 du plan (catalogue lot 2 dans `mise_en_page.py` et attributs dans `web/orchestrateur.js`, `web/app.js`, `web/studio.js`, `web/atelier.js`, `web/documents.js`, `web/videos.js`, `web/rd.js`, `web/consoles.js`, `web/titrage.js`, `web/manette.js`).
- Magnétisme grille et bords avec guides visibles (plan 7.4).
- Masquer / réafficher un objet (case dans le panneau ; la liste du panneau permet de sélectionner un objet masqué) ; refus si `barre` et `contenu` sont masqués ensemble.
- Empilement (`pile` : boutons « Devant », « Derrière », valeur).
- Sélecteur d'écran dans le panneau pour changer d'écran sans quitter l'édition.

## Règles
- Respecte les 16 pièges de la section 9 (notamment : `translate` jamais `transform` ; pas de `data-ui` sur un `h2`/`h3` ; pas de `confirm()`/`alert()` ; appeler `pages.paginer()` après un changement de règles ; `flex: 0 0 …`).
- Ne change pas le cadrage d'arrivée de la vue Monde (`recentrer()`, variable `cadrer` de `web/monde.js`).
- Ne remplace pas les couleurs en dur de `web/style.css`. Ne fige pas de commandes manette.
- Sans fichier `donnees/mise_en_page.json`, l'appli doit rester identique à aujourd'hui.

## Contrôles à faire
- `tests/test_mise_en_page.py` complété : test de cohérence catalogue / interface étendu à tous les identifiants ; masquage ; `pile` ; refus `barre` + `contenu`.
- `python -m pytest -q` depuis ce dossier : tout réussit sauf `tests/test_tranche2.py::test_version` (échec attendu hors git).
- `node --check` sur chaque fichier JS touché.

## Rendu
Ajoute à la fin de `LIVRAISON_tranche29.md` une section « Lot 2 — ce qui a été fait » (fichiers, nombre de tests réussis, ce qui n'a pas été contrôlé, notamment le navigateur), puis écris le même contenu dans ton rapport final.

## Défaut du lot 1 à corriger en passant
Dans la barre d'icônes de gauche, le libellé du bouton « Mise en page » déborde de son fond jaune quand l'onglet est sélectionné (texte sur deux lignes plus large que le bouton). Réduis sa taille de texte ou son interlignage pour qu'il tienne comme « Consoles » et « Titrage », sans changer la hauteur de la barre.

## Reprise
Une première exécution de ce brief a été interrompue en cours de route. Commence par regarder ce qui existe déjà dans le périmètre d'écriture (fichiers créés ou partiellement modifiés), garde ce qui est correct, puis termine le travail.
