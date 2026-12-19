# Brief : rebrancher la vue Versions des assets dans l'Atelier de C-Studio

## Constat
`outils/studio/web/index.html` charge `web/atelier.js` (onglets 3D, 2D, Sons, Mes variantes, constante `ONGLETS` ligne 8). La vue Versions, écrite le 18/12 dans `web/assets.js` (fonctions `carteVersion`, `listeVersions`, `lireVersions`, lignes 80 à 108), n'est plus atteignable car `assets.js` n'est plus chargé. Les routes `/api/versions-assets` (`versions_assets.py`) existent et sont testées.

## À faire, dans `outils/studio/` seulement
1. Ajouter un onglet « Versions » à l'Atelier dans `web/atelier.js` (cinquième entrée de `ONGLETS`), en portant `carteVersion`, `listeVersions` et `lireVersions` depuis `web/assets.js`, adaptées aux noms et à l'état de `atelier.js`. Lecture de `/api/versions-assets` à l'ouverture de l'onglet seulement. Les filtres et la zone d'aperçu propres aux autres onglets ne s'affichent pas dans Versions.
2. Styles : réutiliser les classes existantes (`version`, `vignette`, `versions-rangee`) si elles sont dans `web/style.css` ou `web/atelier.css` ; sinon les ajouter à la fin de `web/atelier.css`. Aucun défilement de page : la liste tient dans la zone de l'Atelier (plier/déplier par asset, titres `h3` avec `data-pli-replie` comme dans `assets.js`).
3. Tests : compléter `tests/test_atelier.py` (présence de l'onglet Versions et de l'appel à `/api/versions-assets` dans `atelier.js`), sur le modèle des tests existants du fichier.
4. Ne pas toucher à `web/index.html`, `serveur.py`, `versions_assets.py`, ni à `web/assets.js`.

## Contrôles à lancer
- `node --check web/atelier.js`
- `python -m pytest -q` depuis `outils/studio` : tout doit réussir (386 tests avant ta modification).

## Interdits
Aucun fichier hors de `outils/studio/web/atelier.js`, `outils/studio/web/atelier.css`, `outils/studio/web/style.css`, `outils/studio/tests/test_atelier.py`. Aucun commit. Ne pas lancer de serveur.

Terminer par `STATUT : terminé` ou `STATUT : bloqué` avec la raison, la liste des fichiers modifiés et le résultat exact de pytest.
