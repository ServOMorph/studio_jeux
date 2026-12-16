# CoreDive Challenge 3D — cadrage (mission Fable du 2026-12-16)

Source : demande de l'utilisateur du 2026-12-16 et prompt de mission validé le même jour.
Jeu de base : `D:\ServOMorph\Jeu pour Nino` (2D, design v3), lu en lecture seule.

## Demande
- Créer dans le studio la version 3D du jeu « CoreDive Challenge ».
- Développer d'abord les composants nécessaires, puis le jeu.
- Livrable : un jeu solo complet reprenant tout le game design du jeu de base, avec des
  graphismes soignés, des sons et des musiques.
- Toutes les questions sont tranchées par la session ; chaque choix est consigné dans la liste
  « à valider » de `gdd.md`, jamais présenté comme acquis.

## Acquis (prompt validé)
- Moteur : Godot 4.5, GDScript, projet dans `jeux/coredive_3d/`, exécutable Windows dans `build/`.
- Contenu : HUB, 4 biomes procéduraux, ennemis, 4 boss, récolte, fabrication, Grimoire, points de
  connaissance, établis, 4 emplacements d'équipement, mêlée et distance, double saut et grappin,
  mort et Arène du Voile, cicatrices, Miroir du Noyau adaptatif, sauvegarde, menus, clavier-souris
  et manette.
- Ordre : A composants ; B HUB, biome 1, boss, fabrication ; C mort, Voile, cicatrices ;
  D biomes 2 à 4 ; E Miroir, fin de run, points de connaissance ; F graphismes, sons, musiques ;
  G équilibrage, export, parcours automatique.
- Priorités : un jeu qui se lance de bout en bout, puis la fidélité au design v3, puis la qualité
  visuelle et sonore, puis la propreté du code.
- Interdits : aucun push, aucune publication, aucun achat, aucun compte ; aucun asset sans licence
  CC0 lue ; aucun fichier Mixamo ni build dans git ; `jeux/duel_clairiere/` en lecture seule ;
  ne reproduire aucun jeu existant.

## Critères
- Constatables par la session : tests des règles, parcours automatique d'un run complet, exécutable
  construit et rejouant le parcours, captures relues, sons branchés et licences notées.
- Non constatables par la session (à contrôler par un humain, voir `tests_manuels.md`) : qualité des
  graphismes, des sons et des musiques, plaisir de jeu, prise en main au clavier et à la manette.

## Sources lues
- Lus : README, contexte et signaux du jeu de base, profil du joueur, design document v3 en
  entier, décisions de `questions.md`, données `game/data/*.json`.
- Écart : les trois documents satellites du design v3 n'ont pas été lus en entier.
