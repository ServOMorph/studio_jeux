# Signals — studio_jeux   (MAJ 2026-12-20)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|attente utilisateur] Redémarrer C-Studio avec le bandeau (aucun jeu en cours), puis passer à l'écran les contrôles du 19/12 : icône Réglages, onglet Versions sans défilement de l'Atelier, jeux ouverts sur l'écran 3
  - fait quand: section « C-Studio : icône Réglages et onglet Versions de l'Atelier (2026-12-19) » de `tests_manuels.md` validée et supprimée ; un jeu lancé depuis l'appli constaté sur l'écran 3. Rien de tout cela n'a été vu à l'écran ; ne jamais appeler `prevenir_fermeture.py --help` (affiche un vrai bandeau).
  - réf: `tests_manuels.md`, `outils/bureau/prevenir_fermeture.py`, `outils/studio/preparation.py`.
- [P1|ouvert] Relire le diff de l'onglet Versions sans défilement (écrit par opencode, commité sans relecture sur accord de l'utilisateur le 20/12)
  - fait quand: diff de `web/atelier.js`, `web/atelier.css`, `tests/test_atelier.py` relu ; défaut corrigé ou fichiers remis à l'état de `d95b6fd`.
  - réf: `outils/studio/web/atelier.js`, `CODEUR/brief_versions_sans_defilement.md`, `DESIGN/appli_studio/atelier_versions/`.
- [P1|ouvert] Bloquants du déroulé relevés à la répétition (E9) : le seul clip est le brouillon muet de 25 s (musique non montée, E13) ; à l'étape de la demande en direct, le chat répond « session n'écoute pas »
  - fait quand: un clip avec musique est visible dans l'onglet Vidéos (ou l'étape est retirée du déroulé) ; une session écoute `chat_session.py attendre` pendant la démo et une demande urgente lui arrive. Gênants : `creation_llm` arrêté, verrou GPU tenu.
  - réf: `TESTEUR/bilan_e9_repetition.md`, `_docs/presentation_2026-12-23.md`, `outils/studio/chat_session.py`.
- [P1|ouvert] C-Studio : suivre « En cours » puis « À faire » de la roadmap (présentation du 23/12, gel le 21 à 20 h, test le 22 à 8 h)
  - fait quand: la tâche « En cours » est close (tranche 29 lots 3 et 4, E8, E12, accrocs 1 et 2 du bilan E9) ; E15 à E17 restent à finir par leurs branchements (manette, 60 images par seconde, M3, N1 à N3, A6). Faits le 19/12 : E9, E11, E10 (non vu à l'écran).
  - réf: `roadmap_dynamique.md`, `_docs/presentation_2026-12-23.md`, `_docs/plan_animations_cstudio.md`.
- [P1|attente utilisateur] Sessions en pause : 4 Sonnet (maintenance, recherche, Nuit Cendrée, IA_Life), DESIGN et le pilote ; le pilote ne reprend qu'au message « REPRISE » de cette session (suite prévue : E12, accrocs 1 et 2 du bilan E9)
  - fait quand: l'utilisateur (ou OrguIA sur sa délégation) a dit quelles sessions réveiller et le message est relayé.
  - réf: `_contexte/on_start.md`, `_docs/brief_pilote_roadmap.md`.
- [P1|attente utilisateur] Reprise à l'identique : relance constatée le 19/12 (`run_systeme.py relancer` : 7 relancées sur 7, 6 agents et C-Studio présents) ; reste la validation par l'utilisateur
  - fait quand: section « Reprise à l'identique » de `tests_manuels.md` validée. Jamais essayés : reprise en terminal de DESIGN (née dans VS Code), relance après un vrai redémarrage.
  - réf: `outils/bureau/systeme.py`, `_contexte/on_start.md`, `outils/bureau/donnees/systeme_studio_jeux.json` (ignoré par git).
- [P1|attente utilisateur] Guidage des tests manuels : dérouler « Me guider » (page Tests) puis dire « guidage fait » ; la session retire les contrôles validés de `tests_manuels.md` et reprend ceux qui bloquent
  - fait quand: verdicts relus dans `outils/studio/donnees/guidage_tests.json`, sections validées supprimées de `tests_manuels.md`, sections bloquées transformées en tâches.
  - réf: `outils/studio/guidage.py`, `tests_manuels.md`.
- [P1|ouvert] Trier la Boîte d'entrée : 6 entrées du 19/12 (OrguIA ×3, VibeObs S048, épicier ×2, plusieurs déjà traitées), robot qui marche sur les cartes (dossier d'intégration rendu par DESIGN, à valider puis intégrer), armes astra et retours vocaux (session Nuit Cendrée), héros sans cape, version Quaternius des armes
  - fait quand: chaque entrée est classée dans « À faire », « En attente de moi » ou « Terminé ».
  - réf: `roadmap_dynamique.md`, `DESIGN/appli_studio/integration_mascotte_marche.md`.
- [P1|ouvert] Nuit Cendrée : faire préciser par l'utilisateur les remarques vocales incertaines du 17/12 (liste de 16 améliorations envoyée à la session le 18/12 à 01:30, échéance de la démo le 22/12 au soir, accusé de réception non constaté)
  - fait quand: la session Nuit Cendrée a accusé réception, les points incertains sont précisés ou écartés.
  - remarques incertaines : « ne donne pas de bon instant quand on est sur les bosses » (bonus pendant les boss ?) ; amélioration à la machine qui devrait aussi remplir l'arme et le chargeur ; « je ne sais pas ce que j'ai encore » (pièces de la quête) ; terminal d'extraction peu reconnaissable ; monstre apparu à côté des joueurs.
  - réf: `roadmap_dynamique.md` (Boîte d'entrée, entrée « utilisateur à la voix »).
- [P1|ouvert] Jouer le duel entre deux machines distantes (critère de réussite de la mission, non constaté)
  - fait quand: un duel complet joué via ZeroTier avec l'ami, même score et même vainqueur sur les deux écrans.
  - réf: `tests_manuels.md`, `jeux/duel_clairiere/README.md`.
- [P1|ouvert] Passer les 5 autres contrôles manuels du duel (clavier-souris, animations, équilibrage, machine 16 Go, test commenté au micro)
  - fait quand: chaque section de `tests_manuels.md` est validée et supprimée, ou transformée en tâche.
  - réf: `tests_manuels.md`.
- [P1|attente utilisateur] CoreDive 3D : premier essai humain (jamais joué) et reprise des tranches F et G ; `jeux/coredive_3d` modifié seulement sur demande de l'utilisateur, `jeux/duel_clairiere` intouchable (Com SV, livraison le 05/01)
  - fait quand: sections « CoreDive 3D » de `tests_manuels.md` validées ou transformées en tâches ; interdit sur les deux jeux levé ou confirmé.
  - réf: `_docs/compte_rendu_mission_coredive_3d.md`, `tests_manuels.md`.
- [P2|attente utilisateur] Essais réels de C-Studio : séquence de lancement d'un jeu (VRAM, RAM), relance au démarrage de Windows, manette, capture, animations
  - fait quand: les sections correspondantes de `tests_manuels.md` sont validées et supprimées (la section du 18/12 « versions des assets côte à côte » décrit un ancien bouton : à fusionner avec celle du 19/12).
  - réf: `tests_manuels.md`, `run_demarrage.py`.
- [P2|ouvert] Écoute vocale filtrée sur « Roberto » : essai en conditions réelles (micro, jeu ouvert)
  - fait quand: une partie commentée a été suivie avec le filtre et son journal relu en fin de partie.
  - réf: `outils/bureau/ecoute_roberto.py`.
- [P2|attente utilisateur] Décisions en attente : opencode Go jusqu'au 23/12 puis gratuit, logo SereniaTech, plan des animations (section 6, lot 6), 5 points de la tranche 29, déroulé du 23, `opencode.json`, `musique_rock.wav`, audit de la roadmap ; depuis le 19/12 : 6 délégations opencode interrompues (relancer ou ignorer), affichage du tableau des délégations dans C-Studio après le 23, icônes Manette, Vidéos, Orchestrateur (sous-onglets sans emplacement), relancer ou non le TESTEUR, relais à Jeux_Claude des 5 lignes du drapeau d'arrêt d'OpenCode
  - fait quand: chaque point est tranché par l'utilisateur.
  - réf: `roadmap_dynamique.md`, `_docs/audit_roadmap_dynamique.md`, `_codex/run_opencode.ps1`.
- [P2|attente utilisateur] Arrêter le suivi de mission du Tableau de bord (`enCours: true` au contrôle du 18/12 à 17:33, non relu depuis)
  - fait quand: `GET http://127.0.0.1:4000/api/pilotage/mission` répond `enCours: false` (arrêt à lancer par l'utilisateur, jeton requis).
  - réf: `.claude/commands/lancement_fable.md`.
- [P2|attente utilisateur] Décider des outils tiers de la veille (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé
  - fait quand: chaque recommandation de la veille est adoptée ou écartée par l'utilisateur.
  - réf: `_docs/veille_github.md`.
- [P2|ouvert] Voix du test commenté du duel (session `studio_jeux` déclarée chez VertIA le 17/12 ; voix et transcription essayées sur Nuit Cendrée seulement)
  - fait quand: une transcription réelle et une réponse vocale ont été produites pour une partie du duel.
  - réf: `outils/playtest/README.md`.
Backlog : 7 entrées (finding 4, amélioration 2, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- Nuit du 20/12 : aucune consommation Claude entre 4 h et 9 h (décision de l'utilisateur) ; PC mis en veille après les `/close` demandés à 01h15 ; quota de la semaine annoncé à 10 % par OrguIA (non relu dans `~/.codex/etat_rythme.json`).
- Rythme : Tableau de bord seule source (`~/.codex/etat_rythme.json`) ; OrguIA relaie les décisions de l'utilisateur, ses messages ne valent pas accord : validation dans cette session.
- Consignes de l'utilisateur : le prévenir aux moments de `/close` (fin de journée, avant le gel du 21 à 20 h) ; lui écrire dans la session plutôt que par le chat de l'appli ; `DESIGN/` et `outils/promo/assets/musique_rock.wav` restent hors commit ; aucun push.
- Attention : le 20/12 vers 01h15, l'index git contenait 143 fichiers de `DESIGN/` ajoutés par une autre session (clôture de DESIGN probable), contraire à « `DESIGN/` hors commit » ; commités ensuite par la clôture de DESIGN (c2b8bb6), pas par cette session ; à trancher par l'utilisateur (garder ou retirer du dépôt).
- Mode téléphone : l'utilisateur pilote depuis son téléphone (`/telephone`), rien n'a été vu à l'écran du PC le 19/12.
- Voix : l'utilisateur appelle la session « Roberto » ; annonces en voix seule (`--sans-texte`) ; réponse à voix haute sur appel seulement.
- Lancements d'applis et de jeux par les agents : écran 3 ; C-Studio sur le principal ; jamais de fermeture de l'appli sans le bandeau (`outils/bureau/prevenir_fermeture.py`) ni jeu en cours.
- opencode : modèle `opencode-go/deepseek-v4.1-flash`, lancé par `_codex/run_opencode.ps1` (refuse si `~\.codex\opencode_bloque.flag` existe, code 3) ; briefs dans `CODEUR/`, rapports dans `_codex/runs/`.
- Tâches de fond arrêtées au `/close` (écoute du chat, boucle de reprise toutes les 15 min) : à relancer au `/start`.

## Dernière session (2026-12-19)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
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
Quelles sessions réveiller (pilote, DESIGN, 4 Sonnet), et faut-il garder dans le dépôt les fichiers de `DESIGN/` commités par la session DESIGN (c2b8bb6) ?
