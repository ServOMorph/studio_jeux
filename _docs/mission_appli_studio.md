# Mission — application « Studio Jeux » (lancée le 2026-12-17)

Statut du texte : cadrage issu des réponses de l'utilisateur à `/lancement_fable` ; **non validé mot pour mot**
(l'utilisateur a écrit « je ne suis plus dispo maintenant, go » avant la présentation du texte). À valider.

## Objectif
Créer l'application du studio, qui pilote le développement de chaque jeu du début à la fin : projets, phases,
métiers confiés à des agents, chat écrit et vocal avec Claude, tout visible, lisible et testable depuis l'application.
Pas de phase de game design en premier : les projets existent déjà.

## Livrable
Application Windows lancée par `python D:\ServOMorph\studio_jeux\run_studio.py`, code dans
`D:\ServOMorph\studio_jeux\outils\studio\`, ouverte dans sa propre fenêtre sur l'écran principal (1920 x 1080).
Premier rendez-vous : 14h le 2026-12-17, première version (fenêtre, sept projets, lancement et tests de Nuit Cendrée).

## Critères de réussite (depuis l'application)
1. Voir les sept projets avec leur état réel, relu dans leurs fichiers.
2. Lancer Nuit Cendrée et ses tests, lire le résultat.
3. Saisir un retour : enregistré et reçu par l'agent concerné.
4. Écrire à Claude et recevoir une réponse.
5. Parler au micro et entendre la réponse.
6. Voir quel agent travaille, et sur quoi.
1 à 3 : constatés par le TESTEUR. 4 à 6 : « préparés », essai de l'utilisateur à faire (`tests_manuels.md`).

## Projets, dans l'ordre
1. `D:\ServOMorph\Jeux_Claude` (Nuit Cendrée) 2. `D:\ServOMorph\Jeu pour Nino` (2D) et `jeux/coredive_3d` (3D)
3. `D:\ServOMorph\Ponganoid_v6` 4. `D:\ServOMorph\IA_Life` 5. `D:\ServOMorph\Jeux_2D_Auto_Claude`
6. `D:\ServOMorph\LoomKeeper_v3` 7. `D:\ServOMorph\PixelArt_Jeux_Progressif`
Chaque fiche de jeu commence par le périmètre des modes : solo (IA pour les autres joueurs si besoin), deux joueurs
en écran scindé, deux joueurs à distance (ZeroTier), plus de joueurs si besoin.

## Périmètre de fichiers
- Écriture : `D:\ServOMorph\studio_jeux` (application dans `outils/studio/`, `run_studio.py`, documentation, maquettes,
  tests) ; exception : fichier des retours de Nuit Cendrée dans `%APPDATA%`.
- Lecture seule : les sept projets (les lancer et tester y crée des caches), VibeObs, VertIA.
- Intouchable : `jeux/duel_clairiere`, `jeux/coredive_3d`, tout `CLAUDE.md`/`AGENTS.md`/`GEMINI.md`, réglages, hooks, permissions.

## Interdits
Push, publication, achat ; installation ou code tiers sans accord (installations sur D:) ; secret dans le code,
donnée sensible vers un service en ligne ; suppression d'un fichier antérieur à la mission ; arrêt d'un programme
non lancé par la mission ; moteur GPU hors portail VertIA ; `/update`. Commits locaux autorisés, un par tranche.

## Priorité
Un parcours utilisable sur Nuit Cendrée (voir, lancer, tester, saisir un retour) et le chat écrit. Peu d'écrans, fiables.

## Outils (essais du 2026-12-17, 12:07-12:12)
Godot 4.5 (`D:\Godot`), Python 3.13, Flask, Playwright, `claude -p`, Codex `gpt-6.3-astra` (binaire de l'application,
autorisé dans la politique) : essais réussis. `pywebview` : essai en échec (exception .NET) ; fenêtre à faire autrement
ou à réessayer. VertIA : « Pause utilisateur : oui » et session `studio_jeux` non déclarée : la voix attend l'utilisateur.

## Équipe
Fable (chef de projet, architecture, intégration, contrôle) ; sessions ouvertes par l'utilisateur : DESIGN, CODEUR,
TESTEUR (Sonnet), DOCUMENTATION (Haiku). Deux codeurs au plus en parallèle, sur des dossiers différents.

## Absence
Fable continue : option la plus prudente, consignée dans « À valider » du compte rendu. Arrêt seulement pour ce qui
touche aux interdits, à une installation ou à un changement d'outil.

## Travaux de repli, dans l'ordre
1. Documentation d'apprentissage. 2. Projets suivants. 3. Éditeur d'assets, 3D (parcourir, voir, animations, échelle,
orientation, matériaux, licence, import) puis 2D. 4. Écrans restants de la charte.

## Quotas
Pas de réserve : l'utilisateur dispose de réinitialisations. Commit après chaque tranche et compte rendu tenu à jour.

## Fin de mission
Compte rendu `_docs/compte_rendu_mission_appli_studio.md` (fait et moyen de contrôle, non fait, écarts, à valider,
améliorations) ; analyse et amélioration de `.claude/commands/lancement_fable.md` (ancienne version archivée dans
`_archives/`, modifications listées, aucun droit élargi) ; journal vidé seulement après constat du commit.

## Architecture retenue (chef de projet)
- Serveur local Flask sur `127.0.0.1:4100`, interface web sans étape de construction, reprise de la maquette
  `DESIGN/appli_studio/maquette/index.html`.
- Fenêtre : navigateur Edge en mode application, placé sur l'écran principal.
- Registre `outils/studio/projets.json` : seules les commandes qui y figurent peuvent être lancées.
