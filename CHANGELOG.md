# Changelog

## v0.8 — 2026-12-20

### Ajouté
- C-Studio : mise en page (tranche 29 lot 3 : thème, profils, export/import), 500 tests réussis ; correctif de l'onglet Versions (cartes rognées, changement de page du rail).
- Préparation du déroulé du 23/12 : section « Secours », étape d'écoute du chat ; clip promo avec musique (brouillon, jamais écouté).
- Jeu pour Nino : références et planches d'animations régénérées par Codex dans `game_art/propositions_*` (hors dépôt, non intégrées).

### Modifié
- Guides Titrage et Versions d'assets mis à jour (d27b29f).

## v0.7 — 2026-12-20

### Ajouté
- C-Studio : onglet « Versions » des assets rebranché dans l'Atelier, puis refait sans défilement (un asset à la fois, puces paginées, filtre « Plusieurs versions seulement ») ; icône du bouton Réglages ; jeux lancés sur l'écran 3 (`ecran_jeux` dans `preparation.py`) ; 391 tests réussis.
- Documentation : 6 guides de C-Studio écrits et 13 mis à jour (E11).
- Répétition de la démonstration : `TESTEUR/bilan_e9_repetition.md`.

### Corrigé
- `_codex/run_opencode.ps1` : le lanceur respecte le drapeau d'arrêt de l'utilisateur (code 3).

## v0.6 — 2026-12-20

### Ajouté
- DESIGN : mascotte qui marche sur les cartes et dossier d'intégration ; quatre icônes (Manette, Vidéos, Orchestrateur, Réglages) ; maquette de l'onglet Versions sans défilement ; en-tête uniforme et sous-onglets ; références CoreDive 3D (HUB, biomes, héros).

## v0.5 — 2026-12-18

### Ajouté
- C-Studio : guidage pas à pas des tests manuels (`guidage.py`, bouton « Me guider »), animations de l'interface (lots 0 à 5, ouverture), radio des musiques, versions d'assets côte à côte, séquence de lancement d'un jeu (VRAM, RAM, plein écran fenêtré), en-tête identique et écran Header.
- Reprise à l'identique de studio_jeux : `run_systeme.py` (relevé et relance des sessions et fenêtres), branché à `_contexte/on_start.md`.
- CoreDive 3D : arche et établi, caméra façon Valheim, HUB en îlots (version astra), décors des 4 mondes.

### Modifié
- `jeux/coredive_3d` et `commun/` : gabarit en îlots sans île sur la colonne des portes ; robot de test (point de passage depuis une île, assistance après 6 chutes).
- Pastilles de réponses non lues du chat ; relevé du système à chaque tour de la boucle de reprise.

### Corrigé
- Échec intermittent du robot au 3e monde (île posée sur la porte du bas).

## v0.4 — 2026-12-18

### Ajouté
- Application « C-Studio » (`run_studio.py`, `outils/studio/`) : tranches 1 à 31 (jeux, assets, chat, Orchestrateur et Monde des agents, manette, vidéos, R&D, vitesses, Consoles, Titrage, Prompts, Mise en page, Planning, réservation de VRAM, menu en 5 groupes).
- Outils `outils/bureau/` : overlays en file, bandeau avant fermeture, sauvegarde de reprise, intégrateur d'atelier, écoute vocale filtrée.
- Lanceurs `run_agents.py`, `run_demarrage.py`, `run_bureau.py` ; `TESTEUR/parcours_auto.py` ; commandes `/agent_studio`, `/prompt_overlay`.
- Déroulé de présentation `_docs/presentation_2026-12-23.md` (version 1).

### Modifié
- `_codex/run_opencode.ps1` et `run_codex.ps1` : modèle Go par défaut, entrée fermée, gardes de délai.
- `.claude/commands/lancement_fable.md` : améliorations issues de la mission.

### Corrigé
- Pastille des sous-onglets logée dans le bouton.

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
