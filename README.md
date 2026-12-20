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
- Application « C-Studio » : `python run_studio.py` (pilotage des jeux par agents, menu en 5 groupes, animations, guidage des tests manuels, onglet Versions des assets, mise en page ; 500 tests réussis le 2026-12-20). Présentation le 2026-12-23.
- Reprise à l'identique des sessions et fenêtres : `python run_systeme.py voir` (voir `_contexte/on_start.md`).
- `jeux/duel_clairiere` : duel PvP 3D à 2 joueurs, joué par des robots sur une seule machine ; duel distant non constaté.
- `jeux/coredive_3d` : jeu solo en 3D (`python run_coredive.py aide`). Run complet joué par un robot avec aides de test ;
  jamais essayé par un humain, pas équilibré.

Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md`.
