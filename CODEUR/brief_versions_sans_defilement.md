# Brief : onglet Versions de l'Atelier sans défilement

## Constat
L'onglet « Versions » de `outils/studio/web/atelier.js` (fonctions `carteVersion`, `listeVersions`, `lireVersions`, branche `versions` de `catalogue()`) affiche tous les assets dans une zone qui défile (`#assets-page>.at-versions{overflow:auto}` dans `web/atelier.css`). Règle de l'utilisateur : aucun défilement.

## Modèle à suivre
Maquette validée par l'utilisateur : `DESIGN/appli_studio/atelier_versions/maquette_versions.html` (lecture seule, ne pas la modifier). Reprendre sa mise en page :
- un rail de puces d'assets (nom + nombre de versions), 12 par page, pagination précédent / suivant ;
- un seul asset affiché à la fois, ses versions en rangée de cartes qui se partagent la largeur ;
- un bouton « Plusieurs versions seulement » qui filtre le rail ;
- « Actualiser » conservé.

## À faire, dans `outils/studio/` seulement
1. Adapter `web/atelier.js` : état de l'onglet dans `etatAssets` (asset choisi, page du rail, filtre), rendu selon la maquette, actions dans `agirAsset` (attributs `data-at`, comme les autres boutons). Garder les vrais aperçus (`/api/versions-assets/<nom>/<indice>/apercu`) et les données de `/api/versions-assets`.
2. Adapter `web/atelier.css` : retirer `overflow:auto` de `.at-versions`, styles du rail et des cartes avec les classes et variables existantes ; aucun défilement vertical ni horizontal.
3. Compléter `tests/test_atelier.py` sur le modèle existant (présence du rail paginé et du filtre, absence de `overflow:auto` sur `.at-versions`).
4. Les onglets 3D, 2D, Sons et Mes variantes ne changent pas.

## Contrôles à lancer
- `node --check web/atelier.js`
- `python -m pytest -q` depuis `outils/studio` : tout doit réussir (387 tests avant ta modification).

## Interdits
Aucun fichier hors de `outils/studio/web/atelier.js`, `outils/studio/web/atelier.css`, `outils/studio/tests/test_atelier.py`. Aucun commit. Ne pas lancer de serveur.

Terminer par `STATUT : terminé` ou `STATUT : bloqué` avec la raison, la liste des fichiers modifiés et le résultat exact de pytest.
