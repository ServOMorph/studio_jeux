# Signals — studio_jeux   (MAJ 2026-12-20)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|attente utilisateur] Redémarrer C-Studio avec le bandeau (aucun jeu en cours), puis passer à l'écran les contrôles du 19/12 et du 20/12 : icône Réglages, onglet Versions sans défilement de l'Atelier (diff relu et corrigé le 20/12 : cartes rognées), jeux ouverts sur l'écran 3, mise en page du lot 3 de la tranche 29 (thème, profils, export/import)
  - fait quand: sections du 19/12 et du 20/12 de `tests_manuels.md` validées et supprimées ; un jeu lancé depuis l'appli constaté sur l'écran 3. Serveur 4100 relancé le 20/12 (code du 20/12 actif) mais rien vu à l'écran ; ne jamais appeler `prevenir_fermeture.py --help` (affiche un vrai bandeau).
  - réf: `tests_manuels.md`, `outils/bureau/prevenir_fermeture.py`, `outils/studio/preparation.py`.
- [P1|attente utilisateur] Jeu pour Nino : verdict visuel sur les planches Codex (gpt-6.3-astra) de `D:\ServOMorph\Jeu pour Nino\game_art\propositions_animations\` (sol, volant, projectile, gardien : sommeil, repos, charge, salve, montée, écrasement, pause, blessure). Lot 5e PARTIEL : poings sous les semelles sur des poses accroupies, échelle de la blessure variable. Restent à régénérer : mort du gardien (12) et joueur (repos 6, course 8, saut 3, chute 3, blessure 3, mort 8, attaques 9 x 5 directions), sur message d'OrguIA seulement ; aucune intégration (`animations.json`) avant le verdict
  - fait quand: verdict de l'utilisateur sur chaque planche ; intégration décidée ou lots à refaire ; contrôle en jeu à l'écran. Visuels de l'accueil, du hub et du biome 1 (`title.tscn`, `hub.tscn`, `biome.tscn`, `title.gd`, `hub.gd`) modifiés par Codex, non commités et jamais vus à l'écran ; `level.gd`, `biome1.json` et planches joueur modifiés par une autre session.
  - réf: `D:\ServOMorph\Jeu pour Nino\game_art\propositions_references\FICHES.md`, `propositions_animations\gardien\NOTES_2.md`, `_codex\runs\` (même dossier).
- [P1|ouvert] Bloquants du déroulé relevés à la répétition (E9) : le seul clip est le brouillon muet de 25 s (musique non montée, E13) ; à l'étape de la demande en direct, le chat répond « session n'écoute pas »
  - fait quand: un clip avec musique est visible dans l'onglet Vidéos (ou l'étape est retirée du déroulé) ; une session écoute `chat_session.py attendre` pendant la démo et une demande urgente lui arrive. Gênants : `creation_llm` arrêté, verrou GPU tenu.
  - réf: `TESTEUR/bilan_e9_repetition.md`, `_docs/presentation_2026-12-23.md`, `outils/studio/chat_session.py`.
- [P1|ouvert] C-Studio : suivre « En cours » puis « À faire » de la roadmap (présentation du 23/12, gel le 21 à 20 h, test le 22 à 8 h)
  - fait quand: la tâche « En cours » est close (tranche 29 lot 4, E8) ; E15 à E17 restent à finir par leurs branchements (manette, 60 images par seconde, M3, N1 à N3, A6). Faits le 19/12 : E9, E11, E10 ; faits le 20/12 : tranche 29 lot 3 (intégré, 500 tests, commit de clôture), accroc 1 (clip avec musique, jamais écouté), accroc 2 (étape d'écoute du chat ajoutée), E12 (secours).
  - réf: `roadmap_dynamique.md`, `_docs/presentation_2026-12-23.md`, `_docs/plan_animations_cstudio.md`.
- [P1|attente utilisateur] Sessions : seule DESIGN [7] est rouverte (choix du 20/12) ; 4 Sonnet (maintenance, recherche, Nuit Cendrée, IA_Life) et le pilote en pause, le pilote ne reprend qu'au message « REPRISE » de cette session. La session « Reprise tâche roadmap_dynamique studio_jeux » [33fad4], dont l'utilisateur a validé la fermeture, reste à fermer à la main (processus non identifié de façon sûre)
  - fait quand: la fenêtre [33fad4] est fermée par l'utilisateur ; il a dit quelles sessions réveiller et le message est relayé.
  - réf: `_contexte/on_start.md`, `_docs/brief_pilote_roadmap.md`, `python run_systeme.py voir`.
- [P1|attente utilisateur] Plan Fable du 21/12 (OrguIA, réflexion du 20/12) : ordre 1 à 11 h, bilan E9 (clip muet, écoute du chat, verrou GPU creation_llm) et relecture du diff Versions ; aucun lancement de Fable sans son accord et sans sa « REPRISE »
  - fait quand: l'utilisateur accepte, modifie ou refuse l'ordre 1 ; au plus tôt le 21/12 matin.
  - réf: `D:\ServOMorph\OrguIA\data\runs\reflexion_fable_2026-12-20.md`, `TESTEUR/bilan_e9_repetition.md`.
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
- Rythme : Tableau de bord seule source (`~/.codex/etat_rythme.json`) ; OrguIA relaie les décisions de l'utilisateur, ses messages ne valent pas accord : validation dans cette session. Run du 20/12 fini à 21:00 ; plus aucune tâche Codex engagée.
- Codex pour Jeu pour Nino : modèle `gpt-6.3-astra` voulu par l'utilisateur (écart avec `AGENTS.md` du jeu, qui dit politique centrale `gpt-6.1-terra`) ; lancement par `powershell -NoProfile -File _codex\run_codex.ps1 -Brief ... -Name ... -Root 'D:\ServOMorph\Jeu pour Nino' -Model gpt-6.3-astra` (`pwsh` absent de la machine) ; écriture limitée à `game_art` et aux fichiers visuels ; briefs dans le scratchpad de la session, rapports dans `D:\ServOMorph\Jeu pour Nino\_codex\runs\`.
- Consignes de l'utilisateur : le prévenir aux moments de `/close` (fin de journée, avant le gel du 21 à 20 h) ; lui écrire dans la session plutôt que par le chat de l'appli ; `DESIGN/` et `outils/promo/assets/musique_rock.wav` restent hors commit ; aucun push.
- `DESIGN/` : 51 fichiers retirés du suivi git le 20/12 sur décision de l'utilisateur (gardés sur le disque, historique non réécrit) ; 7 fichiers suivis avant restent suivis.
- Mode téléphone : l'utilisateur pilote depuis son téléphone (`/telephone`), rien n'a été vu à l'écran du PC les 19 et 20/12.
- Voix : l'utilisateur appelle la session « Roberto » ; annonces en voix seule (`--sans-texte`) ; réponse à voix haute sur appel seulement.
- Lancements d'applis et de jeux par les agents : écran 3 ; C-Studio sur le principal ; jamais de fermeture de l'appli sans le bandeau (`outils/bureau/prevenir_fermeture.py`) ni jeu en cours. Serveur 4100 laissé en marche à la clôture (code du 20/12).
- opencode : modèle `opencode-go/deepseek-v4.1-flash`, lancé par `_codex/run_opencode.ps1` (refuse si `~\.codex\opencode_bloque.flag` existe, code 3) ; briefs dans `CODEUR/`, rapports dans `_codex/runs/`.
- Tâches de fond (écoute du chat, boucle de reprise toutes les 15 min) arrêtées sur ordre de l'utilisateur le 20/12 à 18:05 : ne les relancer qu'à sa demande.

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
