# Brief : tranche 30 — onglet « Planning » de C-Studio (roadmap et mission Com SV visibles dans l'appli)

Demande de l'utilisateur (2026-12-17, cadrage « Com SV ») : « Tout le planning et le pilotage visibles dans l'appli Studio Jeux » ; la session Studio Jeux tient la roadmap, affichée dans C-Studio.

## Où travailler
Uniquement dans `D:\ServOMorph\studio_jeux\CODEUR\atelier_planning\studio` (copie de l'appli, à jour du dernier commit). Jamais dans `outils\studio`. Aucun commit, aucune installation, aucun accès web, aucun secret. Ne touche pas au port 4100.

## À lire d'abord
- Comment un onglet récent est fait, à imiter exactement : `prompts.py`, `web/prompts.js`, `tests/test_prompts.py`, et leurs branchements dans `serveur.py` (`PAGES`, `brancher_prompts`), `web/app.js` (`PAGES`, branche d'`afficher()`, chargement), `web/index.html` (bouton, `<script>`), `web/style.css`.
- `mise_en_page.py` : dictionnaires `ECRANS` et `PROPRES` (chaque onglet doit y être déclaré, sinon `tests/test_mise_en_page.py::test_page_connue_du_studio` échoue).
- Le fichier à afficher : `D:\ServOMorph\studio_jeux\roadmap_dynamique.md` (sections de niveau `## ` : Mode d'emploi, Boîte d'entrée, Cap, En cours, Com SV, À faire, En attente de moi, Terminé).

## À livrer
1. `planning.py` : fonction `brancher_planning(app, racine)` ; route `GET /api/planning` qui lit `<racine>/roadmap_dynamique.md` (UTF-8, `errors="replace"`) et rend `{ "modifie": "<date ISO du fichier>", "lignes": <nombre>, "plafond": 150, "sections": [ {"titre": "...", "cle": "...", "elements": ["ligne 1", ...], "texte": "paragraphes hors liste"} ] }`. Un élément = une ligne commençant par `- ` (sans le tiret) ; une ligne de tableau Markdown est rendue telle quelle dans `texte`. Fichier absent : `{"sections": [], "erreur": "roadmap absente"}`, code 200. Lecture seule : aucune route d'écriture. Même contrôle d'hôte que les autres routes.
2. `web/planning.js` : onglet « Planning » (clé de page `planning`, `<article class="paper planning" id="planning-page" data-ui="panneau">`). En tête : date de dernière modification et jauge « N lignes sur 150 ». Puis, dans cet ordre, les sections « En cours », « Com SV », « En attente de moi », « À faire », « Boîte d'entrée », « Cap », « Terminé » (les autres à la fin) ; chaque section a un titre `h2` (le composant `plier.js` gère le pliage) et sa liste. Dans « À faire », une ligne qui ne commence pas par `- ` et se termine par « : ... » ou contient un nom de jour est un sous-titre de jour (`h3`). Le texte `**gras**` et le code entre accents graves sont rendus en `<strong>` et `<code>` ; tout le reste est échappé (jamais d'`innerHTML` avec du texte non échappé). Bouton « Actualiser ». Rechargement automatique toutes les 60 secondes quand l'onglet est affiché.
3. Branchements : bouton dans `web/index.html` juste après « Orchestrateur » (même forme que le bouton « Prompts »), `PAGES` dans `serveur.py` et `web/app.js`, entrée `planning` dans `ECRANS` et `PROPRES` de `mise_en_page.py`, une entrée dans `donnees/nouveautes.json` sur le modèle de `prompts-onglet`.
4. Style dans `web/style.css` (fin de fichier, classes `planning-*`), dans la charte existante ; pas de défilement de page : la pagination `pages.js` s'applique comme aux autres onglets.

## Tests
`tests/test_planning.py` : roadmap absente ; roadmap avec trois sections, éléments et paragraphe ; tableau Markdown conservé ; nombre de lignes ; hôte refusé (403) ; aucune route POST (405 ou 404) ; clé `planning` dans `serveur.PAGES` et dans `mise_en_page.ECRANS`. Lance `python -m pytest -q` depuis l'atelier (tout réussit sauf `tests/test_tranche2.py::test_version`, attendu hors git) et `node --check` sur chaque JS touché.

## Rendu
Rapport final : fichiers créés et modifiés, nombre de tests réussis, ce qui n'a pas été contrôlé (le navigateur : tu ne peux pas lancer de serveur).
