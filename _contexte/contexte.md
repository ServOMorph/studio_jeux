# Contexte — studio_jeux

## Objectif (immuable sauf décision explicite)
Studio de création de jeu vidéo complet, du début jusqu'à la commercialisation

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; lanceur `python run.py` ; assets Mixamo hors git.

## État actuel (réécrit intégralement à chaque /close)
Application « C-Studio » (`python run_studio.py`, Flask 127.0.0.1:4100, fenêtre Edge) : menu en 5 groupes, animations, guidage des tests, onglet Versions sans défilement dans l'Atelier, mise en page (lot 3 de la tranche 29) ; 500 tests réussis le 2026-12-20 ; serveur relancé le 20/12, rien vu à l'écran.
Reprise à l'identique : `python run_systeme.py relever|voir|choisir|relancer` ; seule DESIGN rouverte le 20/12. Cap : gel le 21/12 à 20 h, test le 22 à 8 h, présentation le 23 à Nino ; mission Com SV avec VibeObs jusqu'au 11/01.
Jeu pour Nino (`D:\ServOMorph\Jeu pour Nino`, hors dépôt) : refonte visuelle par Codex gpt-6.3-astra le 20/12 (accueil, hub, biome 1 non commités ; planches d'animations dans `game_art/propositions_*`, non intégrées, verdict de l'utilisateur attendu).
Deux jeux dans `jeux/` : `duel_clairiere` intouchable ; `coredive_3d` modifié sur accord de l'utilisateur, jamais joué par un humain. Outils : `outils/studio/`, `outils/bureau/`, lanceurs `_codex/`, rythme par Tableau de bord via OrguIA. Kit v9.3.
Suivi : `roadmap_dynamique.md`, `tests_manuels.md`. Base de connaissances : `DOCUMENTATION/INDEX.md` (guides à jour au 20/12).

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-16 : règles du jeu séparées de l'affichage, scènes construites par le code, pilotes interchangeables (clavier ou robot) ; code commun dans `commun/`, recopié dans chaque jeu.
- 2026-12-16 : base `DOCUMENTATION/` installée depuis le template du kit, tenue par `/close` (étape 7, sans zone dédiée).
- 2026-12-16 : second jeu `coredive_3d` (3D troisième personne, solo), design dans `DESIGN/coredive_3d/` ; composants 3D sans dépendance au jeu dans `commun/godot/addons/studio_monde3d`.
- 2026-12-17 : application C-Studio (Flask local + fenêtre Edge en mode application) dans `outils/studio/` ; développement par tranches en atelier (`CODEUR/atelier_*`), codées par opencode, intégrées par `outils/bureau/integrer_atelier.py`.
- 2026-12-17 : équipe en zones-agents (DESIGN, CODEUR, TESTEUR, DOCUMENTATION, RECHERCHE) ; Fable chef de projet ; une demande d'une autre session attend la validation de l'utilisateur.
- 2026-12-17 : cap du 23/12 (présentation à Nino, surprise) et mission Com SV avec VibeObs ; IA locale par le portail VertIA seulement, session `studio_jeux` déclarée.
- 2026-12-18 : Tableau de bord donne le rythme à toutes les sessions (`~/.codex/etat_rythme.json`) ; Sonnet en pause, Fable chef de projet ; `jeux/coredive_3d` modifiable sur demande explicite, `duel_clairiere` intouchable.
- 2026-12-18 : reprise à l'identique par relevé (`outils/bureau/systeme.py`) : conversations reprises par `claude --resume` sans consigne, aucune action rejouée seule, refus si rythme bloquant ou fichier `_contexte/pas_de_relance` ; l'utilisateur choisit les sessions à rouvrir.
- 2026-12-19 : OrguIA relaie les consignes de rythme de l'utilisateur, sans valoir accord (validation dans la session) ; `_codex/run_opencode.ps1` refuse tout lancement si le drapeau `~\.codex\opencode_bloque.flag` existe (code 3) ; onglet Versions des assets rebranché dans l'Atelier, sans défilement.
- 2026-12-20 : Codex `gpt-6.3-astra` (voulu par l'utilisateur, écart avec `AGENTS.md` de Jeu pour Nino) pour le visuel de Jeu pour Nino ; écriture limitée à `game_art` et aux fichiers visuels, animations régénérées depuis références validées, propositions non intégrées avant verdict.
