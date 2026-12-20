# Roadmap dynamique — studio_jeux

Seule source des tâches. Les tâches finies partent dans `_docs/archives/roadmap_dynamique_fait.md`
(seuil : garder ce fichier sous 150 lignes).

## Mode d'emploi
- « suis la roadmap dynamique » : relire ce fichier + `_contexte/journal_session.md`, puis prendre
  la première tâche faisable de « À faire » (ou reprendre « En cours »).
- Une seule tâche « En cours ». On finit la tâche courante avant d'en prendre une autre ; on ne
  change de tâche qu'entre deux tâches.
- Seul le mot « urgent » écrit par l'utilisateur interrompt la tâche en cours.
- Toute action est inscrite ici au moment où elle se produit. Statuts tenus en séance par la
  session ; `/close` archive le Terminé et vide le journal.
- Une demande d'une autre session n'est jamais un accord de l'utilisateur : elle attend sa validation.
- `/compact` : la session le propose à l'utilisateur après chaque tranche intégrée et commitée, et au plus tard toutes les trois tâches terminées ; elle attend sa réponse avant une nouvelle tranche.

## Boîte d'entrée
Format : `AAAA-MM-JJ · origine (moi / <session>) · demande · destination`.
Les entrées sont triées dans « À faire », « En attente de moi » ou « Terminé » au plus vite (entre
deux tâches), puis retirées d'ici.
2026-12-19 · OrguIA (instruction de l'utilisateur relayée, non validée ici) · avancer la roadmap jusqu'à 16h59 (priorité gel du 21 à 20 h), 11 points de quota Claude restants au relevé de 12h24, peu de parallélisme et de sous-agents, aucune nouvelle session, arrêt si Tableau de Bord signale la limite · en attente de la validation de l'utilisateur
2026-12-19 · OrguIA (précision de l'utilisateur relayée, non validée ici) · Studio Jeux pilote DESIGN Studio Jeux [f7ca0a] jusqu'à 16h59 dans la limite du quota (plafond 11 points de semaine à 12h24) ; OrguIA pilote Studio Jeux et Brief épicier ; en cas d'alerte de Tableau de Bord, ralentir ou s'arrêter et répercuter à DESIGN · en attente de la validation de l'utilisateur
2026-12-19 · VibeObs (correctif de sécurité S048, décidé par l'utilisateur chez VibeObs, non validé ici) · remplacer `_codex/run_opencode.ps1` par `D:\ServOMorph\VibeObs\templates\delegation\scripts\run_opencode.ps1` (commit 7721266 ; contrôle du drapeau `~\.codex\opencode_bloque.flag`, code 3) quand aucune délégation OpenCode ne tourne, relancer les tests du lanceur, répondre « fait » avec le commit ; relayer à Jeux_Claude l'insertion de 5 lignes (lignes 12 à 16 du template, après `$ErrorActionPreference = 'Stop'`) · en attente de la validation de l'utilisateur
2026-12-19 · OrguIA (annonce de l'utilisateur relayée, non validée ici) · autonomie complète jusqu'à 17h, enchaîner les tâches sans validation intermédiaire, donner du travail à DESIGN, dépenser les quotas avant 17h (semaine Claude 91 % à 12h37, alertes à 94, 97 et 99 %) · en attente de la validation de l'utilisateur
2026-12-19 · Brief épicier _docs/com_sv (VibeObs) · demande la liste des outils ou correctifs nécessaires d'ici le gel du 21 à 20 h (outil, ce qui manque, où il tourne ; « rien » accepté), priorité jusqu'à 16 h 59 ; signale 147 tests réussis en lecture seule sur 1404bd7 (non contrôlé ici) · en attente de la réponse de l'utilisateur
2026-12-19 · Brief épicier _docs/com_sv (VibeObs) · tableau des délégations disponible (`python scripts/delegations.py --racine D:\ServOMorph\studio_jeux`, lecture seule) ; 6 lancements interrompus anciens (armes, monde_gaming, fonds_cartes, tranche27_prompts, tranche25_correctifs, +1) : relancer ou ignorer ? ; format d'affichage dans C-Studio après le 23 (JSON tenu à jour ou appel à la demande) · en attente de la décision de l'utilisateur

- 2026-12-17 · utilisateur (19:52) : arrêter les sessions Sonnet, ne garder que Fable — arrêt envoyé aux 6 sessions (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life) ; cette session reprend leurs tâches (P devient S) et délègue à opencode et Codex.
- 2026-12-17 · utilisateur (19:40) : chat avec Claude ouvert par défaut ; (19:38, capture) overlay à placer entièrement entre le titre « Jeux » et le badge « Maquette », titre décalé de 30 % à gauche — la capture montre la maquette de DESIGN : transmis à DESIGN (la vraie appli a déjà le chat ouvert et le titre à gauche).
- 2026-12-17 · utilisateur à la voix (test de Nuit Cendrée, campagne à deux, 21:55) : améliorer le design des maisons ; deux bouches d'incendie toujours côte à côte dans une des rues ; éclairage jugé meilleur. En visée, les armes sont trop hautes à l'écran : les baisser. Effets du Kaboom à revoir : une grosse explosion qui envahit toute la ville. Kaboom : genre explosion nucléaire. Retirer l'indication « rechargé » de l'écran. Marche des joueurs à corriger : ils glissent comme sur du patin à glace (redit : c'est le déplacement de l'autre joueur, vu à l'écran, qui donne cette impression). Hangar : il était déjà ouvert, y mettre une porte. Tous les hangars semblent ouverts (impression du joueur). Ne porter que deux armes et pouvoir les échanger. Problème d'apparition d'un monstre, surgi juste à côté des joueurs (détail à faire préciser). Atouts : un atout pris ne doit plus valoir pour les deux joueurs, chaque joueur prend les siens. Un zombie est resté coincé ; afficher un repère de position des zombies (transcription incertaine, à confirmer). Remettre l'affichage de la position des zombies : radar du commit fe99303 de Jeux_Claude (12/12, scripts/radar.gd), retiré à sa demande du 13/12 ; il parle de le refaire. Retirer l'ambiance brouillard. Texte : remplacer « munitions pleines » par « munitions max ». Bug de visée : la cible se pose parfois sur l'autre joueur, à interdire. Équilibrage : trop d'argent en campagne à deux, à réduire. Bug du labo : quand un joueur en sort, les deux sont ressortis (téléportés au port) ; seul celui qui sort doit ressortir. Bug des portes : au retour dans la zone du centre, les portes déjà ouvertes étaient refermées. Retirer les indices à l'écran du type « un Bondisseur va sauter, écartez-vous » : il y en a trop. Lisibilité de la quête de l'antidote : les joueurs ne savent pas quel composant manque ni où porter les pièces ; « on passe trop de temps à les chercher » (objectifs à mieux signaler) ; bilan de fin : « ça manque de clarté, les consoles, les trucs et tout, mais sinon c'est cool ». À confier à la session Nuit Cendrée à sa reprise (Jeux_Claude en lecture seule pour studio_jeux), rien de fait pendant le test.
- 2026-12-17 · utilisateur (19:35) : informer VibeObs du problème opencode (gratuit utilisé au lieu du payant) pour débogage, usage des deux modèles et choix du modèle par mission — message envoyé à VibeObs, proposition attendue.
- 2026-12-17 · utilisateur (19:24, capture) : réinitialisation faite (5 h 0 %, semaine 47 %, Fable 0 %), il en reste 2 à utiliser d'ici le 31/12 ; tout relancer à vitesse normale — « reprise » envoyée aux 6 sessions, plan des quotas écrit dans « Cap ».
- 2026-12-17 · épicier VibeObs (19:22) : patch des lanceurs et 49 tests — relus, appliqués (886d022) ; premier lancement réel d'opencode avec le patch à constater.
- Reports du tri de 19:30 (détail en archive) : DESIGN — titres sous les icônes du menu, usure et brume, mascotte, retouche Kaboom (accord utilisateur) ; visuel « agent à décoincer » dans le Monde ; R&D — LLM local permanent, passe assets tous les 3 jours ; tranche 29 lots 3 et 4 (opencode) et panneau qui recouvre le chat ; rendus opencode `doc_cstudio` et `fonds_cartes_integration` à contrôler ; audit `_docs/audit_roadmap_dynamique.md` à présenter.
- 2026-12-17 · utilisateur (22:58) : le prévenir quand lancer un `/close`, à rythme régulier (premier : après 00:20 le 18/12, puis chaque fin de journée de travail, avant le gel du 21/12 à 20 h, et avant chaque remise à zéro du samedi 17 h si la marge le permet).
- 2026-12-17 · utilisateur (23:08) : à 95 % de la fenêtre de 5 h, la session s'arrête proprement (sauvegarde de reprise, journal à jour, aucune tâche entamée) pour repartir après la remise à zéro de 00:20.
- 2026-12-17 · session DESIGN (23:13, dit relayer une demande directe de l'utilisateur, à valider) : pastille « 2 » des sous-onglets coupée et posée sur le texte « Jeux » ; correctif de 3 lignes dans `DESIGN/appli_studio/sous_onglets.css` à ajouter à la fin de `outils/studio/web/style.css`. À intégrer après 00:20.
- 2026-12-17 · session DESIGN (23:19, dit relayer une demande directe de l'utilisateur, à valider) : le robot doit marcher sur le dessus des cartes ; `DESIGN/appli_studio/mascotte_marche.js` et `.css` à charger après `mascotte.js/.css` dans `outils/studio/web` ; contrôlé par DESIGN sur l'écran Jeux seul. À relire et intégrer après 00:20.
- 2026-12-18 · session DESIGN (01:21, dit relayer une demande directe de l'utilisateur, à valider) : Nuit Cendrée, remplacer les armes par les générations astra 6.3 (`Anim3D/productions/*-Arme*`, GLB ; pistolet prêt, 6 autres en cours ; montage actuel en FBX, `weapon_controller.gd`), non testées en jeu. `Jeux_Claude` est en lecture seule pour Studio Jeux : à confier à la session Nuit Cendrée.
- 2026-12-18 · moi (session, 01:27) · échéance : le 22/12 au soir, une démo de Nuit Cendrée doit être possible avec toutes les améliorations demandées (retours vocaux du 17/12, armes astra) · à confier à la session Nuit Cendrée (`Jeux_Claude` en lecture seule ici) ; session arrêtée, en pause Sonnet : reprise à décider par l'utilisateur.
- 2026-12-18 · session DESIGN (01:50 à 01:58, dit relayer l'utilisateur, à valider) : CoreDive 3D, charte des 4 biomes `DESIGN/coredive_3d/ref/charte_biomes.png` à intégrer (une couleur par monde, grandes formes facettées) ; héros sans cape, planche `ref/planche_heros.png`, modélisation et animations confiées à Codex astra 6.3 par DESIGN (prévoir l'intégration d'un GLB avec Repos, Course, Attaque, Saut ; ne pas le modéliser ici) ; amélioration visuelle du spawn confiée à Codex sur la copie `DESIGN/coredive_3d/atelier_spawn/` : ne pas poursuivre l'habillage du HUB en parallèle. — biomes validés par l'utilisateur à 02:04 (« Commit puis biomes ») ; premier passage fait à 02:24 (`scripts/decors.gd`, `scripts/salle.gd`, thèmes de `data/biomes/*.json`) : une couleur par monde, grands décors facettés sans collision ; 1 243 + 79 tests réussis ; robot 2 réussites, 1 échec au 3e monde (graine non relevée, cause non établie) ; exécutable reconstruit ; rendu encore loin de la charte.
- 2026-12-18 · utilisateur (session, 17:41) · à chaque `/close`, fermer les fenêtres obsolètes (terminaux, CLI, fenêtres VS Code) avec sa validation — fait : `python run_systeme.py obsoletes|fermer`, étape « Fin » de `_contexte/on_close.md` ; fermeture polie contrôlée sur une fenêtre d'essai.

## Cap : présentation du 2026-12-23
Décision de l'utilisateur du 2026-12-17. Toute la roadmap est ordonnée pour cette date.
- **Mardi 2026-12-22, 8 h** : tout le studio opérationnel, test de débogage complet avec l'utilisateur.
- **Mercredi 2026-12-23** : présentation à un étudiant de deuxième année d'école d'ingénieur informatique (Avignon), joueur, qui développe sur Roblox et aime Elden Ring, Valheim, Project Zomboid. Elle doit impressionner.
- **Destinataire : Nino.** Le studio et les jeux sont son cadeau de Noël, qu'il découvre le 23 : c'est une surprise, rien ne lui est montré ni envoyé avant.
- En parallèle (décision du 2026-12-17) : faire avancer **Nuit Cendrée** (`D:\ServOMorph\Jeux_Claude`) et **IA_Life** (`D:\ServOMorph\IA_Life`), IA_Life en vue de son intégration à l'onglet Orchestrateur. Ces deux projets ont leur propre zone : sessions dédiées, hors périmètre d'écriture de « Studio Jeux » et du pilote.
- Règles jusque-là : ce qui se voit en démonstration passe d'abord ; rien de nouveau après le **lundi 21 à 20 h** (gel) ; le 22 ne sert qu'à corriger ; une tâche qui ne sert pas la présentation part dans « Après l'événement ».
- Quotas (relevé du 17 à 19:23 après réinitialisation : 5 h 0 %, semaine 47 %, Fable 0 % ; semaine et Fable remises à zéro le samedi à 17 h : 19/12, 26/12, 02/01). Depuis 19:52 : sessions Sonnet arrêtées, Fable seule (décision de l'utilisateur), délégation à opencode Go et Codex. Il reste **2 réinitialisations Fable, à utiliser avant le 31/12** (décision de l'utilisateur ; la capture indiquait une validité jusqu'au 9 mars 2027). Elles rechargent 5 h + Fable et rendent la part Fable de la semaine. Règle de l'utilisateur (19:57) : à leur reprise, les sessions Sonnet suivent le repère du quota 5 h, jamais plus vite.
- Plan des réinitialisations (proposition, l'utilisateur déclenche) : n° 2 quand Fable ou la semaine bloque entre le 19 à 17 h et le gel du 21 (jamais dans les heures qui précèdent un samedi 17 h, la remise à zéro gratuite arrive) ; n° 3 entre le 26 à 17 h et le 31/12 pour le sprint Com SV. D'ici samedi 17 h : consommer Fable sans retenue (gratuit à la remise à zéro), Sonnet au rythme du repère. Avant chaque limite : instantané `reprise.py`, commit, puis attente.

## En cours
- 21:20 (S) : reprises du pilote (à l'arrêt depuis le 19/12 au soir, attend « REPRISE ») : tranche 29 lots 3 et 4 (opencode), E8 (icônes Manette, Vidéos, Orchestrateur sans emplacement), E12, accrocs 1 et 2 du bilan E9. Faits : `menu_titres.css`, fonds de cartes, guides (E11), E9, placement des jeux (E10). Critère de chaque intégration : pytest, navigateur, parcours automatique sans accroc. Faits le 20/12 (S, non commités) : serveur relancé après le redémarrage du PC (code du 19/12 actif) ; accroc 1 : `c-studio_promo_v1_musique.mp4` dans l'onglet Vidéos (jamais écouté) ; accroc 2 : écoute du chat relancée, étape ajoutée à la préparation du déroulé ; E12 : section « Secours » complétée ; diff de l'onglet Versions relu et corrigé (cartes rognées), 391 tests. Le 20/12 à 17:57 : lot 3 de la tranche 29 (visuel, thème, profils, export/import ; sans `style.css` ni manette) écrit par opencode, relu, intégré, 500 tests, navigateur invisible sans erreur, non commité, non vu à l'écran (`CODEUR/brief_tranche29_lot3.md`, atelier `CODEUR/atelier_mep_lot3/studio`). Restent : tranche 29 lot 4 (commandes manette à valider par U ; 5 points ouverts à trancher par U), E8 (emplacement des 3 icônes à décider par U). À faire par U : sections du 19/12 et du 20/12 de `tests_manuels.md`. Jeu pour Nino (Codex astra 6.3, 20/12) : visuels accueil/hub/biome 1 faits non commités ; planches `game_art/propositions_animations` (sol, volant, projectile, gardien 8 animations sur 9) en attente du verdict de U ; restent mort du gardien et joueur (sur message d'OrguIA) ; aucune intégration avant verdict.

## Com SV (cadrage confirmé par l'utilisateur le 2026-12-17 à 19:12, planning commun : `D:\ServOMorph\VibeObs\_docs\com_sv\planning.md`)
- 17 au 23/12 : présentation prioritaire (gel le 21 à 20 h) ; planning lisible dans C-Studio.
- 24/12 au 05/01 : `duel_clairiere` et `coredive_3d` avancés puis livrés le 05/01 — ces deux dossiers restent intouchables pour cette session tant que l'utilisateur n'a pas levé l'interdit.
- 06 au 10/01 : ajustements ; 11/01 : la surprise. VibeObs (« épicier ») teste et distribue les outils ; l'utilisateur gère quotas et vitesse.
- Relance au démarrage de Windows : raccourci inscrit le 2026-12-17 (`run_demarrage.py`, ouvre la seule session « Studio Jeux »), essai réel à faire (`tests_manuels.md`). Jeu surprise du 11/01 : à la charge de Studio Jeux.

## À faire (par jour, puis par priorité)
Chaque ligne : tâche · critère de fin · tests. P = pilote, S = session « Studio Jeux », U = utilisateur.

Jeudi 17 et vendredi 18 : finir le produit montrable
- E1 (P). Tranches 15 et 16 intégrées. Critère : contrôlées par le TESTEUR. Tests : pytest, bilan.
- E2 (P). Tranche 17, onglet Assets complet (3D puis 2D, agent dédié). Critère : brief à écrire, parcours d'un asset de Nuit Cendrée de bout en bout. Tests : pytest, TESTEUR.
- E3 (P). Tranche 18, agent R&D dans l'appli : chat direct, file R&D ordonnée par urgences et contraintes, tri « existe-t-il du réutilisable ? » avant tout développement. Tests : pytest, TESTEUR.
- E4 (S). Clip promo, version 1 avec musique et images Qwen détourées. Critère : visible dans l'onglet Vidéos, annonce à l'écran. Tests : visionnage.
- E5 (S). Voix du studio (dictée, lecture, essai vocal de Nuit Cendrée). Critère : un aller-retour réel. Tests : essai avec l'utilisateur. Dépend de VertIA.

Samedi 19 : la démonstration
- E6 (S). Déroulé de présentation écrit, 10 à 15 minutes : accroche (clip), parcours dans l'appli, un jeu lancé et joué à la manette, monde des agents, une demande passée en direct à un agent. Critère : `_docs/presentation_2026-12-23.md` validé par l'utilisateur. Tests : relecture.
- E7 (P). Chaque jeu montré se lance depuis l'appli sans erreur (Nuit Cendrée, CoreDive 3D, Ponganoid, Nino 2D au moins). Critère : Lancer constaté pour chacun. Tests : TESTEUR, sur l'écran 3.
- E8 (P). Habillage final : icônes manquantes (Manette, Vidéos, Orchestrateur), titrage choisi par l'utilisateur. Dépend de DESIGN. Tests : captures.
- E15 (S). [lots 0 à 2 faits le 18/12 : `web/animations.js`, fin de `style.css`, appels dans `app.js`, `plier.js`, `chat.js`, `consoles.js`, `monde.js` ; contrôle en navigateur invisible ; restent à U : manette, 60 images par seconde, préférence du système] Animations de l'interface, lots 0 à 2 de `_docs/plan_animations_cstudio.md` (fondations et interrupteur complètes / discrètes / aucune, changement d'onglet, plier-déplier, boutons, focus, validation, erreur, messages, pastilles, pouls des agents). Avant : renseigner les rôles (sélecteurs réels) depuis le code. Critère : contrôles C1 à C9 du plan par lot, rapport de lot. Tests : pytest, navigateur invisible, manette par U.

Dimanche 20 : répétition
- E10 (P). [placement des jeux sur l'écran 3 fait le 19/12 : `ecran_jeux()` dans `outils/studio/preparation.py`, actif au redémarrage du 4100, non vu par S ; restent les accrocs 1 et 2 du bilan E9 : clip muet, écoute du chat] Correction des accrocs de la répétition. Tests : pytest, TESTEUR.
- E16 (S). [lot 3 fait le 18/12 sauf M3 et N2-N3 non branchés (aucun signal « agent attend une réponse » ni « nouveau » défini dans l'appli) et « Actualiser » branché sur Consoles seulement ; lot 4 réduit sur décision de U : pouls de la liste et pulsation du canvas gardés] Animations, lots 3 et 4 (cartes, pastille d'écran, « Actualiser », barre d'étapes des Consoles, nouveautés, braise des agents). Relevé le 18/12 : le monde des agents est dessiné sur un canvas (`web/monde.js`), donc A1, A3, A4, A6 ne s'appliquent pas tels quels (le canvas pulse déjà) ; à décider par U : les dessiner dans le rendu du canvas ou s'en tenir au pouls de la liste. Critère et tests : comme E15.

Lundi 21 : finitions, gel à 20 h
- E12 (P). Derniers défauts, plan de secours écrit (que montrer si la voix, VertIA ou un jeu tombe). Critère : `_docs/presentation_2026-12-23.md`, section « Secours ». Tests : relecture.
- E13 (S). [délégué à la file Shorts le 18/12 à 10:27, demande `20261218-102704-d58815` ; suivi par `demande.py voir <id>` ; traitée seulement si une session Shorts est ouverte] Clip promo, version finale. Tests : visionnage par l'utilisateur.
- E14 (S). `/close` des zones et commit de tout ce qui doit l'être, sur décision de l'utilisateur.
- E17 (S). [ouverture faite le 18/12 : jouée une fois par session, environ 1,2 s, contrôle en navigateur invisible ; pastille qui s'embrase (N1) et fin importante d'un agent (A6) présentes dans `animations.js` mais non branchées] Animations, lot 5 (ouverture, pastille qui s'embrase, fin importante d'un agent), seulement si E15 et E16 sont passés avant 20 h ; sinon après l'événement. Décisions de U à prendre avant (section 6 du plan : couleurs, place de l'interrupteur, ouverture une fois par session).

Mardi 22, 8 h : test de débogage complet (U avec P et S), corrections seulement.
Mercredi 23 : présentation.
Jeudi 24 : remettre le modèle gratuit par défaut dans `_codex/run_opencode.ps1` (décision de l'utilisateur relayée par VibeObs : Go jusqu'au 23/12, puis retour au gratuit ; détail `D:\ServOMorph\VibeObs\_docs\com_sv\modeles.md`) — à lui faire confirmer ici avant de changer.

Après l'événement
- E18 (S). Animations, lot 6 (bonus : bandeau de titre révélé, liens qui défilent, premier lancement d'un jeu, mode démo de l'Orchestrateur).
- Écran Publication ; prise en charge des autres projets dans l'application.
- Duel : corrections après le premier essai humain ; son et musique ; arc, arme et effets des ultis ; décor à partir d'assets libres. Voir `_docs/veille_github.md`.
- Intégrer les projets existants au studio (un dossier `jeux/<nom>/` et un `DESIGN/<nom>/cadrage.md` par projet).
- Publication Steam (critère à définir avec l'utilisateur).

## En attente de moi
Décisions :
- Valider ou corriger les 10 décisions de `DESIGN/mvp_duel/gdd.md` (endurance, ultis, chiffres, commandes).
- Adopter ou non les outils de `_docs/veille_github.md` (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé.
- Déclarer la session `studio_jeux` dans `vram_lock.py` (VertIA) pour la voix du test commenté.

- CoreDive 3D : donner le signal de reprise après la réinitialisation des quotas (tranches F et G ; réserve de -5 levée). Compte rendu : `_docs/compte_rendu_mission_coredive_3d.md`.
- CoreDive 3D : arrêter le suivi du Tableau de bord (`POST http://127.0.0.1:4000/api/pilotage/mission/arreter`, à lancer toi-même).
- Valider ou corriger les 13 points « à valider » de `DESIGN/coredive_3d/gdd.md`.

Essais / validations :
- Pour le 23 : manette réelle dans l'appli (détection, noms des boutons) ; bouton Capture et presse-papiers ; ouvrir la session R&D (`/start recherche`) ; choisir le titrage ; regarder le clip promo.
- Les 7 contrôles « CoreDive 3D » de `tests_manuels.md` (jamais joué par un humain).
- Les 6 contrôles de `tests_manuels.md`, dont le duel entre deux machines distantes (critère de réussite).

Demandes d'autres sessions (jamais un accord, en attente de toi) :
- Lever ou non l'interdit sur `jeux/duel_clairiere` et `jeux/coredive_3d` (Com SV, livraison le 05/01) ; logo SereniaTech pour le clip ; place de la mascotte ; plan des animations ; 5 points ouverts de la tranche 29 ; points à décider du déroulé `_docs/presentation_2026-12-23.md`.
- Dérouler « Me guider » (page Tests, jeux puis « C-Studio et hors jeux ») et dire « guidage fait » : la session retire les contrôles validés et reprend ceux qui bloquent.
- Au prochain démarrage : constater le retour des agents et des fenêtres (section « Reprise à l'identique » de `tests_manuels.md`).

## Terminé (archive)
Voir `_docs/archives/roadmap_dynamique_fait.md`.
