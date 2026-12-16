# CoreDive Challenge 3D — document de design (transposition du design v3)

Référence : `D:\ServOMorph\Jeu pour Nino\docs\v3\CoreDive Challenge — Design Document v3.md`.
Ce document ne redécrit pas le design v3 : il dit comment chaque système est transposé en 3D
et où il se trouve dans `jeux/coredive_3d/`. Les chiffres vivent dans `jeux/coredive_3d/data/*.json`.

## Boucle de jeu
HUB → portail d'un biome → salles procédurales (combat, récolte, annexes) → boss → retour au HUB
→ fabrication → biome suivant, dans l'ordre choisi par le joueur. Les quatre boss vaincus ouvrent
le Miroir du Noyau. Mort : Arène du Voile ; victoire = résurrection avec une cicatrice, défaite =
fin du run. La fin de run convertit le parcours en points de connaissance.

## Transposition 3D
| Système v3 | Version 3D | Fichiers |
|---|---|---|
| Vue de côté 2D | Troisième personne, caméra orbitale à bras ressort | `scripts/controle.gd` |
| Salles reliées par des bords d'écran | Une salle chargée à la fois, portails-arches franchis en marchant | `scripts/niveau.gd`, `scripts/salle.gd` |
| Génération par gabarits | 10 gabarits 3D (plaine, terrasses, balcons, colonnade, îlots, arène…) tirés par graine | `scripts/gabarits.gd`, `scripts/generateur.gd` |
| Directions des biomes (est, ouest, haut, bas) | Portes est/ouest, escalier en spirale vers le haut, puits vers le bas | `data/biomes/*.json` |
| Double saut, grappin | Double saut, grappin visé à la caméra sur les ancres | `scripts/joueur.gd` |
| Mêlée et distance | Arc de frappe devant le joueur ; projectile visé au centre de l'écran | `scripts/joueur.gd`, `scripts/projectile.gd` |
| Minage | Gisements frappés à l'outil, niveau de pioche exigé par matériau | `scripts/gisement.gd` |
| Établis | Établi du HUB (niveau 1), établis de biome en salle annexe, établi portable | `scripts/interactif.gd` |
| Grimoire, points de connaissance | Recette découverte puis maîtrisée contre des points, persistante | `scripts/etat_meta.gd`, `scripts/artisanat.gd` |
| 4 emplacements | Arme, armure, accessoire, outil, plus un consommable | `scripts/etat_run.gd` |
| Arène du Voile | Arène séparée, gardien spectral, monde désaturé | `scripts/arene.gd` |
| Cicatrices | Tirage par type (sang, os, âme, peur, noyau), marques visibles sur le personnage | `data/cicatrices.json`, `scripts/etat_run.gd` |
| Miroir du Noyau | Boss composé d'après l'ordre des biomes, le style de jeu et les cicatrices | `scripts/miroir.gd`, `data/miroir.json` |
| Sauvegarde | Méta-progression dans `user://meta_state.json` ; le run n'est pas sauvegardé | `scripts/etat_meta.gd` |

## Contenu
- Biomes : Galeries Verdoyantes (est, 5 à 7 salles), Mines Obscures (ouest, 6 à 8), Îles Célestes
  (haut, 7 à 9), Descente vers le Noyau (bas, 8 à 10).
- Ennemis : 15 types sur 6 comportements (au sol, volant, enraciné, sauteur, tourelle,
  téléporteur), versions d'élite, 4 porteurs de recettes.
- Boss : Gardien des Racines, Foreur Maudit, Orage Éternel, Gardien du Noyau ; Gardien du Voile
  (Veilleur des Cendres) ; Miroir du Noyau.
- Recettes : 27, sur trois niveaux d'établi ; 7 connues au départ, les autres découvertes en
  salle secrète, sur un porteur ou par victoire dans le Voile.

## Commandes
| Action | Clavier-souris | Manette (mappage standard) |
|---|---|---|
| Se déplacer | ZQSD (touches physiques) | Stick gauche |
| Courir | Maj | Gâchette droite ou clic du stick gauche |
| Caméra | Souris | Stick droit |
| Sauter, double saut | Espace | A |
| Attaquer | Clic gauche | X ou bouton d'épaule droit |
| Grappin | Clic droit ou F | Gâchette gauche |
| Interagir | E | Y |
| Consommable | R | Bouton d'épaule gauche |
| Équipement, fabrication, pause | Tab, C, Échap | définis par l'interface (`scripts/ui/`) |

Le tableau ci-dessus décrit l'intention ; la source de vérité est `scripts/controle.gd`.

## À valider (choix faits par la session en l'absence de l'utilisateur)
1. Vraie 3D en troisième personne, et non une 2,5D vue de côté.
2. Solo strict : aucun mode à plusieurs.
3. Personnage joueur et boss humanoïdes : modèles Mixamo déjà présents dans
   `jeux/duel_clairiere/assets/mixamo/`, recopiés hors git. Boss teintés par le code.
4. Ennemis, décors et effets en formes construites par le code (pas de modèles téléchargés).
5. Sons et musiques : œuvres CC0 d'OpenGameArt, choisies sur leur nom et leur durée, sans écoute.
6. Le grappin est débloqué par la fabrication de la « corde ».
7. Le niveau de pioche est celui du meilleur outil possédé, sans avoir à l'équiper.
8. Une seule salle chargée à la fois, reliée aux autres par des portails-arches.
9. Manette au mappage SDL standard ; la calibration propre à la manette PowerA du jeu de base
   n'est pas reprise.
10. Points de vie et dégâts entiers, repris du jeu de base sans rééquilibrage pour la 3D.
11. Le Miroir du Noyau utilise le modèle du joueur, en version spectrale.
12. Le run n'est pas sauvegardé en cours de route ; seule la méta-progression l'est.
13. Les trois documents satellites du design v3 n'ont pas été lus en entier : des détails qui n'y
    figurent que là peuvent manquer.
