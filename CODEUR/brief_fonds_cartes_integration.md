# Brief : intégrer les fonds de cartes variés dans C-Studio

Règles communes : aucun commit, aucune installation, aucun accès web, aucun secret, aucune suppression de fichier existant, ne touche pas au port 4100 ni à `outils\studio` sauf mention contraire, n'arrête aucun programme que tu n'as pas lancé. Racine : `D:\ServOMorph\studio_jeux`.

## Où travailler
Uniquement dans `D:\ServOMorph\studio_jeux\CODEUR\atelier_fonds_cartes\studio` (copie de l'appli). Jamais dans `outils\studio`.

## Sources (lecture seule)
- `DESIGN/appli_studio/brief_fonds_cartes.md` : l'intention.
- `DESIGN/appli_studio/fonds_cartes.css` : les règles à ajouter.
- `DESIGN/appli_studio/maquette/img/cadre-fiche-2.png` à `cadre-fiche-7.png` : les images.
- `DESIGN/appli_studio/capture_fonds.png` : le rendu attendu dans la maquette.

## Travail
1. Copie les six images dans `web/img/` de l'atelier (sans écraser de fichier existant).
2. Ajoute le contenu de `fonds_cartes.css` à la fin de `web/style.css` de l'atelier, chemins d'images en `/img/...` ; vérifie que chaque sélecteur utilisé existe bien dans l'appli (`web/*.js`, `web/index.html`) et adapte-le sinon, sans changer l'intention.
3. Ne modifie ni la taille ni la place des cartes : la pagination sans défilement (`web/pages.js`) doit donner le même nombre de pages qu'avant.

## Contrôles
- `python -m pytest -q` depuis l'atelier : tout réussit sauf `tests/test_tranche2.py::test_version` (échec attendu hors git).
- Serveur d'essai `python serveur.py --port 4131` lancé depuis l'atelier puis arrêté par toi ; avec Playwright Python sans fenêtre à 1920x1080 : capture de l'onglet Jeux et de l'onglet Titrage dans `CODEUR/atelier_fonds_cartes/captures/`, aucune erreur de console, aucune image en 404, aucun défilement, même texte de pagination qu'avec `http://127.0.0.1:4100/` (lecture seule sur 4100).

## Rendu
Écris `CODEUR/atelier_fonds_cartes/LIVRAISON.md` (fichiers ajoutés et modifiés, résultats des contrôles, non contrôlé) et le même contenu dans ton rapport final.

## Reprise
Une première exécution de ce brief a été interrompue en cours de route. Commence par regarder ce qui existe déjà dans le périmètre d'écriture (fichiers créés ou partiellement modifiés), garde ce qui est correct, puis termine le travail.
