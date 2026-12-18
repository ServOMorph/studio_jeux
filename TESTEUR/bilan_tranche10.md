# Contrôle de la tranche 10 (f5a6f9a)

Instance 4199 sans fenêtre, faux Claude et fausses commandes Lancer/Tester : ni abonnement, ni session liée, ni jeu lancé.

## Constaté conforme

- Chat par écran : brouillon texte et captures gardés par écran (y compris par projet dans Assets) ; un envoi n'occupe que son écran ; réponse rangée sur son écran.
- Pastilles : sur l'onglet de l'écran qui a une réponse non lue, gardée après rechargement, effacée à la consultation ; chat replié compris.
- « Nouvelle conversation » : vide le seul écran courant.
- Captures : collage (4 au plus), retrait, envoi sans texte, images dans le fil. Route : faux PNG 400, type autre 415, 10 Mo accepté et 10 Mo + 1 refusé (413), noms hors format 404, chemin ou nom inconnu dans un message 400, origine externe 403.
- Défauts de la tranche 9 : les résultats se posent sur l'image, plus de défilement de carte à 1280x720, 1366x768, 1920x1040 ; aucun texte sous 11 px (pages, fiche, documents, pastille, à 1280x720 et 1100x560) ; page sans défilement jusqu'à 1100x560.
- Aucune erreur de console.

## Défaut mineur

À 1100x560 (nouveau seuil, sous la plage demandée) les cartes débordent : « Lancer » passe sur deux lignes et « Voir la fiche » sort de sept cartes sur huit (`captures/t11_carte_1100.png`).

## Limite

La route des captures ne vérifie que la signature PNG : une signature suivie de n'importe quoi est acceptée (servie en `image/png`).

## Non constaté

Bouton « Capture » (ouvrirait l'outil de Windows sur l'écran principal) et retour depuis le presse-papiers ; liaison avec la session réelle ; dictée ; `run_studio.py` (lecture du code seulement : verrou et « déjà ouvert » présents, le titre de la maquette diffère de « C-Studio »).
