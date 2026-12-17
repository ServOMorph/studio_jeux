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
- 2026-12-17 · utilisateur (19:16, texte d'origine de la mission Com SV collé ici) : agents permanents au lancement de Windows, vitesse réglable dans l'appli, jeu surprise le 11/01 réalisé par Studio Jeux — `run_demarrage.py` écrit et essayé à blanc ; inscription au démarrage de Windows en attente de son accord.
- 2026-12-17 · utilisateur (19:12) : cadrage « Com SV » confirmé ici pour la roadmap et l'agent Fable — section « Com SV » créée, agent `fable` ajouté au registre, tranche 30 lancée.
- 2026-12-17 · session VibeObs (19:10) : mission « Com SV » (Fable jusqu'au 11/01/2027, studio_jeux avancé au maximum, outils versés au kit, planning et vitesse dans l'appli, agents relancés au démarrage de Windows) — analyse rendue à VibeObs, aucune action ; attend la validation de l'utilisateur.
- 2026-12-17 · utilisateur (18:53, urgent, capture) : limites de la réinitialisation Fable (3 disponibles jusqu'au 9 mars 2027 ; recharge 5 h + Fable, rend la part Fable de la semaine, pas le reste) — système adapté : mémoire projet, point de reprise, hook de démarrage.
- 2026-12-17 · utilisateur (18:51) : agent Fable d'audit de la roadmap dynamique (frictions puis améliorations) — lancé, rendu attendu dans `_docs/audit_roadmap_dynamique.md` ; « accélère Fable encore » — déroulé de présentation écrit (`_docs/presentation_2026-12-23.md`).
- 2026-12-17 · utilisateur (18:24) : Ollama dans la commande de lancement des agents — ajouté à `/agent_studio` (texte court par le portail VertIA) ; contrôle du quota opencode face au Tableau de bord — fait (0 $ aujourd'hui, modèle gratuit, pas de pourcentage côté opencode).
- 2026-12-17 · utilisateur (18:17) : « délègue le plus que tu peux à opencode » — lots 2 et 3 de la tranche 29 et mise à jour des guides confiés à opencode après contrôle du lot 1.
- 2026-12-17 · utilisateur (18:12) : la réinitialisation dont il dispose vaut pour Fable — « pause sonnet et boost fable » : agents Sonnet mis en pause, la session Fable travaille en direct jusqu'à la limite.
- 2026-12-17 · utilisateur (18:06) : clore toute l'équipe avant la fin des quotas, et sauvegarde complète dynamique régulière pour relancer exactement où on en était — premier point écrit (`_contexte/reprise_equipe.md`), consigne envoyée aux agents ; automatisation à faire.
- 2026-12-17 · utilisateur (18:04) : « passe en vitesse boost » — en attente de son arbitrage : jauge Fable à 94 % au relevé de 18:04, seuil convenu d'arrêt et de /close.
- 2026-12-17 · utilisateur (chat, Orchestrateur, 17:58, urgent) : garder le cadrage actuel, équipe entière visible à la première arrivée dans l'onglet — règle transmise à DESIGN (18:03).
- 2026-12-17 · utilisateur (chat, Orchestrateur, 18:00, urgent) : visuel de l'Orchestrateur plus « gaming », plus lisible et intuitif — confié à DESIGN + opencode (18:03), avant/après à montrer.
- 2026-12-17 · tranche 29 (éditeur de mise en page) : plan d'Opus rendu, lot 1 confié à une session Sonnet (18:03) ; 5 points ouverts pour l'utilisateur (section 10 du plan).
- 2026-12-17 · utilisateur (18:10) · Commande pour lancer des agents, qui optimise leur lancement et leur clôture · fait : .claude/commands/agent_studio.md (lancer, clore, etat, relancer), run_agents.py étendu (agent libre, atelier)
- 2026-12-17 · DESIGN (18:08) · Titre en petit sous chaque icône du menu de gauche (DESIGN/appli_studio/menu_titres.css, essayé en 1920x1080 seulement) ; mascotte robot à venir dans la vraie appli · demandes rapportées par DESIGN, en attente de la confirmation de l'utilisateur
- 2026-12-17 · utilisateur (18:00) · Appli : onglet pour déplacer et redimensionner les objets de l'interface et gérer tout le visuel ; agent Claude Opus lancé en parallèle · tranche 29, brief CODEUR/brief_tranche29_editeur_ui.md, atelier atelier_editeur_ui
- 2026-12-17 · utilisateur (17:52, urgent) · Overlay au modèle fourni (pilule bleu nuit, filet or, coche, titre et ligne), centré dans l'en-tête de l'appli entre le titre d'onglet et le sélecteur d'écran · fait dans outils/bureau/annonce.py, capture de contrôle prise
- 2026-12-17 · utilisateur (17:55) · Analyser la roadmap et fournir des briefs pour des IA du cloud, avec le destinataire de chacun · fait : _docs/briefs_ia_cloud.md (6 briefs)
- 2026-12-17 · DESIGN (17:48) · Reporter dans l'appli réelle : cadres variés et vieillis, usure des boutons selon les clics, brume de fond croissante, onglet Paramètres pliable (prototype DESIGN/appli_studio/maquette/usure.js et usure.css) ; mascotte robot animée avec bouton on/off (en cours chez DESIGN) · demandes rapportées par DESIGN, en attente de la confirmation de l'utilisateur
- 2026-12-17 · utilisateur (17:55) · Appli : voir les agents qui tournent en permanence · tranche 28 par opencode, à partir du registre des agents permanents
- 2026-12-17 · utilisateur (17:50) · Agent de maintenance permanent de tout le projet (ses validations passent par Studio Jeux, qui ne remonte à l'utilisateur que si besoin) ; fichier lancé au /start qui relance tous les agents qui doivent travailler ; VibeObs informé, guide et valide les modifications de start, close, CLAUDE.md, AGENTS.md ; nouvelles régulières à VibeObs sur le système d'apprentissage et de mémorisation · en cours
- 2026-12-17 · utilisateur (17:40, urgent) · Planche complète des écrans de l'appli pour les animations (travail avec Claude), copiée dans le presse-papiers ; règle : overlay à valider à chaque copie dans le presse-papiers · planche faite ; règle mémorisée ; overlay cliquable « à valider » à ajouter à la file
- 2026-12-17 · utilisateur (chat, Orchestrateur, 17:30, urgent) · Appli : onglet pour écrire facilement des prompts de délégation (comme celui des animations visuelles) · tranche 27 par opencode, lancée
- 2026-12-17 · utilisateur (17:30) · Animations visuelles de l'appli : il travaille la liste avec Claude à partir d'un prompt fourni, puis donne un plan d'implémentation complet à déléguer à opencode · en attente du plan de l'utilisateur
- 2026-12-17 · utilisateur (17:16) · Agent des overlays : reçoit les demandes des autres sessions, les accepte sans validation, les planifie sans chevauchement avec 3 s d'écart, écran principal, intégré au design de l'appli ; images de référence générées par l'utilisateur à partir d'un prompt (4 propositions numérotées, puis 4 déclinaisons du choix) ; commande qui met ce prompt dans le presse-papiers · file d'overlays par opencode ; commande créée ; design après les images de référence
- 2026-12-17 · utilisateur (17:08) · Quotas : on ne change rien aux modèles ; Fable ralentit puis s'arrête à temps pour un /close propre · appliqué par cette session
- 2026-12-17 · utilisateur (17:08) · Lancer un agent qui analyse le système /close et /start, relève les points de friction et envoie les modifications à VibeObs, qui valide ou modifie puis répond « ok » · agent lancé (Sonnet), en attente de VibeObs
- 2026-12-17 · utilisateur (17:03) · Quotas : la jauge Fable doit arriver au bout 5 points avant la jauge semaine de Claude (cible : Fable = semaine + 5), pour qu'il reste du Sonnet pour terminer une fois Fable coupé · règle de pilotage ; écart relevé à 16:45 : Fable 88 %, semaine 89 %
- 2026-12-17 · utilisateur (17:00) · Quotas Claude : 3 réinitialisations disponibles, à utiliser avant la fin du mois (31/12) ; la limite hebdomadaire n'est donc pas un frein, c'est l'utilisateur qui déclenche les réinitialisations · règle de pilotage, appliquée
- 2026-12-17 · utilisateur (chat, Orchestrateur, 16:45, urgent) · Vitesse : accélérer tout le studio, puis retour à « normal » quand la barre blanche du quota 5 h atteint la moitié (18 h 30) · relayé aux sessions ; rappel programmé à 18 h 30
- 2026-12-17 · utilisateur (16:44) · Onglet Titrage : chaque police générée par DESIGN y apparaît, avec Valider / Invalider ; invalidée = supprimée et nouvelle génération mise en file · complément de la tranche 26, après son rendu ; DESIGN traite la file
- 2026-12-17 · utilisateur (16:42) · Appli : onglet « Titrage » — voir tous les titrages générés par Qwen pour les jeux, rangés par type de police (modèles, clic pour tout voir), les modifier ou les réutiliser : répertoire de polices réutilisable · tranche 26 par opencode (lancée 16:43)
- 2026-12-17 · utilisateur (chat, Orchestrateur, 16:39, urgent) · Règle : déléguer au LLM local tout ce qu'il fait à qualité égale à Claude, Codex ou opencode ; le temps n'est pas un critère · mémorisée ; R&D : établir quelles tâches passent le test de qualité
- 2026-12-17 · DESIGN (16:38) · Retouche de l'asset Kaboom : orange saturé (#FF6A00), surfaces émissives larges, métal usé ; même retouche pour Munitions si besoin · après le rendu des 4 assets, accord utilisateur à demander (Codex)
- 2026-12-17 · utilisateur (chat, Vidéos, 16:26, urgent) · Clip promo : « il n'y a pas le son » · musique bloquée : `studio_jeux` non déclaré dans `vram_lock.py` de VertIA (lu vers 16:30)
- 2026-12-17 · utilisateur (chat, Assets Nuit Cendrée, 16:27, urgent) · « check » · précision demandée dans le chat
- 2026-12-17 · utilisateur (chat, Orchestrateur, 16:21 et 16:29) · Renommer « Claude rapide » en « Messager » ; déclarer la session Studio Jeux (état « inconnu ») · P, transmis
- 2026-12-17 · utilisateur (chat, écran Vidéos, 16:25, urgent) · Clip promo : ajouter le logo de SereniaTech à la fin · en attente du fichier du logo (introuvable sur le disque)
- 2026-12-17 · DESIGN (16:23) · Générer 5 assets avec anim3d par Codex (liste RECHERCHE/a_creer.md) ; DESIGN rapporte un « Oui, les 5 » de l'utilisateur, non constaté ici · en attente de l'accord direct de l'utilisateur (accord en vigueur : un seul d'abord)
- 2026-12-17 · utilisateur (16:25) · Nouvel agent autonome « Consoles » : onglet dans l'appli pour se connecter à des consoles ; premier cas : PS3, Call of Duty mode zombies à deux en écran partagé (n'y arrive pas) ; l'agent donne les directives, schémas explicatifs dans l'appli · R&D (recherche) puis tranche 24 par opencode
- 2026-12-17 · utilisateur (16:19) · Appli : ajouter le mode « coller à la barre blanche du quota 5 h » dans le panneau Vitesses (jauge + repère affichés, consigne calculée seule) · P, tranche 23 après la 22
- 2026-12-17 · utilisateur (16:17) · Quotas Claude : coller à la barre blanche du quota 5 h (consommer au rythme du repère, ni au-dessus ni loin en dessous) ; remplace « vitesse normale » · toutes les sessions, relayé
Format : `AAAA-MM-JJ · origine (moi / <session>) · demande · destination`.
Les entrées sont triées dans « À faire », « En attente de moi » ou « Terminé » au plus vite (entre
deux tâches), puis retirées d'ici.

- 2026-12-17 · moi · R&D : meilleurs assets gratuits pour les jeux en cours de dev (à la demande de DESIGN), passe tous les 3 jours ; sinon création par Codex avec `anim3d` (statique ou animé), processus auto-amélioré sans validation ; onglet Jeux : marquer les jeux en cours de dev · R&D lancée (`_docs/brief_recherche_assets.md`), commande `anim3d` refaite, marque « en cours de dev » confiée au PILOTE
- 2026-12-17 · moi · Analyse R&D : LLM local permanent pour le tri, le relais entre sessions et le chat (gain de tokens et de latence, partage GPU avec VertIA) · R&D, à la reprise
- 2026-12-17 · moi (chat, écran Orchestrateur) · modifie le nom de claude rapide en Messager · à trier
- 2026-12-17 · moi (chat, écran Orchestrateur) · fait la déclaration de studio jeux · à trier
- 2026-12-17 · moi (chat, écran Orchestrateur) · accèlere jusqu'à te repemttre normal pour l'ensemble quand la barre blanche de mon quota atteint la moitié de la jauge · à trier
- 2026-12-17 · moi (monde, agent RECHERCHE) · lance ta file de travail · à trier
- 2026-12-17 · moi (monde, agent Studio Jeux) · affiche si y'a besoin que je décoince un agent je veux voir un peiti visuel qui l'affiche · à trier

## Cap : présentation du 2026-12-23
Décision de l'utilisateur du 2026-12-17. Toute la roadmap est ordonnée pour cette date.
- **Mardi 2026-12-22, 8 h** : tout le studio opérationnel, test de débogage complet avec l'utilisateur.
- **Mercredi 2026-12-23** : présentation à un étudiant de deuxième année d'école d'ingénieur informatique (Avignon), joueur, qui développe sur Roblox et aime Elden Ring, Valheim, Project Zomboid. Elle doit impressionner.
- **Destinataire : Nino.** Le studio et les jeux sont son cadeau de Noël, qu'il découvre le 23 : c'est une surprise, rien ne lui est montré ni envoyé avant.
- En parallèle (décision du 2026-12-17) : faire avancer **Nuit Cendrée** (`D:\ServOMorph\Jeux_Claude`) et **IA_Life** (`D:\ServOMorph\IA_Life`), IA_Life en vue de son intégration à l'onglet Orchestrateur. Ces deux projets ont leur propre zone : sessions dédiées, hors périmètre d'écriture de « Studio Jeux » et du pilote.
- Règles jusque-là : ce qui se voit en démonstration passe d'abord ; rien de nouveau après le **lundi 21 à 20 h** (gel) ; le 22 ne sert qu'à corriger ; une tâche qui ne sert pas la présentation part dans « Après l'événement ».
- Risque : quota hebdomadaire à 84 % le 17, remis à zéro le 19 à 17 h. Délégation maximale à opencode (consigne du chat, 15:12).

## En cours
- 19:12 (S) : tranche 30, planning « Com SV » et roadmap visibles dans C-Studio (opencode, `CODEUR/atelier_planning/`, brief `CODEUR/brief_tranche30_planning.md`). Critère : onglet Planning lisible dans l'appli. Tests : pytest, contrôle navigateur. Ensuite : tri de la Boîte d'entrée selon `_docs/audit_roadmap_dynamique.md`.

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
- (aucune)

## Terminé (archive)
Voir `_docs/archives/roadmap_dynamique_fait.md`.

- 2026-12-17 : C-Studio, tranches 9 à 14 intégrées (captures réelles, sans défilement, chat par écran, chat économe, Orchestrateur, manette, Vidéos) ; zone RECHERCHE créée.
