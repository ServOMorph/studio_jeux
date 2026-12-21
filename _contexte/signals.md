# Signals — studio_jeux   (MAJ 2026-12-21)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|attente utilisateur] Jeu pour Nino : animations intégrées par Codex le 21/12 (17 planches, gardien blessure, pause et écrasement régénérés, GUT 49/49), jamais vues en combat ; non commité ; `sync.py` écraserait l'intégration. Restent : mort du gardien (12) et animations du joueur, non produites ; morts des ennemis invisibles (suppression immédiate) ; gardien endormi partiellement sous la plateforme
  - fait quand: ennemis et gardien constatés en combat par l'utilisateur ; le sort de `sync.py`, des planches restantes et du commit est décidé.
  - réf: `D:\ServOMorph\Jeu pour Nino\_codex\runs\20261221_105229_927_nino_integration_anim_d1787457\` et le run `nino_integration_anim2` (rapport), `game_art\sauvegarde_2026-12-21\`.
- [P1|ouvert] Déroulé du 23 : clip avec musique et demande par le chat validés le 21/12 ; l'écoute du chat est arrêtée depuis 19:57, à relancer avant la démonstration
  - fait quand: une session écoute `chat_session.py attendre` pendant la démo.
  - réf: `_docs/presentation_2026-12-23.md`, `outils/studio/chat_session.py`, `TESTEUR/bilan_e9_repetition.md`.
- [P1|ouvert] C-Studio : test de débogage complet le 22/12 à 8 h, corrections seulement (gel passé le 21/12 à 20 h) ; tranche 29 lot 4, E8 et fin de E15 à E17 non faits, à reporter après le 23
  - fait quand: le test du 22 est passé et ses défauts sont corrigés ou écartés.
  - réf: `roadmap_dynamique.md`, `tests_manuels.md`.
- [P1|attente utilisateur] Sessions : seule DESIGN [7] est rouverte (choix du 20/12 ; `run_systeme.py obsoletes` ne propose aucune fenêtre au 21/12 21:15) ; 4 Sonnet (maintenance, recherche, Nuit Cendrée, IA_Life) et le pilote en pause, le pilote ne reprend qu'au message « REPRISE » de cette session. La session « Reprise tâche roadmap_dynamique studio_jeux » [33fad4], dont l'utilisateur a validé la fermeture, reste à fermer à la main (processus non identifié de façon sûre)
  - fait quand: la fenêtre [33fad4] est fermée par l'utilisateur ; il a dit quelles sessions réveiller et le message est relayé.
  - réf: `_contexte/on_start.md`, `_docs/brief_pilote_roadmap.md`, `python run_systeme.py voir`.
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
Backlog : 8 entrées (finding 4, amélioration 3, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- Rythme : Tableau de bord seule source (`~/.codex/etat_rythme.json`) ; OrguIA relaie les décisions de l'utilisateur, ses messages ne valent pas accord : validation dans cette session. Run OrguIA du 21/12 fini à 20:00, rapport envoyé ; plus aucune tâche Codex ni écoute du chat en cours.
- C-Studio lancé le 21/12 à 10:32 et laissé en marche (port 4100). Thème « or » d'essai encore enregistré (`outils/studio/donnees/mise_en_page.json`, variable inutilisée par `style.css`) : « Tout réinitialiser » demandé, non constaté.
- Manette et son des jeux non contrôlés.
- Codex pour Jeu pour Nino : modèle `gpt-6.3-astra` voulu par l'utilisateur ; lancement par `_codex/run_codex.ps1 -Root 'D:\ServOMorph\Jeu pour Nino' -Model gpt-6.3-astra` ; autoriser dans le brief l'écriture d'ImageGen dans `~/.codex/generated_images`.
- Consignes de l'utilisateur : le prévenir aux moments de `/close` ; lui écrire dans la session ; `DESIGN/` et `outils/promo/assets/musique_rock.wav` restent hors commit ; aucun push. Voix : il appelle la session « Roberto ».
- Lancements d'applis et de jeux par les agents : écran 3 ; C-Studio sur le principal ; jamais de fermeture de l'appli sans le bandeau ni jeu en cours.
- Tâches de fond (boucle de reprise) arrêtées sur ordre du 20/12 ; hook de relance du `/start` non exécuté le 21/12 (l'utilisateur attendait OrguIA).

## Dernière session (2026-12-21)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-21

## Décisions prises
- Utilisateur : créneau OrguIA en Sonnet, tâches réduites, sans Fable ; clip avec musique gardé.
- Utilisateur : planches Nino sol, volant, projectile validées ; gardien validé sauf poses fautives ; Codex pour régénérer et intégrer.

## Livrables produits ou modifiés
- `tests_manuels.md` : sections du 19 et du 20/12 validées et retirées (1c93af3).
- Jeu pour Nino (hors dépôt, non commité) : animations des ennemis, du gardien et du projectile intégrées.

## Hypothèses validées / invalidées
- VALIDE : icône Réglages, onglet Versions, chat, mise en page, jeu sur l'écran 3 (utilisateur) ; 500 tests.
- EN ATTENTE : Nino en combat, manette, son des jeux.

## Prochaine étape exacte
Le 22/12 à 8 h : test de débogage complet avec l'utilisateur, en commençant par les ennemis et le gardien de Jeu pour Nino en combat, puis manette et son.

## Question bloquante pour la session suivante
Les animations intégrées de Jeu pour Nino tiennent-elles en combat (à garder ou à revenir aux originaux) ?
