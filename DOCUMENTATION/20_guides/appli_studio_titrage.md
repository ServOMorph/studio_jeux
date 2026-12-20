---
type: guide
description: Sous-onglet Titrage de C-Studio : répertoire de polices générées, validation, invalidation, détail des titres et demandes à DESIGN
tags: appli-studio, titrage, polices, utilisation
maj: 2026-12-20
---

# Sous-onglet Titrage

Décrit `outils/studio/titrages.py` et `outils/studio/web/titrage.js`.

Le sous-onglet **Titrage** (groupe Création) présente un répertoire de polices de titrage (images PNG générées en dehors de C-Studio), permet de valider ou d'invalider chaque police et d'envoyer des demandes à DESIGN : nouveau titre, modification d'une police, nouvelle police ou régénération. Il lit `DESIGN/appli_studio/titrages.json` et les images `DESIGN/appli_studio/maquette/img/titrage/<numero>/<cle>.png`.

## Écran d'accueil

La page Titrage affiche trois blocs :

- **À valider (N)** : bloc dépliable, ouvert quand au moins une police attend une décision. Chaque carte montre le nom de la police, sa direction artistique, jusqu'à trois images d'exemple (avec le texte du titre en infobulle), le nombre de titres et l'état, puis les boutons **Valider** et **Invalider**. Au-delà de trois exemples, un texte indique « + N autres titres ».
- **Répertoire** : les polices déjà validées, en cartes cliquables. Une carte montre le nom, la direction tronquée, une image d'exemple (ou « (image manquante) », ou « Aucun titre ») et le nombre de titres.
- **Demandes** : la liste des demandes enregistrées, avec leur type, leur état (`a_faire` « à faire », `fait`, `abandonne` « abandonné »), leur date et un résumé.

Une pastille rouge sur le bouton du sous-onglet Titrage indique le nombre de polices à valider. Le sous-onglet est relu toutes les 30 secondes quand il est affiché ; sinon seule la pastille est actualisée.

## Valider ou invalider

1. Dans **À valider**, cliquer **Valider** : la police passe à l'état `validee` et rejoint le **Répertoire**. Le message « Police validée. » s'affiche.
2. Cliquer **Invalider** ouvre une confirmation dans la carte : « Confirmer l'invalidation de « … » ? Elle disparaîtra de l'onglet et une régénération sera demandée à DESIGN. »
3. Saisir éventuellement un motif (300 caractères au plus), puis cliquer **Confirmer l'invalidation** (ou **Annuler** pour revenir en arrière).
4. À la confirmation, la police passe à l'état `invalidee`, disparaît des listes et ses images ne sont plus servies par le serveur. Une demande de type `regenerer_police` est créée pour DESIGN avec le nom, la direction et le motif ; si une demande identique est déjà en attente, elle n'est pas dupliquée.

Les deux changements sont enregistrés dans `donnees/titrages_etats.json`. Quand la demande de régénération est marquée `fait`, le serveur remet la police à l'état `a_valider`.

## Détail d'une police validée

Depuis le **Répertoire**, un clic sur une carte ouvre le détail de la police : bouton **← Toutes les polices**, nom, direction, trois actions et une grille des titres.

- **Grille des titres** : une vignette par titre (image ou mention « (image manquante) ») et son texte. Un clic sur une vignette ouvre ou referme son panneau : texte du titre, image agrandie avec le fond courant, prompt affiché en bloc de code, bouton **Copier le prompt** (copie dans le presse-papiers et affiche « Prompt copié. », ou demande de sélection manuelle si la copie échoue) et **Fermer**.
- **Fond clair / Fond sombre** : bascule le fond des aperçus (damier clair ou bleu sombre).
- **Écrire un nouveau titre avec cette police** : demande un texte de 60 caractères au plus, puis **Envoyer la demande**. Le serveur crée une demande `nouveau_titre` pour cette police.
- **Modifier cette police** : demande une nouvelle direction artistique (600 caractères au plus), puis crée une demande `modifier_police`.
- **Créer une police à partir de celle-ci** : demande un nom (120 caractères au plus, prérempli « Copie de … ») et une direction artistique (600 caractères au plus), puis crée une demande `nouvelle_police`.
- Après envoi, le message « Demande envoyée à DESIGN » s'affiche et la liste **Demandes** est relue. Le formulaire est refermé.

## Limites connues

- Le sous-onglet ne génère ni les images ni les polices : il affiche les fichiers de `DESIGN/appli_studio/titrages.json` et les demandes sont destinées à l'agent qui les traite.
- État de la source au 2026-12-20 : quatre polices (Enluminure, Pinceau d'aventure, Astrolabe, Enseigne sculptée), chacune avec 12 titres (5 en-têtes et 7 fiches de jeu). Le fichier est versionné par DESIGN, pas par ce guide.
- Le sous-onglet ne possède pas de commande pour changer l'état d'une demande (`a_faire`, `fait`, `abandonne`) : le serveur expose cette opération, utilisée hors de l'interface.
- Le détail n'est accessible que par les cartes du Répertoire, donc seulement pour une police validée.
- Si la source est absente, le message serveur est « Source des titrages introuvable. » ; s'il est illisible ou invalide, « Source des titrages illisible. » ou « Source des titrages invalide. ». Si le serveur ne répond pas, la page affiche « Le serveur du studio ne répond pas. ».
- Une police sans image présente affiche l'image manquante au lieu de l'aperçu, sans empêcher la validation.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/titrages.py`, `outils/studio/web/titrage.js`, `outils/studio/serveur.py`, `DESIGN/appli_studio/titrages.json`.
