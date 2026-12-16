# Contexte — studio_jeux

## Objectif (immuable sauf décision explicite)
Studio de création de jeu vidéo complet, du début jusqu'à la commercialisation

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; lanceur `python run.py` ; assets Mixamo hors git.

## État actuel (réécrit intégralement à chaque /close)
Architecture du studio posée (`ARCHITECTURE.md`). Premier jeu `jeux/duel_clairiere` : duel PvP 3D à 2 joueurs,
joué de bout en bout par des robots sur une seule machine (59 tests de règles, exécutable Windows).
Non constaté : duel entre deux machines distantes, jeu au clavier et à la souris, voix du test commenté.
Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md`. Kit v9.3.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-15 : Initialisation du protocole vibecoding.
- 2026-12-15 : Godot 4.5 à la place d'Unreal ; Mixamo pour la maquette ; design des jeux dans `DESIGN/` ; liaison ZeroTier ; store visé Steam ; aucun push.
- 2026-12-16 : règles du jeu séparées de l'affichage, scènes construites par le code, pilotes interchangeables (clavier ou robot) ; code commun dans `commun/`, recopié dans chaque jeu.
- 2026-12-16 : base `DOCUMENTATION/` installée depuis le template du kit, tenue par `/close` (étape 7, sans zone dédiée).
