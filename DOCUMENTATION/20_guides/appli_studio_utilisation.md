---
type: guide
description: Utiliser l'application C-Studio : lancement, groupes et sous-onglets, pages Jeux, Tests, Consoles, Assets, Design, Titrage, Vidéos, Radio, Orchestrateur, Équipe, R&D, Prompts, Planning, Studio, Mise en page et Manette, fiche, documents, retours, chat, Urgent, captures et voix
tags: appli-studio, utilisation
maj: 2026-12-19
---

# Utiliser l'application C-Studio

Décrit le code de `outils/studio/` (interface `web/`, serveur `serveur.py`) et les briefs `CODEUR/brief_tranche8.md` à `brief_tranche16.md`. Les résultats des contrôles figurent dans les bilans du TESTEUR.

## Lancer l'application

```
python run_studio.py
```

Le lanceur ne démarre le serveur sur `127.0.0.1:4100` que s'il ne répond pas déjà, ouvre Edge (à défaut Chrome) en mode application sur ce serveur, puis replace la fenêtre sur le dernier écran choisi (écran principal par défaut) et la maximise. Si une fenêtre C-Studio est déjà ouverte, il la ramène au premier plan sans en ouvrir une seconde (« Le studio est déjà ouvert. »). Fermer la fenêtre arrête le serveur s'il a été démarré par ce lanceur ; un serveur déjà présent est réutilisé : voir [les pièges](appli_studio_pieges.md).

La version affichée (« Version du … (identifiant) ») est la date et l'identifiant du dernier commit de `outils/studio`. L'interface adapte son échelle à la fenêtre ; quand la manette est active, une bande réserve la place du bandeau d'aide.

L'en-tête porte le logo, le titre de la page, le sélecteur **Écran** (un bouton par écran branché, de gauche à droite ; un clic y déplace et maximise C-Studio, et le choix est mémorisé dans `donnees/ecran.json`) et l'interrupteur **Animations : Complètes / Discrètes / Aucune** (voir [Animations](appli_studio_animations.md)).

## Groupes, sous-onglets et chat

La barre de gauche comporte cinq groupes, avec icône et libellé : **Jeux**, **Création**, **Agents**, **Pilotage** et **Réglages**. Sous l'en-tête, la barre de sous-onglets affiche les pages du groupe actif ; chaque groupe retrouve le dernier sous-onglet utilisé. Les pages sont :

| Groupe | Sous-onglets |
|---|---|
| Jeux | Jeux, Tests, Consoles |
| Création | Assets, Design, Titrage, Vidéos, Radio |
| Agents | Orchestrateur, Équipe, R&D, Prompts |
| Pilotage | Planning, Studio |
| Réglages | Mise en page, Manette |

Le panneau de droite est le [chat](#chat) ; il se replie par le bouton « Chat ». Les guides dédiés couvrent [l'Agent R&D](appli_studio_rd.md), [Consoles](appli_studio_consoles.md), [Titrage](appli_studio_titrage.md), [Prompts](appli_studio_prompts.md), [Vidéos](appli_studio_videos.md), [Radio](appli_studio_radio.md), [l'Orchestrateur](appli_studio_orchestrateur.md), [le guidage des tests](appli_studio_guidage_tests.md) et [la Manette](appli_studio_manette.md).

## Page Jeux et fiche d'un jeu

La page Jeux affiche un bouton **En cours de dev** qui ne garde que les projets marqués `en_dev` dans `projets.json`. Chaque carte montre une capture ou « Pas encore de capture », un badge « En cours de dev » si besoin, les boutons Lancer et Tester, la date du dernier commit, le nombre d'actions ouvertes et de tests manuels, « Dossier introuvable » si le dossier manque, et « Voir la fiche ». Les états des tâches en cours ou récentes s'affichent dans la carte.

La fiche a trois onglets : Aperçu, Documents, Retours.

- **Aperçu** : moteur, dossier, dernier commit, note du registre, modes de jeu, boutons Lancer et Tester, résultat des tâches, « Actions ouvertes » et « À faire », puis les tests manuels et le bouton **Me guider**.
- Les marqueurs `[P1|ouvert]` deviennent une pastille et un statut ; `[ ]` et `[x]` deviennent une case non modifiable.
- Les lignes « Actions ouvertes » renvoient à leur fichier `réf:` quand il est dans l'inventaire ; les titres des tests manuels ouvrent la section correspondante dans le lecteur.

## Lancer et Tester

Les commandes viennent de `projets.json` (voir [ajouter un jeu](appli_studio_ajouter_un_jeu.md)). Un bouton grisé signifie : aucune commande, ou exécution en cours.

Un projet dont la commande `lancer` existe passe par l'overlay **Préparation du lancement** (jeton de carte graphique, mémoire vive, vérifications, lancement), avec **Annuler** et **Lancer sans attendre** ; le suivi de la tâche prend ensuite le relais. Détail dans [Lancer un jeu depuis C-Studio](appli_studio_lancement_jeu.md).

| État affiché | Sens |
|---|---|
| Lancement : en cours d'exécution | le processus lancé ou un de ses descendants tourne ; second lancement refusé |
| Lancement : lancé, puis fermé (résultat non vérifié) | tout est arrêté avec le code 0 ; un plantage du jeu peut passer inaperçu |
| Tests : terminé sans erreur (code 0) | la commande de tests a rendu 0 |
| échec (code N) | code de retour différent de 0 |
| arrêtés, délai dépassé | tests arrêtés après 900 s |

- L'application n'arrête jamais un jeu.
- La dernière exécution est retrouvée au rechargement de la page, pas après un redémarrage du serveur.
- La fin de la sortie (8 000 derniers octets) est affichée.

## Onglet Documents

Dans la fiche d'un projet, l'onglet Documents affiche un lecteur en deux panneaux.

- **Arborescence** : fichiers `.md` et `.txt` du projet, groupés en « À la racine », « Contexte » (`_contexte/`), « Conception » (`DESIGN/`, `docs/`, `_docs/`) et « Autres ». Un dossier de plus de 2 000 fichiers est résumé au lieu d'être détaillé.
- **Recherche** : champ « Rechercher dans les documents » (deux caractères au moins), jusqu'à 100 résultats avec extraits. « Arborescence » revient à la liste.
- **Tout le projet** : affiche aussi les dossiers masqués par défaut (`.claude`, `.agents`, `.opencode`, `archives`, `_archives`, `tmp`, `scratch`, `_codex*`). Les caches (`.godot`, `.git`, `node_modules`, `.venv`, `venv`, `__pycache__`, `.pytest_cache`, `build`) ne sont jamais listés.
- **Actualiser** relit l'inventaire, gardé en mémoire depuis la première lecture.
- Les fichiers sensibles sont exclus : `.env*`, extensions `.pem`, `.key`, `.pfx`, `.p12`, noms contenant secret, token, mot de passe, identifiant, etc. Les fichiers dépassant 1 Mo ne sont affichés que par leur début.
- Le rendu Markdown gère titres, listes, tableaux, cases à cocher, code, gras et liens relatifs vers un autre document ou une image de l'inventaire ; un lien externe n'est pas suivi.

## Onglet Retours

Titre facultatif (64 caractères), texte obligatoire (8 000). Une ligne indique la destination :

- **Projet avec fichier de retours** : « Transmis au fichier de retours du jeu ». Copie datée dans `donnees/sauvegardes/` avant la première écriture de chaque démarrage du serveur.
- **Autres projets** : « Conservé dans le studio, non transmis à une session » (`donnees/retours/<id>.json`).

Sur chaque retour : un menu **Statut** (nouveau, en analyse, à valider, résolu, bloqué), enregistré dès le choix ; une zone de réponse et un bouton **Répondre**. Aucune suppression depuis l'application.

## Chat

Panneau latéral repliable, une conversation par écran affiché. Guide détaillé : [chat et bouton Urgent](appli_studio_chat_urgent.md).

- L'en-tête indique l'écran courant (« Écran : … »). Seuls les messages de cet écran s'affichent ; le brouillon et les captures jointes restent attachés à leur écran.
- **Envoyer** (ou Entrée) envoie le message ; Maj+Entrée va à la ligne. Une réponse à la fois par écran ; une réponse en cours sur un autre écran ne bloque pas l'envoi.
- **Claude rapide** répond par défaut : modèle lu dans `outils/studio/chat_config.json` (`haiku` par défaut), outils `Read`, `Glob`, `Grep` seulement, lecture seule. La réponse s'affiche progressivement et sa durée apparaît en dessous. Le processus est gardé ouvert par conversation, arrêté après 10 minutes sans message, et trois conversations vivantes au plus.
- Chaque message est précédé d'un bloc court (1 500 caractères au plus) qui décrit l'écran affiché et, pour un projet, sa fiche.
- **Demander à la session** envoie le message à la session Claude Code qui écoute le chat ; bouton désactivé avec explication si elle n'écoute pas. Les réponses sont libellées « Claude » ou « Claude (session) ».
- **Urgent** envoie la demande en file urgente pour la session sans le Claude rapide, même si une réponse est en cours sur l'écran.
- **Nouvelle conversation** vide l'écran courant, archive ses messages dans `donnees/chat_archives/`, oublie sa session et ferme le processus Claude associé.
- Une réponse non lue sur un autre écran pose une pastille sur le bouton du sous-onglet concerné et sur celui de son groupe ; elle s'efface quand l'écran est ouvert.
- **Capture** ouvre la sélection de zone de Windows ; au retour dans la fenêtre, l'image du presse-papiers est jointe. Ctrl+V dans le champ joint aussi une image. Quatre captures au plus par message, message possible avec capture seule. Stockage `donnees/captures/<uuid>.png`, PNG seulement, 10 Mo au plus.
- Tout message part vers le service en ligne de l'abonnement : aucun secret ni donnée personnelle.

## Voix

Bouton **Micro** (cliquer pour enregistrer, « Arrêter » pour finir) : le son est converti en WAV 16 kHz, transcrit, ajouté au message puis envoyé. Case **Lire les réponses** : la réponse suivante est dite à voix haute (2 000 caractères au plus, blocs de code remplacés par une mention). Transcription et lecture passent par le portail VertIA (dossier `D:/ServOMorph/VertIA_v3`, session `studio_jeux`).

Si le portail est arrêté ou si la session n'est pas déclarée, un message clair s'affiche avec la marche à suivre (`vram_lock.py` de VertIA, pause à lever) ; le chat écrit continue de fonctionner.

## Page Tests

Une section par projet ayant des tests manuels ou une commande de tests : bouton **Tester**, accès à la fiche, résultat de la tâche et sections de tests manuels en lecture seule. Un bloc **C-Studio et hors jeux** avec son bouton **Me guider** reprend les contrôles de `tests_manuels.md` non rattachés à un projet. Voir [guidage des tests](appli_studio_guidage_tests.md).

## Page Équipe

Par zone de `.claude/zones.md` dotée d'un `agent_role.md` : rôle, tâche déclarée et actions ouvertes. La tâche est déclarée, pas détectée :

```
python outils/studio/activite.py <agent> "<etat>" "<tache>"
```

États : `en cours`, `en attente`, `termine` (affiché « terminé »). La déclaration remplace la précédente ; sans déclaration, la page affiche « Aucune activité déclarée ».

## Page Studio

Affiche les phases d'un jeu (cadrage des modes, prototype solo, production, écran scindé, distance, finition, publication), les métiers et leur agent (« à créer » s'il n'y en a pas) et les modes de chaque jeu. Source : `outils/studio/phases.json` et le registre des projets. Consultation seule.

## Page Assets

Atelier d'assets de chaque jeu : onglets 3D, 2D, Sons et Mes variantes, recherche et filtres, aperçu 3D dans la page, recadrage et copie PNG, variantes, licences et import préparé. Voir [l'éditeur d'assets](appli_studio_editeur_assets.md).

## Page Design

Lecteur des documents et images de `DESIGN/` de studio_jeux, groupés par dossier de premier niveau. Même recherche et même lecteur que l'onglet Documents ; la case « Tout le projet » n'apparaît pas. Une image s'affiche sur fond damier ; une page `.html` (maquette) s'ouvre dans un cadre isolé `sandbox`.

## Page Vidéos

Liste les fichiers `.mp4` de `outils/promo/sortie`, le plus récent en haut, avec date et durée. Un clic charge la vidéo dans le lecteur du navigateur ; **Actualiser** relit le dossier. Aucune vidéo : « Aucune vidéo ». Détail : [Vidéos](appli_studio_videos.md).

## Page Radio

Pistes musicales des jeux et pistes générées, filtrées par jeu, avec lecture enchaînée, validation, suppression, régénération et génération d'une nouvelle musique par le portail VertIA. Détail : [Radio](appli_studio_radio.md).

## Page Orchestrateur

Vue d'ensemble, détail par clic, documents sources, monde animé des agents, vitesses, quotas et agents permanents : voir [le sous-onglet Orchestrateur](appli_studio_orchestrateur.md) et [vitesses et repère 5 h](appli_studio_vitesses_repere.md).

## Page Agent R&D

File R&D ordonnée et chat direct avec la zone RECHERCHE : voir [Agent R&D](appli_studio_rd.md).

## Page Consoles

Parcours de dépannage guidés par console, étapes, notes et schémas : voir [Consoles](appli_studio_consoles.md).

## Page Titrage

Polices de titrage à valider, répertoire des polices validées, aperçus des titres et demandes à DESIGN : voir [Titrage](appli_studio_titrage.md).

## Page Prompts

Modèles de prompts, composition avec aperçu, copie, historique et gestion des modèles : voir [Prompts](appli_studio_prompts.md).

## Page Planning

Lecture seule de `roadmap_dynamique.md` : date de dernière modification, jauge « N lignes sur 150 » et sections dans l'ordre **En cours**, **Com SV**, **En attente de moi**, **À faire** (sous-titres par jour), **Boîte d'entrée**, **Cap**, **Terminé**, puis les autres dans leur ordre. Les puces deviennent des listes et les lignes de tableau sont affichées avec le code et le gras reconnus. **Actualiser** relit le fichier ; la page est aussi relue toutes les 60 secondes quand elle est affichée.

## Page Mise en page

La page liste les écrans modifiables (en-tête et pages) avec le nombre de réglages enregistrés, permet de réinitialiser un écran ou tout, et d'ouvrir l'édition d'un écran dans un calque. Le panneau latéral permet de changer d'écran, choisir un objet, régler x, y, largeur, hauteur, masque et empilement, activer le magnétisme, annuler ou refaire, réinitialiser l'objet ou l'écran, changer de côté, enregistrer et terminer. Les objets se déplacent et se redimensionnent à la souris ou aux flèches (Maj : pas de 10) ; Alt + flèches règle la taille et Alt pendant le glisser désactive le magnétisme ; Ctrl+Z / Y annulent ou refont, Ctrl+S enregistre, Échap termine. Les réglages sont écrits dans `donnees/mise_en_page.json` et appliqués à l'écran courant et à l'en-tête ; sans réglage, l'application reste telle quelle.

## Page Manette

- Affiche la manette détectée, les noms de boutons selon la disposition (Xbox, Nintendo, PlayStation), l'origine du réglage (profil appris, disposition standard, PowerA NSW, non reconnue) et la liste des commandes.
- **Apprendre les boutons** : une consigne à la fois pour chaque emplacement (A, B, X, Y, épaules, gâchettes, Start, Select, croix, sticks). « Passer » saute une étape ; maintenir 1,5 s un bouton déjà réglé passe aussi ; Échap ou « Annuler » arrête. Le profil est enregistré par identifiant de manette dans `donnees/manette.json`.
- **Revenir au réglage par défaut** efface le profil de la manette détectée.
- La manette n'agit que si la fenêtre de l'application a le focus. Croix ou stick gauche déplace la sélection, A valide, B revient, LB/RB changent de groupe, LT/RT de sous-onglet, stick droit fait défiler, X lance la dictée, Y ouvre le chat, Start envoie, Select affiche l'aide. Un bandeau en bas rappelle les commandes utiles.
- Restent à la souris ou au clavier : la saisie de texte (ou sa dictée), la sélection de zone pour une capture, la visionneuse 3D et l'intérieur de la maquette. Détail : [Manette](appli_studio_manette.md).

## Sources

`outils/studio/serveur.py`, `outils/studio/taches.py`, `outils/studio/etat.py`, `outils/studio/retours.py`, `outils/studio/chat.py`, `outils/studio/permanent.py`, `outils/studio/contexte.py`, `outils/studio/captures.py`, `outils/studio/voix.py`, `outils/studio/documents.py`, `outils/studio/routes_documents.py`, `outils/studio/videos.py`, `outils/studio/radio.py`, `outils/studio/manette.py`, `outils/studio/equipe.py`, `outils/studio/phases.json`, `outils/studio/rd.py`, `outils/studio/consoles.py`, `outils/studio/titrages.py`, `outils/studio/prompts.py`, `outils/studio/planning.py`, `outils/studio/mise_en_page.py`, `outils/studio/atelier.py`, `outils/studio/assets.py`, `outils/studio/ecrans.py`, `outils/studio/vram.py`, `outils/studio/preparation.py`, `outils/studio/web/index.html`, `app.js`, `documents.js`, `chat.js`, `voix.js`, `studio.js`, `atelier.js`, `atelier3d.js`, `videos.js`, `radio.js`, `rd.js`, `consoles.js`, `titrage.js`, `prompts.js`, `planning.js`, `mise_en_page.js`, `manette.js`, `manette_logique.js`, `monde.js`, `orchestrateur.js`, `ecrans.js`, `vram.js`, `animations.js`, `CODEUR/brief_tranche8.md` à `brief_tranche16.md`.
