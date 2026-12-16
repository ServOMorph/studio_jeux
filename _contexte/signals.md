# Signals — studio_jeux   (MAJ 2026-12-16)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Jouer le duel entre deux machines distantes (critère de réussite de la mission, non constaté)
  - fait quand: un duel complet joué via ZeroTier avec l'ami, même score et même vainqueur sur les deux écrans.
  - réf: `tests_manuels.md`, `jeux/duel_clairiere/README.md`.
- [P1|ouvert] Passer les 5 autres contrôles manuels (clavier-souris, animations, équilibrage, machine 16 Go, test commenté au micro)
  - fait quand: chaque section de `tests_manuels.md` est validée et supprimée, ou transformée en tâche.
  - réf: `tests_manuels.md`.
- [P2|attente utilisateur] Décider des outils tiers de la veille (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé
  - fait quand: chaque recommandation de la veille est adoptée ou écartée par l'utilisateur.
  - réf: `_docs/veille_github.md`.
- [P2|attente utilisateur] Voix du test commenté : déclarer la session `studio_jeux` dans `vram_lock.py` de VertIA, ou choisir une session déjà déclarée
  - fait quand: une transcription réelle et une réponse vocale ont été produites pour une partie du duel.
  - réf: `outils/playtest/README.md`.
- [P2|ouvert] Suite du développement : première tâche faisable de la feuille de route
  - fait quand: la tâche 1 de « À faire » est close.
  - réf: `roadmap_dynamique.md`.

## Contexte chaud
- `gpt-6.3-astra` n'est pas dans `modeles_autorises` de `~/.codex/politique_delegation.json` ; accord donné oralement le 2026-12-15, fichier non modifié.
- Codex : utiliser le `codex.exe` de l'application (0.177.4) ; le CLI npm 0.154.0 refuse `gpt-6.3-astra`. Le chemin contient le numéro de version de l'application.
- Mixamo : session connectée dans le Chrome « Browser 2 ».
- Aucun relevé de quota Fable reçu pendant la mission ; dernier relevé lu : 00 h 34, 37 %.
- Kit v9.3 appliqué (commit local 713c807) ; `DOCUMENTATION/` et `scripts/check_docs.py` installés par VibeObs, commités avec ce `/close`. Ce `/close` est le premier essai réel de l'étape 7 sans zone documentaire.
- `scripts/check_docs.py` affiche « contr�les » (accent cassé) dans la console Windows ; signalé à VibeObs.
- Résidus antérieurs à la session, laissés hors commit : `.claude/zones.md` (ligne `design`), `.claude/commands/maintenance.md`, `_codex/`, `_contexte/maintenance_retours.md`, `_docs/regles_roadmap_dynamique.md`, `opencode.json`, `regles_validation.md`.

## Dernière session (2026-12-16)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-16

## Décisions prises
- Moteur : Godot 4.5 à la place d'Unreal ; Mixamo pour la maquette ; 5 personnages, arc et lapins, 2 manches gagnées, clairière, ZeroTier, Steam.
- Tout le design des jeux est stocké dans `DESIGN/`.
- Délégation : Codex `gpt-6.3-astra` effort `low` (plafond 50 %), opencode modèle par défaut, agents Claude.
- Base `DOCUMENTATION/` installée depuis le template du kit (par VibeObs, accord de l'utilisateur) ; `/update` v9.2 -> v9.3 confirmé par l'utilisateur.
- Reprise du développement refusée par l'utilisateur ; les 5 actions ouvertes sont classées « plus tard ».

## Livrables produits ou modifiés
- `jeux/duel_clairiere/` : duel Godot, 59 tests de règles, duel automatique à deux instances, exécutable Windows (non versionné).
- `ARCHITECTURE.md`, `run.py`, `tests_manuels.md`, `DESIGN/mvp_duel/`, `commun/`, `outils/playtest/`, `_docs/veille_github.md`, compte rendu de mission : créés.
- `DOCUMENTATION/20_guides/godot_chemin_path_windows.md` et sa ligne d'`INDEX.md` : créés ; `check_docs.py` passe.
- Hors dépôt : `VibeObs/.claude/commands/lancement_fable.md` amélioré, ancienne version archivée.

## Hypothèses validées / invalidées
- VALIDE : un agent pilote Godot sans interface (import, tests, duel réseau, export).
- VALIDE : le blocage du test réseau venait du chemin `--path` à barres inverses (corrigé par `as_posix()`).
- EN ATTENTE : duel entre deux machines distantes ; ressenti clavier et souris ; voix réelle.

## Prochaine étape exacte
Jouer le duel à deux via ZeroTier (`tests_manuels.md`), puis valider ou corriger les 10 décisions de `DESIGN/mvp_duel/gdd.md`.

## Question bloquante pour la session suivante
Le duel à distance avec ton ami a-t-il fonctionné, et quels défauts as-tu relevés ?
