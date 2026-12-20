# Brief : tranche 29, lot 3 — onglet de mise en page de C-Studio

## Où travailler
Uniquement dans `D:\ServOMorph\studio_jeux\CODEUR\atelier_mep_lot3\studio` (copie de l'appli au commit d27b29f, lots 1 et 2 déjà intégrés). Jamais dans `outils\studio`. Aucun commit, aucune installation, aucun accès web, aucun secret. Ne touche pas au port 4100 et ne lance aucun serveur : les essais en navigateur sont faits par la session après ton rendu.

## Ce qu'il faut lire d'abord
`LIVRAISON_tranche29.md` dans ce dossier, en entier : sections 1 à 9 (plan, pièges), « Ce qui a été fait » (lot 1) et « Lot 2 — ce qui a été fait ». Lis ensuite `mise_en_page.py`, `web/mise_en_page.js`, `web/mise_en_page.css`, `tests/test_mise_en_page.py`.

## Travail demandé : le lot 3 du plan (section 8, « Lot 3 », avec 4.2, 4.3, 5.1, 5.2, 6.2), rien d'autre
- Section « Visuel » du panneau d'édition pour les objets marqués V dans le catalogue : taille du texte, marge intérieure, opacité ; coins arrondis grisés sur les objets à `border-image` (piège 8).
- Section « Thème » de l'onglet : trois couleurs (`input[type=color]`) et police en liste fermée, appliquées par variables CSS dans `#mep-regles`.
- Profils (`donnees/mise_en_page_profils.json`) : enregistrer sous, lister, charger (remplace le document), supprimer ; routes côté serveur.
- Export et import JSON du document de mise en page (import validé par `valider`, refusé en entier s'il est invalide).
- Bouton « Appliquer à tous les écrans » pour un objet commun (recopie du réglage de l'écran courant vers les autres écrans).

## Règles
- Respecte les 16 pièges de la section 9 (`translate` jamais `transform` ; pas de `confirm()`/`alert()` ; appeler `pages.paginer()` après un changement de règles ; pas de `data-ui` sur un `h2`/`h3`).
- Ne modifie pas `web/style.css` : les couleurs en dur y restent (point ouvert non tranché par l'utilisateur). Le thème n'agit que par les variables déjà existantes ; écris dans le rendu la liste de ce que le thème ne change pas à cause de cela.
- Ne touche pas à `web/manette.js` ni aux commandes manette (lot 4, non tranché).
- Ne touche pas à `web/atelier.js` ni à `web/atelier.css`.
- Aucun défilement ajouté : l'onglet « Mise en page » et le panneau d'édition tiennent dans l'écran ; sections repliables (plier/déplier) pour « Visuel », « Thème », « Profils ».
- Validation stricte côté serveur : refuser, ne jamais corriger en silence. Écritures atomiques comme pour `mise_en_page.json`.
- Sans fichier `donnees/mise_en_page.json` ni profils, l'appli reste identique à aujourd'hui.
- Fichiers attendus : `mise_en_page.py`, `web/mise_en_page.js`, `web/mise_en_page.css`, `tests/test_mise_en_page.py`. Tout autre fichier touché est à justifier dans le rendu.

## Contrôles à faire
- `tests/test_mise_en_page.py` complété : bornes et types de chaque champ visuel ; couleurs `#12345`, `red`, `#GGGGGG`, `url(x)` refusées ; police hors liste refusée ; profils : enregistrer, lister, charger, supprimer, nom vide / 61 caractères / 21e profil refusés, profil inconnu 404 ; import d'un fichier invalide refusé sans rien modifier ; après chaque refus, fichiers inchangés.
- `python -m pytest -q -p no:cacheprovider` depuis ce dossier : tout réussit sauf, au plus, `tests/test_tranche2.py::test_version` (échec attendu hors git). Donne le nombre exact de tests réussis.
- `node --check` sur chaque fichier JS touché.

## Rendu
Ajoute à la fin de `LIVRAISON_tranche29.md` une section « Lot 3 — ce qui a été fait » (fichiers touchés, nombre de tests réussis, ce qui n'a pas été contrôlé, notamment le navigateur, limites du thème), puis écris le même contenu dans ton rapport final, terminé par une ligne `STATUT : termine` ou `STATUT : incomplet (raison)`.
