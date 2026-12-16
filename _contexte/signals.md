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

## Dernière session (2026-12-16)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-16

## Décisions prises
- Moteur : Godot 4.5 à la place d'Unreal. Mixamo accepté pour la maquette.
- 5 personnages au choix, arc et lapins, endurance gagnée en courant, 2 manches gagnées, clairière, ZeroTier, Steam.
- Tout le design des jeux est stocké dans `DESIGN/`.
- Délégation : Codex `gpt-6.3-astra` effort `low` (plafond 50 % sur 5 h et sur la semaine), opencode modèle par défaut, agents Claude.
- Six projets existants à intégrer au studio à terme.

## Livrables produits ou modifiés
- `ARCHITECTURE.md`, `run.py`, `tests_manuels.md`, `roadmap_dynamique.md` : créés ou mis à jour.
- `jeux/duel_clairiere/` : jeu Godot, 59 tests de règles, duel automatique à deux instances, exécutable Windows (non versionné).
- `commun/godot/addons/studio_playtest/`, `outils/playtest/`, `outils/synchroniser_commun.py` : créés.
- `DESIGN/mvp_duel/cadrage.md`, `gdd.md` ; `_docs/veille_github.md` ; `_docs/compte_rendu_mission_fable_2026-12-16.md`.
- Hors dépôt : `VibeObs/.claude/commands/lancement_fable.md` amélioré, ancienne version archivée.

## Hypothèses validées / invalidées
- VALIDE : un agent pilote Godot sans interface (import, tests, duel réseau, export).
- VALIDE : les animations Mixamo d'un personnage se réappliquent aux quatre autres (images fixes seulement).
- EN ATTENTE : duel entre deux machines distantes ; ressenti au clavier et à la souris ; voix réelle.

## Prochaine étape exacte
Jouer le duel à deux via ZeroTier (`tests_manuels.md`), puis valider ou corriger les 10 décisions de `DESIGN/mvp_duel/gdd.md`.

## Question bloquante pour la session suivante
Le duel à distance avec ton ami a-t-il fonctionné, et quels défauts as-tu relevés ?
