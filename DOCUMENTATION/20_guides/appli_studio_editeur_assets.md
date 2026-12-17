---
type: guide
description: Éditeur d'assets de C-Studio : inventaire 3D, 2D et sons, visionneuse Godot, planches, licences, import préparé
tags: appli-studio, assets, licences, utilisation
maj: 2026-12-17
---

# Éditeur d'assets (page « Assets »)

Décrit `outils/studio/` au commit `ad3fdd3` (tranches 6 et 7).

**Degré de constat.** Tranche 6 (3D) : contrôlée, voir `TESTEUR/bilan_tranche6.md`. Tranche 7 (2D, sons, classement des licences, corrections de la visionneuse) : **non constatée**, contrôle en cours à la date de cette page.

Aucune modélisation ni retouche : on parcourt, on regarde, on règle un aperçu.

## Inventaire

Choisir un jeu, puis un onglet « 3D », « 2D » ou « Sons » (tranche 7 pour ces onglets).

| Onglet | Extensions |
|---|---|
| 3D | `.glb`, `.gltf`, `.fbx`, `.obj` |
| 2D | `.png`, `.jpg`, `.webp`, `.svg` |
| Sons | `.wav`, `.ogg`, `.mp3` |

- « Filtre » cherche dans le chemin ; 24 fichiers par page.
- L'inventaire d'un jeu est calculé à la première demande puis gardé en mémoire : « Actualiser » le relit.
- L'application lit les projets sans y écrire.

### Dossiers masqués

- **Jamais listés** : `.godot`, `.git`, `build`, `node_modules`, `__pycache__`, `.venv`, `venv`, `vignettes`.
- **Masqués par défaut** : `addons`, `docs`, `_docs`, `archives`, `_archives`, `tests`, `tmp`, `scratch`, `.claude`, `captures`, et les dossiers commençant par `.codex` ou `_codex`. Cocher « Tout le projet » pour les voir.
- Si l'entrée du jeu dans `projets.json` a un champ `assets` (liste de dossiers), seuls ces dossiers sont parcourus et rien n'est masqué.

## 3D : visionneuse et vignettes

« Voir en 3D » ouvre une fenêtre Godot (`D:/Godot/godot.exe`), une seule à la fois. Formats affichés : `.glb`, `.gltf`, `.fbx`. Les `.obj` sont listés sans aperçu.

| Commande | Effet |
|---|---|
| glisser (bouton gauche) | tourner autour |
| molette | approcher, éloigner |
| liste puis « Lire » / « Arrêter » | animations, en boucle |
| « Échelle » | 0,001 à 1000 ; le cadrage suit, seules les dimensions montrent le changement |
| « Tourner X / Y / Z 90° » | orientation |
| liste d'affichage | matériaux d'origine, fil de fer, sans éclairage, éclairage seul |
| « Enregistrer échelle et rotation dans le studio » | écrit dans `donnees/assets/<projet>.json`, pas dans le jeu |

La fenêtre indique aussi triangles, dimensions et nombre d'animations. Un fichier sans géométrie est signalé (« animation seule » ou « sans géométrie »).

- **Vignette** : bouton par modèle, image créée par une brève fenêtre Godot (60 s au plus), rangée dans `donnees/vignettes/`. Elle n'est pas générée d'office, et une modification du fichier en demande une nouvelle.
- Essayé à la tranche 6 : orbite, rotations, échelle, modes, animations, vignette (par événements injectés ; confort à la souris non jugé). Non essayé : enregistrement d'un réglage et réouverture.
- Défauts relevés alors (pose résiduelle entre animations, modèle large sous le panneau, fil de fer peu lisible) : corrections annoncées dans `ad3fdd3`, non constatées.

## 2D : aperçus et planches de sprites

Chaque image affiche dimensions et présence de transparence (calculées par le navigateur). « Agrandir / animer » ouvre un panneau sur fond damier :

1. saisir colonnes, lignes (1 à 256), nombre d'images si la planche n'est pas pleine, images par seconde (1 à 60) ;
2. choisir le zoom (x1, x2, x4, x8) puis « Jouer » ; « Planche entière » revient à l'image ;
3. « Enregistrer le réglage » le garde dans `donnees/assets/<projet>.json`.

Un message signale un découpage qui ne tombe pas juste.

## Sons

Lecteur du navigateur, durée et poids.

## Licences

Chaque fichier porte une pastille, le fichier de licence lu et l'extrait retenu.

| Pastille | Sens |
|---|---|
| licence libre confirmée | mots-clés libres trouvés (CC0, CC BY, MIT, OFL…), sans mot de restriction ni de doute |
| usage restreint | mention non commerciale, sans dérivés, tous droits réservés, usage personnel, « sans fichier de licence »… |
| licence à vérifier | doute (partage à l'identique, GPL, « à vérifier », « sauf »…), fichier non cité, ou aucun mot reconnu |
| licence inconnue | aucun fichier de licence jusqu'à la racine du projet |

Règle de recherche : le premier dossier, en remontant, qui contient un fichier dont le nom contient « licence » ou « license ». Dans le dossier de l'asset, tout le texte compte ; plus haut, seules les lignes qui citent le fichier ou son dossier.

**Limite : c'est un tri par mots-clés, pas un avis juridique.** Une pastille « libre » peut être fausse. Lire la licence avant toute diffusion.

## Import : préparé seulement

« Préparer l'import » n'apparaît que pour un modèle 3D à « licence libre confirmée », si une destination existe. Il affiche des commandes PowerShell ; l'application ne copie rien.

Destinations : les dossiers de `jeux/`, hors `coredive_3d` et `duel_clairiere`. **Aucune destination aujourd'hui** : ce sont les deux seuls dossiers de `jeux/`.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/assets.py`, `outils/studio/routes_assets.py`, `outils/studio/visionneuse/main.gd`, `outils/studio/web/assets.js`, `CODEUR/brief_tranche6.md`, `CODEUR/brief_tranche7.md`, `TESTEUR/bilan_tranche6.md`.
