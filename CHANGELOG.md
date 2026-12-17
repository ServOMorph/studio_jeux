# Changelog

## v0.3 — 2026-12-17

### Ajouté
- Jeu `jeux/coredive_3d` (Godot 4.5) : HUB, 4 biomes, 4 boss, fabrication, Arène du Voile, cicatrices, Miroir du Noyau, menus, sons CC0, robot de parcours ; lanceur `run_coredive.py`.
- Composants communs `commun/godot/addons/studio_monde3d`.
- Design `DESIGN/coredive_3d/`, compte rendu de mission, commande `/lancement_fable`.

### Modifié
- Éclairage des scènes retouché après relecture des captures.

## v0.2 — 2026-12-16

### Ajouté
- Base de connaissances `DOCUMENTATION/` (template du kit) et `scripts/check_docs.py`.
- Guide `DOCUMENTATION/20_guides/godot_chemin_path_windows.md` (piège du chemin `--path` sous Windows).

### Modifié
- Protocole mis à jour vers le kit v9.3 (`/start`, `/close`, `/telephone`).

## v0.1 — 2026-12-16

### Ajouté
- Architecture du studio (`ARCHITECTURE.md`) et lanceur `run.py`.
- Jeu `jeux/duel_clairiere` : duel PvP 3D en réseau à 2 joueurs (Godot 4.5), 5 personnages, tests de règles et duel automatique.
- Code commun `commun/godot/addons/studio_playtest` et outils `outils/playtest` (test de jeu commenté, porté depuis Jeux_Claude).
- Design du premier jeu (`DESIGN/mvp_duel/`), veille (`_docs/veille_github.md`), compte rendu de mission.
