---
type: guide
description: Versions d'assets dans C-Studio : relevé de DESIGN, lecture par l'API versions-assets, aperçus, tri et état de l'interface
tags: appli-studio, assets, versions
maj: 2026-12-20
---

# Versions d'assets

Décrit le relevé `DESIGN/appli_studio/versions_assets.py` et son fichier `DESIGN/appli_studio/assets_versions.json`, leur lecture par `outils/studio/versions_assets.py` et leur exposition par les routes `/api/versions-assets`. Il s'agit des versions successives d'un même asset 3D, pas des versions de la maquette gérées par `DESIGN/appli_studio/run_versions.py`.

`outils/studio/web/index.html` charge `atelier.js` (onglet Assets) ; `assets.js` n'est plus chargé. L'onglet **Versions** est rattaché à l'Atelier : il fait partie des cinq onglets 3D, 2D, Sons, Mes variantes et Versions.

## Constitution du relevé (côté DESIGN)

- `versions_assets.py` parcourt `D:/ServOMorph/Anim3D/productions`. Chaque sous-dossier dont le nom suit le motif `AAAAMMJJ-HHMMSS-Nom` est rattaché à l'asset `Nom`, débarrassé au besoin du préfixe `Retouche` ou `Bonus`. Le nom `CoreDiveEtabli` est ramené à `Etabli`.
- Pour chaque version, le relevé note la date issue de l'horodatage du dossier, le modèle, le dossier de production, le premier fichier `*.glb` trouvé et un aperçu choisi dans l'ordre `apercu_contexte.png`, puis `apercu.png`, puis `reference.png` (s'il existe).
- Le modèle est retrouvé dans les journaux `*/log.txt` des dossiers `_codex/runs` de `D:/ServOMorph/Anim3D` et du projet : la ligne `model: <nom>` est lue dans les 3 000 premiers octets et croisée avec `rapport.md` qui cite un dossier `productions/…`. Si le lien n'est pas trouvé, le modèle vaut `inconnu`.
- Le script réécrit `assets_versions.json` en JSON indenté ; il n'est pas appelé par C-Studio. Une nouvelle version apparaît dans les réponses de l'API après réexécution du script côté DESIGN.

## Lecture par le studio

- `lire_versions` lit le JSON en UTF-8 et ignore un fichier absent, illisible ou qui n'est pas un objet. Chaque nom d'asset doit être une chaîne et sa valeur une liste ; seules les entrées qui sont des objets sont conservées.
- `resume` produit, pour chaque version, la date (chaîne ou vide), le modèle (chaîne non vide, sinon `inconnu`), la source (nom du dossier de production), la présence d'un aperçu et son indice d'origine. Un aperçu n'est signalé présent que si son chemin finit par `.png`, `.jpg`, `.jpeg` ou `.webp` (casse indifférente) et que le fichier existe.
- Dans chaque asset, les versions sont triées par date croissante. Les assets sont classés par nombre de versions décroissant, puis par nom ; ceux qui n'ont aucune version sont omis. La réponse inclut `releve`, date de modification du fichier JSON.
- `GET /api/versions-assets` renvoie cet objet. `GET /api/versions-assets/<nom>/<indice>/apercu` sert l'image avec un cache de 300 s seulement si l'asset et l'indice existent, que l'aperçu a une extension d'image et que le fichier est présent ; sinon la route répond 404.
- Le serveur branche ce module sur `DESIGN/appli_studio/assets_versions.json` ; le studio relit le fichier à chaque appel.

## Interface

- Onglet **Versions** (groupe Création, Assets) : barre d'onglets, texte d'explication, bouton à bascule **Plusieurs versions seulement** (état `versionMulti`, masque les assets à une seule version), bouton **Actualiser** qui relit `/api/versions-assets`.
- Résumé : nombre d'assets, nombre d'assets avec plusieurs versions, date du relevé de DESIGN.
- Colonne de gauche : une puce par asset (nom et nombre de versions), 12 puces par page, pagination ◀ ▶ affichant « page / total ».
- Zone de droite : le titre de l'asset choisi (« Nom (N versions) ») et ses versions côte à côte, de la plus ancienne à la plus récente. Chaque carte montre l'aperçu (ou « pas d'aperçu »), le modèle (`inconnu` si non tracé), la date au format court (ou « date inconnue ») et le dossier de production.
- L'aperçu est servi par `/api/versions-assets/<nom>/<indice>/apercu`.
- Pour consulter le relevé en dehors de l'interface, interroger `GET /api/versions-assets` sur le serveur du studio.

## Limites

- Le relevé ne connaît que les dossiers de production nommés `AAAAMMJJ-HHMMSS-Nom` sous `D:/ServOMorph/Anim3D/productions` et les aperçus présents dans ces dossiers ; un asset ou une version absent du JSON n'apparaît pas.
- Le studio ne fabrique pas `assets_versions.json` et ne surveille pas ses changements : chaque appel relit le fichier au moment de la requête.
- Les chemins d'aperçu sont ceux inscrits dans le JSON de DESIGN ; un chemin absent ou non image donne 404 sur la route d'aperçu et un aperçu marqué absent dans `resume`.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Éditeur d'assets](appli_studio_editeur_assets.md)

## Sources

`DESIGN/appli_studio/versions_assets.py`, `DESIGN/appli_studio/assets_versions.json`, `outils/studio/versions_assets.py`, `outils/studio/web/index.html`, `outils/studio/web/atelier.js`, `outils/studio/web/atelier.css`, `outils/studio/serveur.py`, `outils/studio/tests/test_versions_assets.py`.
