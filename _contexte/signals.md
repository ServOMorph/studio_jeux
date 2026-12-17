# Signals — studio_jeux   (MAJ 2026-12-17)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Jouer le duel entre deux machines distantes (critère de réussite de la mission, non constaté)
  - fait quand: un duel complet joué via ZeroTier avec l'ami, même score et même vainqueur sur les deux écrans.
  - réf: `tests_manuels.md`, `jeux/duel_clairiere/README.md`.
- [P1|ouvert] Passer les 5 autres contrôles manuels du duel (clavier-souris, animations, équilibrage, machine 16 Go, test commenté au micro)
  - fait quand: chaque section de `tests_manuels.md` est validée et supprimée, ou transformée en tâche.
  - réf: `tests_manuels.md`.
- [P1|attente utilisateur] CoreDive 3D : reprendre les tranches F et G après la réinitialisation des quotas (mission en pause sur « stop » de l'utilisateur)
  - fait quand: parcours robot rejoué par l'exécutable après les retouches d'éclairage, captures de tous les lieux relues, équilibrage sans aides de test.
  - réf: `_docs/compte_rendu_mission_coredive_3d.md`, `_contexte/archive_sessions.md`, `run_coredive.py`.
- [P1|attente utilisateur] CoreDive 3D : premier essai humain (jamais lancé à la main)
  - fait quand: les 7 sections « CoreDive 3D » de `tests_manuels.md` sont validées, ou transformées en tâches.
  - réf: `tests_manuels.md`.
- [P2|attente utilisateur] Arrêter le suivi de mission du Tableau de bord (encore « en cours » et planifié au /close)
  - fait quand: `GET http://127.0.0.1:4000/api/pilotage/mission` répond `enCours: false` (arrêt à lancer par l'utilisateur, jeton requis).
  - réf: `.claude/commands/lancement_fable.md`.
- [P2|attente utilisateur] Décider des outils tiers de la veille (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé
  - fait quand: chaque recommandation de la veille est adoptée ou écartée par l'utilisateur.
  - réf: `_docs/veille_github.md`.
- [P2|attente utilisateur] Voix du test commenté : déclarer la session `studio_jeux` dans `vram_lock.py` de VertIA, ou choisir une session déjà déclarée
  - fait quand: une transcription réelle et une réponse vocale ont été produites pour une partie du duel.
  - réf: `outils/playtest/README.md`.
- [P2|ouvert] Suite du développement : première tâche faisable de la feuille de route
  - fait quand: la tâche 1 de « À faire » est close.
  - réf: `roadmap_dynamique.md`.
Backlog : 4 entrées (finding 2, amélioration 1, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- `gpt-6.3-astra` n'est pas dans `modeles_autorises` de `~/.codex/politique_delegation.json` ; accord donné oralement le 2026-12-15, fichier non modifié.
- Codex : utiliser le `codex.exe` de l'application (0.177.4) ; le CLI npm 0.154.0 refuse `gpt-6.3-astra`. Le chemin contient le numéro de version de l'application.
- Mixamo : session connectée dans le Chrome « Browser 2 ».
- Quotas Fable : réserve de -5 levée par l'utilisateur le 2026-12-16 à 21:38, puis « stop jusqu'à la réinitialisation des quotas » à 21:44.
- Tableau de bord : le suivi reprend seul après un redémarrage de son serveur (correctif du 2026-12-16).
- `scripts/check_docs.py` affiche « contrôles » avec un accent cassé dans la console Windows ; signalé à VibeObs.
- Résidus laissés hors commit : `.claude/zones.md` (ligne `design`), `.claude/commands/maintenance.md`, `_codex/`, `_contexte/maintenance_retours.md`, `_docs/regles_roadmap_dynamique.md`, `opencode.json`, `regles_validation.md`, `_docs/captures_coredive_3d/`.

## Dernière session (2026-12-17)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-17

## Décisions prises
- CoreDive Challenge 3D lancé par `/lancement_fable`, exécuté dans la session de lancement ; choix de design pris par la session, à valider (`DESIGN/coredive_3d/gdd.md`).
- Réserve de quota -5 atteinte (arrêt à 21:16), puis levée par l'utilisateur ; ensuite « stop jusqu'à la réinitialisation des quotas ».

## Livrables produits ou modifiés
- `jeux/coredive_3d/`, `commun/godot/addons/studio_monde3d/`, `run_coredive.py`, `DESIGN/coredive_3d/`, compte rendu : créés (commits 03d1f10 à cfa3ea2).
- Éclairage retouché et exécutable `build/CoreDive3D.exe` construit (non versionné, jamais lancé) : commités ou produits en fin de mission.
- `.claude/commands/lancement_fable.md` : créé, puce « Relevés interrompus » ajoutée, ancienne version dans `_archives/`.

## Hypothèses validées / invalidées
- VALIDE : run complet joué par le robot (4 biomes, 4 boss, mort, résurrection, Miroir), avec aides de test, avant les retouches d'éclairage.
- VALIDE : règles 1243/0 et interface 79/0 après les retouches.
- EN ATTENTE : essai humain, sons jamais écoutés, difficulté sans aides, exécutable jamais lancé.

## Prochaine étape exacte
À la réinitialisation des quotas : rejouer le robot et le parcours par l'exécutable, revoir les captures des Îles Célestes, puis équilibrage. Ou essayer le jeu : `python run_coredive.py dev`.

## Question bloquante pour la session suivante
Aucune (reprise sur signal de l'utilisateur).
