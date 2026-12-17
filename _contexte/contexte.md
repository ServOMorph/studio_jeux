# Contexte — studio_jeux

## Objectif (immuable sauf décision explicite)
Studio de création de jeu vidéo complet, du début jusqu'à la commercialisation

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; lanceur `python run.py` ; assets Mixamo hors git.

## État actuel (réécrit intégralement à chaque /close)
Deux jeux dans `jeux/` : `duel_clairiere` (duel PvP, joué par robots sur une machine ; duel distant non constaté)
et `coredive_3d` (solo, d'après « Jeu pour Nino » : run complet joué par robot avec aides ; jamais essayé par un humain).
CoreDive en pause : éclairage, équilibrage et essai de l'exécutable à faire.
Code commun : `commun/godot/addons/` (`studio_playtest`, `studio_monde3d`). Kit v9.3.
Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md`.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-15 : Initialisation du protocole vibecoding.
- 2026-12-15 : Godot 4.5 à la place d'Unreal ; Mixamo pour la maquette ; design des jeux dans `DESIGN/` ; liaison ZeroTier ; store visé Steam ; aucun push.
- 2026-12-16 : règles du jeu séparées de l'affichage, scènes construites par le code, pilotes interchangeables (clavier ou robot) ; code commun dans `commun/`, recopié dans chaque jeu.
- 2026-12-16 : base `DOCUMENTATION/` installée depuis le template du kit, tenue par `/close` (étape 7, sans zone dédiée).
- 2026-12-16 : second jeu `coredive_3d` (3D troisième personne, solo), design dans `DESIGN/coredive_3d/` ; composants 3D sans dépendance au jeu dans `commun/godot/addons/studio_monde3d`.
