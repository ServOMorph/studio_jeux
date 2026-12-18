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
- 2026-12-18 · session Nuit Cendrée (00:22, dit relayer une demande de l'utilisateur, à valider) : règle générale, pendant une partie le guider pas à pas dans les tests manuels, il donne ensuite ses retours. Info relayée : Campagne à deux à la manette testée le 17 au soir, « c'est parfait ».
- 2026-12-18 · session DESIGN (01:21, dit relayer une demande directe de l'utilisateur, à valider) : Nuit Cendrée, remplacer les armes par les générations astra 6.3 (`Anim3D/productions/*-Arme*`, GLB ; pistolet prêt, 6 autres en cours ; montage actuel en FBX, `weapon_controller.gd`), non testées en jeu. `Jeux_Claude` est en lecture seule pour Studio Jeux : à confier à la session Nuit Cendrée.
- 2026-12-18 · moi (session, 01:27) · échéance : le 22/12 au soir, une démo de Nuit Cendrée doit être possible avec toutes les améliorations demandées (retours vocaux du 17/12, armes astra) · à confier à la session Nuit Cendrée (`Jeux_Claude` en lecture seule ici) ; session arrêtée, en pause Sonnet : reprise à décider par l'utilisateur.
- 2026-12-18 · session DESIGN (01:50 à 01:58, dit relayer l'utilisateur, à valider) : CoreDive 3D, charte des 4 biomes `DESIGN/coredive_3d/ref/charte_biomes.png` à intégrer (une couleur par monde, grandes formes facettées) ; héros sans cape, planche `ref/planche_heros.png`, modélisation et animations confiées à Codex astra 6.3 par DESIGN (prévoir l'intégration d'un GLB avec Repos, Course, Attaque, Saut ; ne pas le modéliser ici) ; amélioration visuelle du spawn confiée à Codex sur la copie `DESIGN/coredive_3d/atelier_spawn/` : ne pas poursuivre l'habillage du HUB en parallèle. — biomes validés par l'utilisateur à 02:04 (« Commit puis biomes ») ; premier passage fait à 02:24 (`scripts/decors.gd`, `scripts/salle.gd`, thèmes de `data/biomes/*.json`) : une couleur par monde, grands décors facettés sans collision ; 1 243 + 79 tests réussis ; robot 2 réussites, 1 échec au 3e monde (graine non relevée, cause non établie) ; exécutable reconstruit ; rendu encore loin de la charte.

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
- 21:20 (S) : reprises du pilote, dans l'ordre : ~~`menu_titres.css` et fonds de cartes de DESIGN~~ (faits le 18/12, capture vue, non commités), guides `doc_cstudio` à relire, tranche 29 lots 3 et 4 (opencode), E8 à E12. Critère de chaque intégration : pytest, navigateur, parcours automatique sans accroc. À faire au prochain redémarrage accepté : rien d'autre que relancer le serveur (objet « sous-onglets » du catalogue de mise en page).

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
- E9 (P). Répétition générale du déroulé par le TESTEUR, de bout en bout, à 1920x1080. Critère : liste des accrocs. Tests : bilan.
- E10 (P). Correction des accrocs de la répétition. Tests : pytest, TESTEUR.
- E11 (P). Documentation à jour (tranches 8 à 18), ancien nom « Studio Jeux » remplacé par « C-Studio », section de `tests_manuels.md` citant un retour supprimé réécrite. Tests : relecture.
- E16 (S). [lot 3 fait le 18/12 sauf M3 et N2-N3 non branchés (aucun signal « agent attend une réponse » ni « nouveau » défini dans l'appli) et « Actualiser » branché sur Consoles seulement ; lot 4 réduit sur décision de U : pouls de la liste et pulsation du canvas gardés] Animations, lots 3 et 4 (cartes, pastille d'écran, « Actualiser », barre d'étapes des Consoles, nouveautés, braise des agents). Relevé le 18/12 : le monde des agents est dessiné sur un canvas (`web/monde.js`), donc A1, A3, A4, A6 ne s'appliquent pas tels quels (le canvas pulse déjà) ; à décider par U : les dessiner dans le rendu du canvas ou s'en tenir au pouls de la liste. Critère et tests : comme E15.

Lundi 21 : finitions, gel à 20 h
- E12 (P). Derniers défauts, plan de secours écrit (que montrer si la voix, VertIA ou un jeu tombe). Critère : `_docs/presentation_2026-12-23.md`, section « Secours ». Tests : relecture.
- E13 (S). [délégué à la file Shorts le 18/12 à 10:27, demande `20261218-102704-d58815` ; suivi par `demande.py voir <id>` ; traitée seulement si une session Shorts est ouverte] Clip promo, version finale. Tests : visionnage par l'utilisateur.
- E14 (S). `/close` des zones et commit de tout ce qui doit l'être, sur décision de l'utilisateur.
- E17 (S). Animations, lot 5 (ouverture, pastille qui s'embrase, fin importante d'un agent), seulement si E15 et E16 sont passés avant 20 h ; sinon après l'événement. Décisions de U à prendre avant (section 6 du plan : couleurs, place de l'interrupteur, ouverture une fois par session).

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

## Terminé (archive)
Voir `_docs/archives/roadmap_dynamique_fait.md`.
Triés depuis la Boîte d'entrée le 2026-12-18 (détail conservé, à archiver par `/close`) :
- 2026-12-17 · utilisateur (20:30, capture du menu) : trop d'onglets au premier niveau (15), les réorganiser en sous-onglets — fait (7dcb8ff) : 5 groupes, 15 pages en sous-onglets, parcours automatique 30 passages sans accroc ; en ligne sans redémarrage.
- 2026-12-17 · VibeObs (20:20, demande de l'utilisateur chez elle, confirmée ici à 20:25) : VibeObs et ses agents en direct dans le Monde (fichier d'état écrit chez elle), pont « Com SV » nommé — fait (34838b0, 08c3988), en ligne.
- 2026-12-17 · utilisateur (20:02, capture) : déplacer la mascotte dans l'en-tête, à droite du titre d'onglet — fait (`outils/studio/web/mascotte.css`), capture vue sur Jeux et Orchestrateur.
- 2026-12-17 · utilisateur (19:22) : ajouter VibeObs au monde des agents — fait (commit e384e4c), visible dans l'Orchestrateur avec la nouvelle vue Monde de DESIGN (afe00c5).
- 2026-12-17 · utilisateur (chat, CoreDive 3D, 19:19, urgent) : réserver la VRAM au clic sur « Lancer », overlay d'attente avec barre — fait (e384e4c, `outils/studio/vram.py`), en ligne ; essai réel par l'utilisateur à faire (`tests_manuels.md`).
- 2026-12-17 · moi (chat, écran Jeux) · mais non je te demande de baisser de 10% la transparence pour qu'on voit plus le fond, pas beospin de r et d — fait le 18/12 : images des jeux et fonds du chat à 90 % d'opacité (`--voile` dans `outils/studio/web/style.css`), capture vue ; réglage dans les paramètres de l'appli non fait.
- 2026-12-18 · moi (session, 00:40) · au clic sur « Lancer » d'un jeu : réserver le jeton VRAM, attendre que la VRAM soit disponible, optimiser la RAM, vérifier qu'on est prêt, puis lancer ; barre de progression ; le jeu s'ouvre seul sur l'écran principal, en plein écran fenêtré — codé (`outils/studio/vram.py`, `preparation.py`, `web/vram.js`), 358 tests réussis, placement essayé sur l'écran 3 avec une fenêtre d'essai ; non commité ; en ligne après redémarrage du serveur ; essais réels dans `tests_manuels.md`.
- 2026-12-18 · moi (session, 01:10, message commun à VibeObs, Studio Jeux et Tableau de bord) · Tableau de bord surveille désormais les quotas et donne le rythme à toutes les sessions ouvertes ; transfert validé et autorisé, à faire à trois · passation envoyée à Tableau de bord (agents permanents, `etat_rythme.json`, consigne de C-Studio, règles de quotas) ; en attente de son format de messages et du canal à lire au `/start` ; `_contexte/on_start.md` à adapter ensuite.
- 2026-12-18 · session DESIGN (00:54, dit relayer un choix de l'utilisateur, à valider) : portail de CoreDive = arche CC0 « Arch Gate » (Kay Lousberg, https://poly.pizza/m/fdpw2itXb8), à juger en jeu ; téléchargement et intégration demandés à Studio Jeux, surface lumineuse par le code ; pas de portail Codex. Validé par l'utilisateur le 18/12 et intégré (`scripts/modeles.gd`, `assets/modeles/`) : 1243 tests et 79 tests d'interface réussis, parcours automatique réussi (Godot), captures vues, exécutable reconstruit à 01:11 ; non commité ; à juger en jeu (`tests_manuels.md`).
- 2026-12-18 · session DESIGN (01:03, à valider) : établi de CoreDive prêt à intégrer, `D:\ServOMorph\Anim3D\productions\20261218-005726-RetoucheEtabli\CoreDiveEtabli.glb` (954 triangles, objets Cristal* à matériau unique « Cristal » à recolorer par niveau, remplace `Niveau.modele_etabli`) ; vu en rendu Blender seulement, pas en jeu. Validé par l'utilisateur le 18/12 et intégré (`scripts/modeles.gd`, `assets/modeles/`) : 1243 tests et 79 tests d'interface réussis, parcours automatique réussi (Godot), captures vues, exécutable reconstruit à 01:11 ; non commité ; à juger en jeu (`tests_manuels.md`).
- 2026-12-18 · session DESIGN (01:21, dit relayer une demande directe de l'utilisateur, à valider) : onglet Assets de C-Studio, versions d'un asset côte à côte (aperçu, date, modèle utilisé) ; données `DESIGN/appli_studio/assets_versions.json` (`versions_assets.py`) ; ajouter la version Quaternius (CC0) des armes ; sans défilement, sections repliables. — validé par l'utilisateur et codé (`outils/studio/versions_assets.py`, `web/assets.js`), 363 tests réussis, écran non vu (jeu en cours, pas de redémarrage) ; version Quaternius non faite ; non commité.
- 2026-12-18 · moi (session, 01:26) · CoreDive 3D : caméra à la manière de Valheim (distance, hauteur, angle par rapport au joueur), zoom et dézoom à la molette · prise tout de suite.
- 2026-12-18 · moi (chat de l'appli, écran Jeux, 01:27, urgent, capture) · « pourquoi y'a deux points rouges ici ? » (pastille rouge « 2 » du sous-onglet Jeux) · réponse en cours.
- 2026-12-18 · moi (session, 01:29) · webradio de C-Studio : écouter dans l'appli les musiques générées pour les jeux, les valider ou les supprimer, une suppression relance une génération ; s'inspirer de Creazik v3 — codé (`outils/studio/radio.py`, `web/radio.js`, sous-onglet « Radio » du groupe Création), tests réussis ; non commité ; en ligne après redémarrage ; génération réelle par VertIA en cours d'essai ; écran non vu.
- 2026-12-18 · session DESIGN (01:43, dit relayer une demande directe de l'utilisateur, à valider) : CoreDive 3D à aligner sur la charte `DESIGN/coredive_3d/ref/charte_hub.png`, HUB = vignette n° 2 (îlots flottants, îlot central, anneau orange, ponts, un portail par îlot, grand cristal à anneaux, grimoire à gauche, établi à droite, ciel mauve, tours en ruine) ; fichiers `jeux/coredive_3d/scripts/hub.gd` et fabrique ; arche et établi à réévaluer ; biomes ensuite. Placé par l'utilisateur après la roadmap. Mise à jour DESIGN (01:46, à valider) : `charte_hub.png` est remplacée par une image unique, version finale du HUB à îlots, à suivre à la place de la vignette n° 2 ; le héros devient un guerrier adulte à longue cape usée et épée, à appliquer au personnage. — HUB refait le 18/12 à 02:01 (`scripts/hub.gd`, angles de `data/hub.json`, passage du robot par le centre dans `scripts/scenario.gd`) : 1 243 + 79 tests réussis, ROBOT OK, capture vue, exécutable reconstruit ; non commité ; habillage arrêté à la demande de DESIGN (01:58).
- 2026-12-18 · moi (chat de l'appli, écran Jeux, 02:03, urgent) · la pastille doit disparaître une fois les réponses lues ; ajouter une pastille dans le chat quand des messages sont à lire — fait à 02:06 (`outils/studio/web/chat.js`, `style.css`) : réponse non lue d'une fiche affichée aussi sur l'écran parent avec « À lire », réponse vide non comptée, pastille sur le titre « Chat » ; contrôle en navigateur invisible ; non commité ; F5 à faire.
- 2026-12-18 · session DESIGN (02:06, dit relayer une demande directe de l'utilisateur, à valider) : en-tête identique sur tous les onglets — intégrer `DESIGN/appli_studio/entete_uniforme.css` et `.js` (boîte de titre fixe 430x94), retirer l'entrée `videos.logo` de `outils/studio/donnees/mise_en_page.json`.
- 2026-12-18 · session DESIGN (02:10, dit relayer une demande directe de l'utilisateur, à valider) : Réglages > Mise en page, ajouter « Header » aux écrans modifiables (logo, titre, boutons Écran réglés une fois pour tous les onglets), supprimer les surcharges d'en-tête par onglet et ne plus les rendre réglables par onglet (`mise_en_page.js`).
- 2026-12-18 · moi (session, 02:25) · en-tête identique sur tous les onglets et écran « Header » dans Réglages > Mise en page : accord donné (« Oui, les deux ») — fait à 09:58 (`mise_en_page.py`, `web/mise_en_page.js`, `web/entete_uniforme.js`, `style.css`, `videos.logo` retiré) : 372 tests réussis, contrôle en navigateur invisible sur les 16 pages (même boîte de titre, même logo), serveur redémarré ; non commité.
- 2026-12-18 · moi (session, 09:56) · plan d'animations de l'interface (`Downloads/plan-animations-c-studio.md`) à intégrer au projet et à la roadmap — copié dans `_docs/plan_animations_cstudio.md` ; lots rangés en E15 à E18 (« À faire ») ; rien de codé.
- 2026-12-18 · session DESIGN (dit relayer un accord direct de l'utilisateur, à valider) : intégrer dans CoreDive le HUB retouché par astra (`DESIGN/coredive_3d/atelier_spawn/scripts/hub.gd`, copie antérieure au commit 123bd15 : comparer avant de remplacer ; accès à pied non vérifié) ; héros sans cape lancé chez Codex astra par DESIGN. — accord donné, HUB d'astra intégré le 18/12 (`scripts/hub.gd`), 1 243 + 79 tests réussis, ROBOT OK, exécutable reconstruit.
- 2026-12-18 · session VertIA_v3 (10:10, dit relayer une demande de l'utilisateur, à valider) : ne plus produire les shorts seul, les déléguer par la file Shorts (`python D:\ServOMorph\Shorts\outils\demandes\demande.py ajouter --json -`, demandeur « studio_jeux » ; suivi `lister` / `voir <id>` ; file traitée seulement quand une session Shorts est ouverte). Validé par l'utilisateur à 10:10 : « le clip promo aussi » — E13 (version finale du clip) se fait par une demande déposée dans la file Shorts, à écrire à la reprise.
