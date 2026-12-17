# Archive des sessions — studio_jeux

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

---
# Session du 2026-12-17 (CoreDive 3D, close de la nuit du 16 au 17)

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
