# Signals — studio_jeux   (MAJ 2026-12-18)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Reprise à l'identique : au prochain `/start`, constater le retour des 6 agents actifs (pilote, maintenance, recherche, DESIGN, Nuit Cendrée, IA_Life) et de C-Studio, avec leur conversation et leur fenêtre
  - fait quand: après `python run_systeme.py relancer` (étape 4 de `_contexte/on_start.md`), `ListAgents` et `python run_systeme.py voir` montrent les 7 entrées revenues ; section « Reprise à l'identique » de `tests_manuels.md` validée. Jamais essayés : reprise en terminal de DESIGN (née dans VS Code), relance après un vrai redémarrage.
  - réf: `outils/bureau/systeme.py`, `_contexte/on_start.md`, `outils/bureau/donnees/systeme_studio_jeux.json` (ignoré par git).
- [P1|ouvert] C-Studio : suivre « En cours » puis « À faire » de la roadmap (présentation du 23/12, gel le 21 à 20 h, test le 22 à 8 h)
  - fait quand: la tâche « En cours » est close (guides `doc_cstudio` relus, tranche 29 lots 3 et 4, E8 à E12) ; E15 à E17 restent à finir par leurs branchements (manette, 60 images par seconde, M3, N1 à N3, A6).
  - réf: `roadmap_dynamique.md`, `_docs/presentation_2026-12-23.md`, `_docs/plan_animations_cstudio.md`.
- [P1|attente utilisateur] Guidage des tests manuels : dérouler « Me guider » (page Tests) puis dire « guidage fait » ; la session retire les contrôles validés de `tests_manuels.md` et reprend ceux qui bloquent
  - fait quand: verdicts relus dans `outils/studio/donnees/guidage_tests.json`, sections validées supprimées de `tests_manuels.md`, sections bloquées transformées en tâches.
  - réf: `outils/studio/guidage.py`, `tests_manuels.md`.
- [P1|ouvert] Trier ce qui reste en Boîte d'entrée : robot qui marche sur les cartes (DESIGN, à valider puis intégrer), armes astra et retours vocaux (session Nuit Cendrée), héros sans cape de la charte des biomes (GLB Repos/Course/Attaque/Saut à intégrer, modélisé par Codex via DESIGN, pas ici), version Quaternius des armes
  - fait quand: chaque entrée est classée dans « À faire », « En attente de moi » ou « Terminé ».
  - réf: `roadmap_dynamique.md`, `DESIGN/appli_studio/mascotte_marche.js`.
- [P1|ouvert] Nuit Cendrée : faire préciser par l'utilisateur les remarques vocales incertaines du 17/12 (liste de 16 améliorations envoyée à la session le 18/12 à 01:30, échéance de la démo le 22/12 au soir, accusé de réception non constaté)
  - fait quand: la session Nuit Cendrée a accusé réception, les points incertains sont précisés ou écartés.
  - remarques incertaines : « ne donne pas de bon instant quand on est sur les bosses » (bonus pendant les boss ?) ; amélioration à la machine qui devrait aussi remplir l'arme et le chargeur ; « je ne sais pas ce que j'ai encore » (pièces de la quête) ; terminal d'extraction peu reconnaissable ; monstre apparu à côté des joueurs.
  - réf: `roadmap_dynamique.md` (Boîte d'entrée, entrée « utilisateur à la voix »).
- [P1|attente utilisateur] Sessions Sonnet en pause (repère 5 h dépassé, 61 % pour 51,8 % à 17:25) : reprise au message « REPRISE Sonnet » de Tableau de bord, à relayer à recherche, Nuit Cendrée et DESIGN
  - fait quand: le message « REPRISE Sonnet » est reçu et relayé.
  - réf: `_contexte/reprise_equipe.md`, `_contexte/on_start.md` (étape 9).
- [P1|ouvert] Jouer le duel entre deux machines distantes (critère de réussite de la mission, non constaté)
  - fait quand: un duel complet joué via ZeroTier avec l'ami, même score et même vainqueur sur les deux écrans.
  - réf: `tests_manuels.md`, `jeux/duel_clairiere/README.md`.
- [P1|ouvert] Passer les 5 autres contrôles manuels du duel (clavier-souris, animations, équilibrage, machine 16 Go, test commenté au micro)
  - fait quand: chaque section de `tests_manuels.md` est validée et supprimée, ou transformée en tâche.
  - réf: `tests_manuels.md`.
- [P1|attente utilisateur] CoreDive 3D : premier essai humain (jamais joué) et reprise des tranches F et G ; `jeux/coredive_3d` modifié seulement sur demande de l'utilisateur (arche, établi, caméra, HUB, biomes, gabarit commun faits le 18/12), `jeux/duel_clairiere` intouchable (Com SV, livraison le 05/01)
  - fait quand: sections « CoreDive 3D » de `tests_manuels.md` validées ou transformées en tâches ; interdit sur les deux jeux levé ou confirmé.
  - réf: `_docs/compte_rendu_mission_coredive_3d.md`, `tests_manuels.md`.
- [P2|attente utilisateur] Essais réels de C-Studio : séquence de lancement d'un jeu (VRAM, RAM), relance au démarrage de Windows, manette, capture, animations
  - fait quand: les sections correspondantes de `tests_manuels.md` sont validées et supprimées.
  - réf: `tests_manuels.md`, `run_demarrage.py`.
- [P2|ouvert] Écoute vocale filtrée sur « Roberto » : essai en conditions réelles (micro, jeu ouvert)
  - fait quand: une partie commentée a été suivie avec le filtre et son journal relu en fin de partie.
  - réf: `outils/bureau/ecoute_roberto.py`.
- [P2|attente utilisateur] Décisions en attente : opencode Go jusqu'au 23/12 puis gratuit, logo SereniaTech, plan des animations (section 6, lot 6), 5 points de la tranche 29, déroulé du 23, `opencode.json`, `musique_rock.wav`, audit de la roadmap
  - fait quand: chaque point de « En attente de moi » de la roadmap est tranché.
  - réf: `roadmap_dynamique.md`, `_docs/audit_roadmap_dynamique.md`.
- [P2|attente utilisateur] Arrêter le suivi de mission du Tableau de bord (toujours `enCours: true` au contrôle du 18/12 à 17:33)
  - fait quand: `GET http://127.0.0.1:4000/api/pilotage/mission` répond `enCours: false` (arrêt à lancer par l'utilisateur, jeton requis).
  - réf: `.claude/commands/lancement_fable.md`.
- [P2|attente utilisateur] Décider des outils tiers de la veille (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé
  - fait quand: chaque recommandation de la veille est adoptée ou écartée par l'utilisateur.
  - réf: `_docs/veille_github.md`.
- [P2|ouvert] Voix du test commenté du duel (session `studio_jeux` déclarée chez VertIA le 17/12 ; voix et transcription essayées sur Nuit Cendrée seulement)
  - fait quand: une transcription réelle et une réponse vocale ont été produites pour une partie du duel.
  - réf: `outils/playtest/README.md`.
- [P2|ouvert] Prévenir DESIGN : le code commun `gabarits.gd` a changé (île latérale retirée de la colonne des portes, commit `c59b888`) ; sa copie d'atelier `atelier_spawn` est restée à l'ancienne version
  - fait quand: la session DESIGN a accusé réception et mis sa copie à jour.
  - réf: `commun/godot/addons/studio_monde3d/gabarits.gd`.
- [P2|ouvert] Shorts et clip promo délégués à la file Shorts (demande `20261218-102704-d58815`, état « nouvelle » le 18/12 à 10:27, traitée seulement si une session Shorts est ouverte) ; logo SereniaTech, durée, format et musique à trancher par l'utilisateur
  - fait quand: vidéo livrée dans l'onglet Vidéos, ou demande abandonnée.
  - réf: `roadmap_dynamique.md` (E13), `_docs/archives/roadmap_dynamique_fait.md`.
Backlog : 7 entrées (finding 4, amélioration 2, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- Rythme : Tableau de bord seule source (`~/.codex/etat_rythme.json`) ; au relevé de 17:25 Claude NORMAL (5 h 61 %, semaine 75 %), boost Fable actif jusqu'au 03/01/2027 17 h (seuils d'arrêt 5 h 90 %, semaine 88 %), Sonnet en pause, Codex ARRETER (seulement par `node D:\ServOMorph\TableauDeBord\scripts\lancer-codex.js`), délégations à Antigravity et aux deux OpenCode.
- Consignes de l'utilisateur : le prévenir aux moments de `/close` (fin de journée, avant le gel du 21 à 20 h) ; lui écrire dans la session plutôt que par le chat de l'appli ; `DESIGN/` et `outils/promo/assets/musique_rock.wav` restent hors commit.
- Voix : l'utilisateur appelle la session « Roberto » ; annonces en voix seule (`--sans-texte`) ; réponse à voix haute sur appel seulement.
- Lancements d'applis et de jeux par les agents : écran 3 ; C-Studio sur le principal ; jamais de fermeture de l'appli sans le bandeau (`outils/bureau/prevenir_fermeture.py`) ni jeu en cours.
- opencode : modèle `opencode-go/deepseek-v4.1-flash`, 8 agents au plus ; shorts et clip promo par la file Shorts seulement ; VibeObs mène un chantier général de redémarrage du PC et de sauvegarde Drive (lecture seule de ce dossier), aucun format commun fixé : le relevé de `run_systeme.py` lui a été remonté.
- Tâches de fond de la session (écoute du chat, boucle de reprise et de relevé toutes les 15 min) s'arrêtent avec elle ; à relancer au `/start`.
- Résidus hors commit : `DESIGN/` (environ 340 Mo, copie atelier_spawn comprise), `outils/promo/assets/musique_rock.wav`.

## Dernière session (2026-12-18)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-18

## Décisions prises
- Tableau de bord donne le rythme (boost Fable jusqu'au 03/01/2027, Sonnet en pause, Codex par `lancer-codex.js`) ; consignes relayées aux agents.
- Animations de l'interface : lots 0 à 3, lot 4 réduit, ouverture du lot 5 ; lot 6 et branchements restants après l'événement.
- `jeux/coredive_3d` modifié sur accord : arche, établi, caméra, HUB (version astra), biomes, gabarit en îlots du code commun.
- Guidage pas à pas des tests manuels (jeux, puis C-Studio et hors jeux).
- Reprise à l'identique de studio_jeux : relevé des sessions et fenêtres (`run_systeme.py`), branché au `/start` ; rouvrir les 6 agents actifs et C-Studio.

## Livrables produits ou modifiés
- `outils/studio/` : `guidage.py`, `web/guidage.js`, `web/animations.js`, radio, versions d'assets, séquence de lancement (VRAM), en-tête uniforme et écran Header, pastilles du chat ; 386 tests réussis.
- `outils/bureau/` : `systeme.py`, `run_systeme.py`, `tests/test_systeme.py`, `reprise.py` ; 62 tests réussis.
- `jeux/coredive_3d` : `robot.gd`, `hub.gd`, `decors.gd`, gabarit commun ; 1243 + 79 tests, parcours du robot 12 sur 12 au 3e monde.
- `_contexte/on_start.md` (étapes 4 et 5), `roadmap_dynamique.md`, `tests_manuels.md`, `CHANGELOG.md` v0.5.

## Hypothèses validées / invalidées
- VALIDE : l'échec intermittent du robot au 3e monde venait d'une île du gabarit « ilots » posée sur la porte du bas (4 échecs sur 24 graines, 0 sur 12 après correction).
- VALIDE : relance réelle d'une conversation par `claude --resume` avec fenêtre placée au pixel près (conversation d'essai jetable).
- EN ATTENTE : reprise de DESIGN (VS Code) en terminal et relance après un vrai redémarrage ; chute en boucle du robot sur l'escalier en spirale (graine 211 avant correction) ; essais humains (CoreDive, guidage, manette, 60 images par seconde).

## Prochaine étape exacte
Au `/start`, l'étape 4 de `_contexte/on_start.md` lance `python run_systeme.py relancer` : constater par `ListAgents` et `python run_systeme.py voir` que les 6 agents et C-Studio sont revenus (DESIGN compris), puis valider la section « Reprise à l'identique » de `tests_manuels.md`. Ensuite : retours du guidage (« guidage fait »), puis Boîte d'entrée.

## Question bloquante pour la session suivante
Aucune.
