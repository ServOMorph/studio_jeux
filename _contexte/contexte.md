# Contexte — studio_jeux

## Objectif (immuable sauf décision explicite)
Studio de création de jeu vidéo complet, du début jusqu'à la commercialisation

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; lanceur `python run.py` ; assets Mixamo hors git.

## État actuel (réécrit intégralement à chaque /close)
Application « C-Studio » (`python run_studio.py`, Flask 127.0.0.1:4100, fenêtre Edge) : pilotage des jeux par agents, menu en 5 groupes ; 353 tests réussis le 2026-12-18.
Cap : gel le 21/12 à 20 h, test complet le 22 à 8 h, présentation le 23 à Nino. Mission Com SV avec VibeObs jusqu'au 11/01.
Deux jeux dans `jeux/` (`duel_clairiere`, `coredive_3d`), intouchables tant que l'utilisateur n'a pas levé l'interdit.
Outils : `outils/studio/`, `outils/bureau/`, lanceurs `_codex/` (opencode, Codex), `run_agents.py`. Kit v9.3.
Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md`.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-15 : Initialisation du protocole vibecoding.
- 2026-12-15 : Godot 4.5 à la place d'Unreal ; Mixamo pour la maquette ; design des jeux dans `DESIGN/` ; liaison ZeroTier ; store visé Steam ; aucun push.
- 2026-12-16 : règles du jeu séparées de l'affichage, scènes construites par le code, pilotes interchangeables (clavier ou robot) ; code commun dans `commun/`, recopié dans chaque jeu.
- 2026-12-16 : base `DOCUMENTATION/` installée depuis le template du kit, tenue par `/close` (étape 7, sans zone dédiée).
- 2026-12-16 : second jeu `coredive_3d` (3D troisième personne, solo), design dans `DESIGN/coredive_3d/` ; composants 3D sans dépendance au jeu dans `commun/godot/addons/studio_monde3d`.
- 2026-12-17 : application C-Studio (Flask local + fenêtre Edge en mode application) dans `outils/studio/` ; développement par tranches en atelier (`CODEUR/atelier_*`), codées par opencode, intégrées par `outils/bureau/integrer_atelier.py`.
- 2026-12-17 : équipe en zones-agents (DESIGN, CODEUR, TESTEUR, DOCUMENTATION, RECHERCHE) ; Fable chef de projet ; une demande d'une autre session attend la validation de l'utilisateur.
- 2026-12-17 : cap du 23/12 (présentation à Nino, surprise) et mission Com SV avec VibeObs ; IA locale par le portail VertIA seulement, session `studio_jeux` déclarée.
