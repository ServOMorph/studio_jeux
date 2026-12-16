# studio_jeux

## Objectif
Studio de création de jeux vidéo complet, du début jusqu'à la commercialisation.

## Stack
Godot 4.5 (GDScript), PC Windows. Un projet Godot par jeu dans `jeux/`.

## Structure
Voir `ARCHITECTURE.md` : `DESIGN/` (design des jeux), `jeux/` (projets Godot), `commun/` (code partagé),
`outils/` (outils Python), `_docs/` (documentation de travail).

## Lancer
`python run.py aide`

## État actuel
Architecture du studio posée. Premier jeu `jeux/duel_clairiere` : duel PvP 3D à 2 joueurs, joué de
bout en bout par des robots sur une seule machine (59 tests de règles, exécutable Windows).
Non constaté : duel entre deux machines distantes, jeu au clavier et à la souris, voix du test commenté.
Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md`.
