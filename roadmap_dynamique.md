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

- 2026-12-17 · utilisateur (20:30, capture du menu) : trop d'onglets au premier niveau (15), les réorganiser en sous-onglets — fait (7dcb8ff) : 5 groupes, 15 pages en sous-onglets, parcours automatique 30 passages sans accroc ; en ligne sans redémarrage.
- 2026-12-17 · VibeObs (20:20, demande de l'utilisateur chez elle, confirmée ici à 20:25) : VibeObs et ses agents en direct dans le Monde (fichier d'état écrit chez elle), pont « Com SV » nommé — fait (34838b0, 08c3988), en ligne.
- 2026-12-17 · utilisateur (20:02, capture) : déplacer la mascotte dans l'en-tête, à droite du titre d'onglet — fait (`outils/studio/web/mascotte.css`), capture vue sur Jeux et Orchestrateur.
- 2026-12-17 · utilisateur (19:52) : arrêter les sessions Sonnet, ne garder que Fable — arrêt envoyé aux 6 sessions (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life) ; cette session reprend leurs tâches (P devient S) et délègue à opencode et Codex.
- 2026-12-17 · utilisateur (19:40) : chat avec Claude ouvert par défaut ; (19:38, capture) overlay à placer entièrement entre le titre « Jeux » et le badge « Maquette », titre décalé de 30 % à gauche — la capture montre la maquette de DESIGN : transmis à DESIGN (la vraie appli a déjà le chat ouvert et le titre à gauche).
- 2026-12-17 · utilisateur à la voix (test de Nuit Cendrée, campagne à deux, 21:55) : améliorer le design des maisons ; deux bouches d'incendie toujours côte à côte dans une des rues ; éclairage jugé meilleur. En visée, les armes sont trop hautes à l'écran : les baisser. Effets du Kaboom à revoir : une grosse explosion qui envahit toute la ville. Kaboom : genre explosion nucléaire. Retirer l'indication « rechargé » de l'écran. Marche des joueurs à corriger : ils glissent comme sur du patin à glace (redit : c'est le déplacement de l'autre joueur, vu à l'écran, qui donne cette impression). Hangar : il était déjà ouvert, y mettre une porte. Tous les hangars semblent ouverts (impression du joueur). Ne porter que deux armes et pouvoir les échanger. Problème d'apparition d'un monstre, surgi juste à côté des joueurs (détail à faire préciser). Atouts : un atout pris ne doit plus valoir pour les deux joueurs, chaque joueur prend les siens. Un zombie est resté coincé ; afficher un repère de position des zombies (transcription incertaine, à confirmer). Remettre l'affichage de la position des zombies : radar du commit fe99303 de Jeux_Claude (12/12, scripts/radar.gd), retiré à sa demande du 13/12 ; il parle de le refaire. Retirer l'ambiance brouillard. Texte : remplacer « munitions pleines » par « munitions max ». Bug de visée : la cible se pose parfois sur l'autre joueur, à interdire. Équilibrage : trop d'argent en campagne à deux, à réduire. Bug du labo : quand un joueur en sort, les deux sont ressortis (téléportés au port) ; seul celui qui sort doit ressortir. Bug des portes : au retour dans la zone du centre, les portes déjà ouvertes étaient refermées. Retirer les indices à l'écran du type « un Bondisseur va sauter, écartez-vous » : il y en a trop. Lisibilité de la quête de l'antidote : les joueurs ne savent pas quel composant manque ni où porter les pièces ; « on passe trop de temps à les chercher » (objectifs à mieux signaler) ; bilan de fin : « ça manque de clarté, les consoles, les trucs et tout, mais sinon c'est cool ». À confier à la session Nuit Cendrée à sa reprise (Jeux_Claude en lecture seule pour studio_jeux), rien de fait pendant le test.
- 2026-12-17 · utilisateur (19:35) : informer VibeObs du problème opencode (gratuit utilisé au lieu du payant) pour débogage, usage des deux modèles et choix du modèle par mission — message envoyé à VibeObs, proposition attendue.
- 2026-12-17 · utilisateur (19:24, capture) : réinitialisation faite (5 h 0 %, semaine 47 %, Fable 0 %), il en reste 2 à utiliser d'ici le 31/12 ; tout relancer à vitesse normale — « reprise » envoyée aux 6 sessions, plan des quotas écrit dans « Cap ».
- 2026-12-17 · utilisateur (19:22) : ajouter VibeObs au monde des agents — fait (commit e384e4c), visible dans l'Orchestrateur avec la nouvelle vue Monde de DESIGN (afe00c5).
- 2026-12-17 · utilisateur (chat, CoreDive 3D, 19:19, urgent) : réserver la VRAM au clic sur « Lancer », overlay d'attente avec barre — fait (e384e4c, `outils/studio/vram.py`), en ligne ; essai réel par l'utilisateur à faire (`tests_manuels.md`).
- 2026-12-17 · épicier VibeObs (19:22) : patch des lanceurs et 49 tests — relus, appliqués (886d022) ; premier lancement réel d'opencode avec le patch à constater.
- Reports du tri de 19:30 (détail en archive) : DESIGN — titres sous les icônes du menu, usure et brume, mascotte, retouche Kaboom (accord utilisateur) ; visuel « agent à décoincer » dans le Monde ; R&D — LLM local permanent, passe assets tous les 3 jours ; tranche 29 lots 3 et 4 (opencode) et panneau qui recouvre le chat ; rendus opencode `doc_cstudio` et `fonds_cartes_integration` à contrôler ; audit `_docs/audit_roadmap_dynamique.md` à présenter.
- 2026-12-17 · utilisateur (22:58) : le prévenir quand lancer un `/close`, à rythme régulier (premier : après 00:20 le 18/12, puis chaque fin de journée de travail, avant le gel du 21/12 à 20 h, et avant chaque remise à zéro du samedi 17 h si la marge le permet).
- 2026-12-17 · utilisateur (23:08) : à 95 % de la fenêtre de 5 h, la session s'arrête proprement (sauvegarde de reprise, journal à jour, aucune tâche entamée) pour repartir après la remise à zéro de 00:20.
- 2026-12-17 · session DESIGN (23:13, dit relayer une demande directe de l'utilisateur, à valider) : pastille « 2 » des sous-onglets coupée et posée sur le texte « Jeux » ; correctif de 3 lignes dans `DESIGN/appli_studio/sous_onglets.css` à ajouter à la fin de `outils/studio/web/style.css`. À intégrer après 00:20.
- 2026-12-17 · moi (chat, écran Jeux) · mais non je te demande de baisser de 10% la transparence pour qu'on voit plus le fond, pas beospin de r et d · à trier
- 2026-12-17 · session DESIGN (23:19, dit relayer une demande directe de l'utilisateur, à valider) : le robot doit marcher sur le dessus des cartes ; `DESIGN/appli_studio/mascotte_marche.js` et `.css` à charger après `mascotte.js/.css` dans `outils/studio/web` ; contrôlé par DESIGN sur l'écran Jeux seul. À relire et intégrer après 00:20.
- 2026-12-18 · session Nuit Cendrée (00:22, dit relayer une demande de l'utilisateur, à valider) : règle générale, pendant une partie le guider pas à pas dans les tests manuels, il donne ensuite ses retours. Info relayée : Campagne à deux à la manette testée le 17 au soir, « c'est parfait ».
- 2026-12-18 · moi (session, 00:40) · au clic sur « Lancer » d'un jeu : réserver le jeton VRAM, attendre que la VRAM soit disponible, optimiser la RAM, vérifier qu'on est prêt, puis lancer ; barre de progression ; le jeu s'ouvre seul sur l'écran principal, en plein écran fenêtré — codé (`outils/studio/vram.py`, `preparation.py`, `web/vram.js`), 358 tests réussis, placement essayé sur l'écran 3 avec une fenêtre d'essai ; non commité ; en ligne après redémarrage du serveur ; essais réels dans `tests_manuels.md`.
- 2026-12-18 · moi (session, 01:10, message commun à VibeObs, Studio Jeux et Tableau de bord) · Tableau de bord surveille désormais les quotas et donne le rythme à toutes les sessions ouvertes ; transfert validé et autorisé, à faire à trois · passation envoyée à Tableau de bord (agents permanents, `etat_rythme.json`, consigne de C-Studio, règles de quotas) ; en attente de son format de messages et du canal à lire au `/start` ; `_contexte/on_start.md` à adapter ensuite.
- 2026-12-18 · session DESIGN (00:54, dit relayer un choix de l'utilisateur, à valider) : portail de CoreDive = arche CC0 « Arch Gate » (Kay Lousberg, https://poly.pizza/m/fdpw2itXb8), à juger en jeu ; téléchargement et intégration demandés à Studio Jeux, surface lumineuse par le code ; pas de portail Codex. Validé par l'utilisateur le 18/12 et intégré (`scripts/modeles.gd`, `assets/modeles/`) : 1243 tests et 79 tests d'interface réussis, parcours automatique réussi (Godot), captures vues, exécutable reconstruit à 01:11 ; non commité ; à juger en jeu (`tests_manuels.md`).
- 2026-12-18 · session DESIGN (01:03, à valider) : établi de CoreDive prêt à intégrer, `D:\ServOMorph\Anim3D\productions\20261218-005726-RetoucheEtabli\CoreDiveEtabli.glb` (954 triangles, objets Cristal* à matériau unique « Cristal » à recolorer par niveau, remplace `Niveau.modele_etabli`) ; vu en rendu Blender seulement, pas en jeu. Validé par l'utilisateur le 18/12 et intégré (`scripts/modeles.gd`, `assets/modeles/`) : 1243 tests et 79 tests d'interface réussis, parcours automatique réussi (Godot), captures vues, exécutable reconstruit à 01:11 ; non commité ; à juger en jeu (`tests_manuels.md`).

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
- 21:20 (S) : reprises du pilote, dans l'ordre : `menu_titres.css` et fonds de cartes de DESIGN (rendu opencode `fonds_cartes_integration`), guides `doc_cstudio` à relire, tranche 29 lots 3 et 4 (opencode), E8 à E12. Critère de chaque intégration : pytest, navigateur, parcours automatique sans accroc. À faire au prochain redémarrage accepté : rien d'autre que relancer le serveur (objet « sous-onglets » du catalogue de mise en page).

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

Dimanche 20 : répétition
- E9 (P). Répétition générale du déroulé par le TESTEUR, de bout en bout, à 1920x1080. Critère : liste des accrocs. Tests : bilan.
- E10 (P). Correction des accrocs de la répétition. Tests : pytest, TESTEUR.
- E11 (P). Documentation à jour (tranches 8 à 18), ancien nom « Studio Jeux » remplacé par « C-Studio », section de `tests_manuels.md` citant un retour supprimé réécrite. Tests : relecture.

Lundi 21 : finitions, gel à 20 h
- E12 (P). Derniers défauts, plan de secours écrit (que montrer si la voix, VertIA ou un jeu tombe). Critère : `_docs/presentation_2026-12-23.md`, section « Secours ». Tests : relecture.
- E13 (S). Clip promo, version finale. Tests : visionnage par l'utilisateur.
- E14 (S). `/close` des zones et commit de tout ce qui doit l'être, sur décision de l'utilisateur.

Mardi 22, 8 h : test de débogage complet (U avec P et S), corrections seulement.
Mercredi 23 : présentation.
Jeudi 24 : remettre le modèle gratuit par défaut dans `_codex/run_opencode.ps1` (décision de l'utilisateur relayée par VibeObs : Go jusqu'au 23/12, puis retour au gratuit ; détail `D:\ServOMorph\VibeObs\_docs\com_sv\modeles.md`) — à lui faire confirmer ici avant de changer.

Après l'événement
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
