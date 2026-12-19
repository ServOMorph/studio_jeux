---
type: guide
description: Atelier d'assets de C-Studio : inventaire 3D, 2D et sons, visionneuse 3D intégrée, recadrage et copies PNG, variantes, licences, import préparé et visionneuse Godot
tags: appli-studio, assets, licences, utilisation
maj: 2026-12-19
---

# Éditeur d'assets (page « Assets »)

Décrit `outils/studio/atelier.py`, `outils/studio/assets.py`, `outils/studio/routes_assets.py`, `outils/studio/web/atelier.js`, `outils/studio/web/atelier3d.js` et `outils/studio/visionneuse/main.gd`. Aucun résultat de contrôle n'est affirmé ici.

L'application lit les fichiers des projets sans y écrire : les variantes 3D et les copies PNG 2D sont rangées dans `donnees/atelier/`, les réglages de découpage dans `donnees/assets/`.

## Inventaire

Ouvrir **Création > Assets**, choisir un jeu, puis un onglet « 3D », « 2D », « Sons » ou « Mes variantes » ; leur libellé porte le nombre d'éléments.

| Onglet | Extensions |
|---|---|
| 3D | `.glb`, `.gltf`, `.fbx`, `.obj` |
| 2D | `.png`, `.jpg`, `.webp`, `.svg` |
| Sons | `.wav`, `.ogg`, `.mp3` |

- Le champ « Rechercher un nom ou un dossier » garde les fichiers dont le chemin contient tous les mots saisis.
- Le bouton **Filtres** déplie les filtres Licence, Format, Dossier, la case « Tout le projet » et le lien **Actualiser**.
- La grille s'adapte à la fenêtre (60 fichiers au plus par page), avec Précédent, Suivant, le total et la page courante. En 3D, les `.glb` et `.gltf` passent devant les autres formats.
- L'inventaire d'un jeu est calculé à la première demande puis gardé en mémoire : **Actualiser** le relit.
- Une carte montre une vignette ou « aperçu impossible » / le texte d'anomalie, le nom et la pastille de licence. Les cartes 3D et 2D ouvrent l'éditeur au clic ; une carte de son contient seulement un lecteur audio.
- **Mes variantes** liste les variantes enregistrées pour le jeu courant ; un clic sur une carte rouvre l'asset et son réglage.

### Dossiers masqués

- **Jamais listés** : `.godot`, `.git`, `build`, `node_modules`, `__pycache__`, `.venv`, `venv`, `vignettes`.
- **Masqués par défaut** : `addons`, `docs`, `_docs`, `archives`, `_archives`, `tests`, `tmp`, `scratch`, `.claude`, `captures`, et les dossiers commençant par `.codex` ou `_codex`. Cocher « Tout le projet » pour les voir.
- Si l'entrée du jeu dans `projets.json` a un champ `assets` (liste de dossiers), seuls ces dossiers sont parcourus et rien n'est masqué.

## 3D : éditeur et variantes

Un clic sur une carte 3D ouvre l'éditeur. Un `.glb` ou `.gltf` avec géométrie s'affiche dans la page (WebGL2). Un autre format (`.fbx`, `.obj`) ou un fichier sans géométrie n'a pas d'aperçu intégré : l'éditeur affiche « Rien à afficher : animation seule / sans géométrie. » ou « Le format … ne s'affiche pas dans la page : utilisez la visionneuse Godot. ».

| Section | Contenu et effet |
|---|---|
| Vue | boutons Gauche, Droite, Haut, Bas, Zoom +, Zoom -, Recentrer ; glisser pour tourner, molette pour zoomer |
| Animations (N) | liste « pose de départ » ou une animation, vitesse de 0 à 4, Pause / Reprendre |
| Échelle et orientation | échelle de 0,01 à 100, rotations X, Y, Z de −360 à 360°, dimensions affichées |
| Teinte | huit teintes prédéfinies (origine, rouge, orange, jaune, vert, bleu, violet, sombre) ou couleur libre |
| Fichier et licence | chemin, poids, date, licence et extrait ; boutons Godot et import préparé |

- La teinte multiplie les couleurs du modèle dans l'aperçu.
- **Voir dans Godot** et **Réglage Godot** apparaissent pour les `.glb`, `.gltf` et `.fbx` affichables ; **Réglage Godot** arrondit échelle et rotations à des pas de 90° avant de les enregistrer dans le studio. **Vignette Godot** apparaît pour un `.fbx` avec géométrie.
- Sous l'éditeur, un nom de 1 à 60 caractères (proposé d'office si vide) et **Enregistrer la variante** ; une variante existante propose **Mettre à jour**, **Enregistrer à part** et **Supprimer**. Le message rappelle que l'original est intact et que la variante va dans « Mes variantes ».

### Visionneuse Godot

**Voir dans Godot** ouvre une fenêtre Godot (`D:/Godot/godot.exe`), une seule à la fois. Formats affichés : `.glb`, `.gltf`, `.fbx` ; les `.obj` sont listés sans aperçu.

| Commande | Effet |
|---|---|
| glisser (bouton gauche) | tourner autour |
| molette | approcher, éloigner |
| liste puis « Lire » / « Arrêter » | animations, en boucle |
| « Échelle » | 0,001 à 1000 ; le cadrage suit, seules les dimensions montrent le changement |
| « Tourner X / Y / Z 90° » | orientation |
| liste d'affichage | matériaux d'origine, fil de fer, sans éclairage, éclairage seul |
| « Enregistrer échelle et rotation dans le studio » | écrit dans `donnees/assets/<projet>.json`, pas dans le jeu |

La fenêtre indique aussi triangles, dimensions et nombre d'animations. **Vignette Godot** crée une image PNG par une brève fenêtre Godot (60 s au plus), rangée dans `donnees/vignettes/` ; elle n'est pas générée d'office et une modification du fichier en demande une nouvelle.

## 2D : recadrage, copie PNG et planche

Un clic sur une carte 2D ouvre l'éditeur avec l'original et la copie côte à côte. Le glisser sur l'image d'origine trace le recadrage.

- **Recadrage** : Gauche, Haut, Largeur, Hauteur ; **Image entière** remet le cadre sur toute l'image.
- **Taille de la copie** : Largeur et Hauteur de 1 à 4096 px ; boutons ÷2, ×1 et ×2.
- **Teinte** : même palette et couleur libre, appliquée en multiplication à la copie.
- **Planche animée** : Colonnes (1 à 256), Lignes (1 à 256), Images (1 à 65536), Par seconde (1 à 60), **Jouer / Arrêter** et **Enregistrer le découpage**. Le découpage est écrit dans `donnees/assets/<projet>.json`, pas dans le jeu.
- **Fichier et licence** : chemin, poids, date, licence et extrait.

**Exporter une copie** produit un PNG recadré, teinté et redimensionné dans `donnees/atelier/copies/<projet>/`. Une copie existante propose **Mettre à jour**, **Enregistrer à part**, **Supprimer** et **Télécharger le PNG**. L'original n'est jamais modifié.

## Sons

La carte d'un son affiche un lecteur audio HTML5, le nom du fichier et sa pastille de licence. Elle n'a ni éditeur ni variante.

## Licences

Chaque fichier porte une pastille, le fichier de licence lu et l'extrait retenu.

| Pastille | Sens |
|---|---|
| licence libre confirmée | mots-clés libres (CC0, CC BY sans NC/SA/ND, MIT, OFL…), sans mot de restriction ni de doute |
| usage restreint | mention non commerciale, sans dérivés, tous droits réservés, usage personnel, ne pas redistribuer |
| licence à vérifier | doute (partage à l'identique, GPL/LGPL, « à vérifier », « sauf », « sans fichier de licence », « non confirmé »…), fichier non cité ou aucun mot reconnu |
| licence inconnue | aucun fichier de licence jusqu'à la racine du projet |

Règle de recherche : le premier dossier, en remontant, qui contient un fichier de licence ou license (sans extension, `.md` ou `.txt`). Dans le dossier de l'asset, tout le texte compte ; plus haut, seules les lignes qui citent le fichier ou son dossier. Sans citation explicite, le nom sans extension sert pour les restrictions et les doutes ; une licence « libre » exige des lignes qui citent le fichier.

**Limite : c'est un tri par mots-clés, pas un avis juridique.** Une pastille « libre » peut être fausse. Lire la licence avant toute diffusion.

## Import : préparé seulement

Dans **Fichier et licence** d'un modèle 3D à « licence libre confirmée », quand une destination existe, un menu **Importer vers** et le bouton **Préparer l'import** apparaissent. Le résultat affiche la destination, les dépendances introuvables et une commande PowerShell ; **Copier la commande** la copie dans le presse-papiers. L'application ne copie rien.

Destinations : les dossiers de `jeux/`, hors `coredive_3d` et `duel_clairiere`. **Aucune destination aujourd'hui** : ce sont les deux seuls dossiers de `jeux/`.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/atelier.py`, `outils/studio/assets.py`, `outils/studio/routes_assets.py`, `outils/studio/web/atelier.js`, `outils/studio/web/atelier3d.js`, `outils/studio/visionneuse/main.gd`, `outils/studio/web/index.html`.
