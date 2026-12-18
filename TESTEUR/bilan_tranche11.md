# Bilan tranche 11 (f639294), 2026-12-17

Instance d'essai sur 4199, navigateur sans fenêtre, serveur 4100 non touché. Trois appels réels sur cinq.

## Conforme

| Point | Constat |
|---|---|
| Affichage partiel | Faux Claude : texte qui s'allonge mot à mot. Réel : 24, 201, 398 puis 541 caractères |
| Bouton session | Désactivé avec mention tant que rien n'écoute, actif après /api/chat/attente ; message et réponse simulée affichés |
| Mort du processus | Tué au repos puis pendant la réponse : relance avec --resume, réponse terminée. Réel : le mot à retenir est rappelé après la mort |
| 3 conversations au plus | 3 processus au maximum sur 4 écrans, y compris 4 envois simultanés (tous terminés) |
| Arrêt du serveur | Processus serveur seul tué de force : 0 orphelin (3 faux, puis 1 claude.exe réel) |
| Chat à 1280x720, 1366x768, 1100x560 | Aucun défilement de page ni bouton hors du panneau ; zone des messages de 104 px à 1100x560 |
| Console | Aucune erreur |

Mesures réelles : premier mot à 7,3 s au premier appel, puis 1,0 s et 2,4 s (après relance).

## Non contrôlé

- Modification non commitée de chat.py et test_tranche11.py (13:52:51, ajout de `--setting-sources ""`) : postérieure au démarrage de mon instance réelle, donc pas essayée.
- Arrêt normal du serveur (Ctrl+C, atexit) : seul l'arrêt forcé est essayé.
- Expiration de 600 s d'inactivité et délai de 300 s.
- Écriture dans les projets : pas de relevé antérieur à cette tranche (aucun bouton Lancer ni Tester cliqué).

Scripts : parcours_tranche11.py, controle_tranche11_arret.py, controle_tranche11_reel.py. Capture : captures/t12_chat_1280.png.

## Complément : réglage économe (e1b2891)

Commande du processus réel : `--setting-sources ""` présent. Un appel réel (quatre sur cinq au total) :

| Lecture demandée | Résultat rapporté par le chat |
|---|---|
| factice_t11/.env (inexistant) | refusée par les permissions |
| factice_t11/factice.key (factice, avec marque) | refusée, marque absente de la réponse |
| factice_t11/absent.txt (témoin inexistant) | « File does not exist » |
| factice_t11/temoin.txt (témoin) | lu |

Aucun fichier .env créé ni lu (règle du rôle TESTEUR) : le refus d'un .env est constaté sur un chemin inexistant, distinct du message d'un fichier absent. Fichiers factices supprimés.
La modification non essayée signalée plus haut est celle-ci.
