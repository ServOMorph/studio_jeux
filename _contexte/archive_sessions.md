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

---
# Session du 2026-12-18

## Décisions prises
- Application « C-Studio » (`python run_studio.py`, Flask 127.0.0.1:4100) construite par tranches : brief, atelier, opencode, contrôle, intégration, commit local.
- Cap : gel le 21/12 à 20 h, test complet le 22 à 8 h, présentation le 23 à Nino (cadeau surprise).
- Mission Com SV avec VibeObs (planning commun, livraisons du 05/01, jeu surprise du 11/01).
- Sessions Sonnet arrêtées le 17/12 à 19:52, Fable seule ; délégation à opencode Go et Codex.
- Lancements sur l'écran 3, bandeau avant toute fermeture de l'appli, overlays validés par un clic.

## Livrables produits ou modifiés
- `outils/studio/` : tranches 1 à 31 (dont menu en 5 groupes, VRAM, Monde avec VibeObs) ; 353 tests réussis le 18/12 à 00:33.
- `outils/bureau/` : overlays, reprise, intégrateur d'atelier, écoute filtrée « Roberto » (4 tests réussis).
- `run_studio.py`, `run_agents.py`, `run_demarrage.py`, `run_bureau.py`, `TESTEUR/parcours_auto.py`, lanceurs `_codex/`.
- `_docs/presentation_2026-12-23.md` (version 1), commandes `/agent_studio`, `/prompt_overlay`.
- Correctif de la pastille des sous-onglets (`9998bea`).

## Hypothèses validées / invalidées
- VALIDE : test de Nuit Cendrée à la voix (campagne à deux, 17/12) ; parcours automatique 30 passages sans accroc.
- INVALIDE : serveur lancé avec `pythonw` (terminaux qui clignotent) -> `python.exe` caché.
- EN ATTENTE : filtre vocal en conditions réelles ; robot qui marche (DESIGN) non relu ; essais de l'utilisateur.

## Prochaine étape exacte
Trier la Boîte d'entrée (robot qui marche de DESIGN à relire puis intégrer, transparence des cartes), puis reprendre « En cours » de la roadmap : `menu_titres.css` et fonds de cartes.

## Question bloquante pour la session suivante
Les sessions Sonnet (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life) reprennent-elles, et quand ?

---
# Session du 2026-12-19

## Décisions prises
- Utilisateur (au téléphone) : consigne d'OrguIA validée, 5 sessions Sonnet en pause, autonomie jusqu'à 17 h ; corrections confiées à opencode ; commits locaux ; tout commiter au `/close` du 20/12.
- Lanceur OpenCode : 5 lignes de contrôle du drapeau d'arrêt (S048) au lieu du remplacement complet par le template de VibeObs.
- Aucune consommation Claude entre 4 h et 9 h le 20/12 ; pilote à l'arrêt jusqu'à « REPRISE ».

## Livrables produits ou modifiés
- `DOCUMENTATION/20_guides/` : 6 guides écrits, 13 mis à jour par opencode (E11), non relus sauf un ; `check_docs` sans écart.
- `outils/studio/web/` : icône Réglages, onglet Versions de l'Atelier puis version sans défilement (diff non relu) ; `preparation.py` (`ecran_jeux`, pilote) ; 391 tests réussis.
- `_codex/run_opencode.ps1` (d7a2380) ; `TESTEUR/bilan_e9_repetition.md` (pilote) ; `tests_manuels.md` (section du 19/12) ; `CHANGELOG.md` v0.7.

## Hypothèses validées / invalidées
- VALIDE : reprise à l'identique au `/start` (7 relancées sur 7).
- INVALIDE : remplacer le lanceur par le template de VibeObs (2 tests en échec) -> pivot vers l'insertion de 5 lignes.
- EN ATTENTE : tout ce qui se voit à l'écran (C-Studio non redémarré) ; placement des jeux sur l'écran 3 (constaté par le pilote seul).

## Prochaine étape exacte
Au retour de l'utilisateur au PC : redémarrer C-Studio avec le bandeau, passer la section du 19/12 de `tests_manuels.md`, relire le diff de l'onglet Versions sans défilement. Puis traiter les deux bloquants du bilan E9 (clip avec musique, écoute du chat) et réveiller le pilote par « REPRISE » pour E12. Relancer l'écoute du chat et la boucle de reprise.

## Question bloquante pour la session suivante
Quelles sessions réveiller (pilote, DESIGN, 4 Sonnet) ?

---
## Dernière session (2026-12-20)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-20

## Décisions prises
- Utilisateur : seule DESIGN rouverte ; ne pas écouter le chat ; Codex gpt-6.3-astra pour refaire les visuels de Jeu pour Nino (accueil, hub, biome 1, animations), title.gd et hub.gd autorisés pour le visuel seul ; 5 références du lot 4 validées ; fermeture de la session [33fad4] validée ; boucle de reprise et écoute du chat arrêtées.
- Tranche 29 lot 3 (mise en page) intégrée par la session ; diff de l'onglet Versions relu et corrigé ; guides Titrage et Versions mis à jour.

## Livrables produits ou modifiés
- `outils/studio/` (mise_en_page, atelier) : lot 3 et correctif des cartes, 500 tests, navigateur invisible ; rien vu à l'écran.
- `DOCUMENTATION/20_guides/` : 2 guides mis à jour (d27b29f).
- Jeu pour Nino (hors dépôt, non commité) : refonte visuelle accueil, hub, biome 1 ; références et planches d'animations (sol, volant, projectile, gardien 8 sur 9) dans `game_art/propositions_*`, non intégrées.

## Hypothèses validées / invalidées
- VALIDE : 5 références du lot 4 (utilisateur) ; planches Codex conformes en taille d'après Pillow.
- EN ATTENTE : fidélité et fluidité des planches, lot 5e partiel, rendu en jeu ; contrôles à l'écran de C-Studio.

## Prochaine étape exacte
Au retour de l'utilisateur au PC : verdict sur les planches de Jeu pour Nino, fermer la session [33fad4], redémarrer C-Studio avec le bandeau et passer les sections du 19 et du 20/12 de `tests_manuels.md`. Plan Fable du 21/12 (ordre 1 à 11 h) soumis à son accord.

## Question bloquante pour la session suivante
Les planches de Jeu pour Nino sont-elles à intégrer, à refaire, ou à compléter (mort du gardien, joueur) ?
