---
type: guide
description: Lancement d'un jeu dans C-Studio : réservation de la carte graphique VertIA, optimisation de la mémoire vive, vérifications, lancement et suivi de la fenêtre
tags: appli-studio, lancement, vram, memoire
maj: 2026-12-19
---

# Lancer un jeu depuis C-Studio

Décrit `outils/studio/vram.py`, `outils/studio/preparation.py`, `outils/studio/taches.py`, `outils/studio/groupe.py`, `outils/studio/web/vram.js` et l'appel dans `outils/studio/web/app.js`. Pour la commande de lancement d'un jeu, voir [Ajouter un jeu](appli_studio_ajouter_un_jeu.md).

## Déclenchement

- Un projet est lançable s'il a une commande `lancer` dans `outils/studio/projets.json`. L'interface reçoit `reserve_vram: true` dès que `lancer` existe et fait passer le clic sur **Lancer** par la préparation (overlay « Préparation du lancement »).
- L'overlay appelle `POST /api/vram/<identifiant>/reserver`. Le serveur crée une réservation et suit son état par `GET /api/vram/<identifiant>`, interrogé toutes les 500 ms par l'interface.
- Une seule réservation à la fois peut être en attente ou lancée. Une demande pour un autre projet reçoit 409 avec le nom du projet détenteur ; une demande pour le même projet relit son état. Un projet sans commande `lancer` ou inconnu renvoie 404.
- Réglages du projet dans `vram` : `gb` (Go demandés, 1,0 par défaut) et `minutes` (durée demandée, 30 par défaut).

## Les cinq étapes

Le suivi expose les étapes `Jeton de la carte graphique`, `Carte graphique disponible`, `Mémoire vive optimisée`, `Vérifications`, `Lancement`. La progression vaut 100 % à l'état `lance` ou `terminee`, sinon le rang de l'étape sur 5.

1. **Jeton de la carte graphique** : le serveur appelle `python -X utf8 D:\ServOMorph\VertIA_v3\_orchestration\vram_lock.py acquire studio_jeux --gb <gb> --minutes <minutes> --note "jeu <id> lance depuis C-Studio"` (délai maximal 60 s par appel). En cas de refus temporaire (codes 2, 3, 4 ou 7), il interroge `status --json` pour connaître le détenteur, le rang d'attente dans la file et la fin estimée, puis réessaie toutes les 20 s.
2. **Carte graphique disponible** : le jeton est disponible quand `acquire` rend 0 ; le jeton renvoyé sur la sortie d'erreur est conservé en interne et n'est jamais exposé par l'API. Messages prévus : code 7 carte mise en pause par l'utilisateur dans VertIA, code 3 mémoire de la carte non mesurable, code 4 carte occupée par un autre programme, code 8 session `studio_jeux` non déclarée dans le verrou de VertIA.
3. **Mémoire vive optimisée** : `optimiser_ram` vide la mémoire de travail des processus accessibles (sauf le processus lui-même) et calcule les Mio libérés et la mémoire libre restante. Le message indique « Mémoire vive : X Mo libérés, Y Go libres ».
4. **Vérifications** : `verifier` contrôle la présence de la commande, du dossier du jeu, du script `.py` (pour une commande `python`) ou du programme, et la mémoire libre par rapport à `ram_go` (2,0 Go par défaut). En cas de problème, le jeton est libéré et la réservation passe à `refusee` avec « Lancement impossible : … ».
5. **Lancement** : la commande est exécutée dans le dossier du projet par `Taches.demarrer` (sortie écrite dans un journal temporaire, processus suivi dans un objet Job Windows avec ses descendants). La réservation passe à `lance` avec l'identifiant de tâche. Une erreur de lancement libère le jeton et passe la réservation à `refusee`. Un lancement déjà en cours pour ce projet est refusé par `Taches` (409).

## Après le lancement

- La fenêtre du jeu est recherchée parmi les fenêtres visibles des processus de la tâche : la plus grande fenêtre hors consoles, d'au moins 320 × 200 pixels. Elle est mise sans bordure à la taille exacte de l'écran principal, au premier plan. L'attente dure jusqu'à 60 s, avec trois essais au plus.
- Pendant que la tâche tourne, la réservation prolonge le jeton par `extend studio_jeux --minutes <minutes>` dès qu'il reste moins de 300 s, puis recommence la surveillance toutes les 10 s au plus.
- Quand la tâche n'est plus active, le jeton est libéré par `release studio_jeux --jeton <jeton>` et l'état devient `terminee` (« Jeu fermé, carte graphique libérée »). L'application n'arrête jamais le jeu elle-même.

## Overlay et boutons

- L'overlay affiche le nom du jeu, le message courant, la liste des cinq étapes avec l'étape faite ou courante, une barre de progression et le temps d'attente. Si le détenteur est marqué long ou si la durée restante est inconnue, la barre défile sans promettre de durée ; sinon elle affiche le rang, le temps restant et l'attente écoulée.
- **Annuler** (ou Échap) appelle `POST /api/vram/<id>/annuler` tant que l'overlay suit une réservation non finie, ferme l'overlay et annule la demande auprès du verrou. Une annulation n'est acceptée par le serveur qu'à l'état `attente` ; sinon la réponse est 409.
- **Lancer sans attendre** annule la réservation en attente puis lance directement `POST /api/projets/<id>/lancer`, sans jeton, sans optimisation de mémoire vive et sans vérifications.
- Quand l'état vaut `lance` ou `terminee`, l'overlay se ferme après 1,2 s et le suivi de la tâche prend le relais (résultat affiché dans la carte ou la fiche).
- La barre indéfinie de l'overlay respecte `prefers-reduced-motion` (animation coupée).

## Limites

- La réservation exige le verrou VertIA au chemin fixe ci-dessus et la session `studio_jeux` déclarée côté VertIA ; sans cela la réservation est refusée.
- Ramasser les processus, mesurer la mémoire et placer la fenêtre utilisent les API Windows ; l'optimisation de la RAM n'agit que sur les processus accessibles.
- La mémoire libre est vérifiée au moment des vérifications ; elle peut baisser avant le lancement effectif.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Ajouter un jeu](appli_studio_ajouter_un_jeu.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/vram.py`, `outils/studio/preparation.py`, `outils/studio/taches.py`, `outils/studio/groupe.py`, `outils/studio/web/vram.js`, `outils/studio/web/app.js`, `outils/studio/web/vram.css`, `outils/studio/serveur.py`, `outils/studio/projets.json`, `outils/studio/tests/test_vram.py`.
