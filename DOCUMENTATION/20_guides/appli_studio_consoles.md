---
type: guide
description: Sous-onglet Consoles de C-Studio : parcours de dépannage guidés, états des étapes, schémas et notes
tags: appli-studio, consoles, utilisation
maj: 2026-12-19
---

# Sous-onglet Consoles

Décrit `outils/studio/consoles.py`, `outils/studio/web/consoles.js` et `outils/studio/donnees/consoles.json`.

Le sous-onglet Consoles (groupe Jeux) sert à dérouler pas à pas un parcours de connexion ou de réglage pour une console. Le contenu vient du fichier `donnees/consoles.json` : l'interface l'affiche et enregistre le résultat de chaque étape, elle ne crée ni console ni parcours à la souris.

## Ce que l'on voit

- En haut, le lien **Actualiser**, qui relit la liste.
- À gauche, **Vos consoles** : un bouton par console, avec son nom et son champ `etat` affiché tel quel (par exemple `a_configurer`, ou « à configurer » s'il manque). La console choisie est marquée.
- À droite, **Parcours en cours** : le titre du parcours, l'objectif s'il est renseigné, puis une barre de progression numérotée. Chaque numéro est coloré selon le résultat de l'étape (`a_faire` « à faire », `ok` « validée », `bloque` « bloquée ») et l'étape courante est marquée.
- Sous la barre : « Étape N sur M », puis la carte de l'étape avec son titre, sa consigne, un schéma SVG si l'étape en fournit un, un champ **Note courte (500 caractères au plus)** et trois boutons : **Ça marche**, **Ça bloque**, **Étape précédente** (grisé sur la première étape).
- Un schéma est dessiné sur une grille de 12 colonnes et 6 lignes : des boîtes rectangulaires et des flèches orientées, avec un texte éventuel sur chaque flèche.

## Pas à pas

1. Ouvrir le sous-onglet Consoles : la première console est sélectionnée, avec son premier parcours et la première étape dont le résultat est `a_faire` (ou la dernière étape si toutes sont déjà traitées).
2. Cliquer une autre console dans **Vos consoles** : le sous-onglet reprend son premier parcours et la première étape à faire.
3. Cliquer un numéro de la barre de progression, ou **Étape précédente**, pour consulter une autre étape. Chaque étape recharge la note déjà enregistrée pour elle.
4. Saisir une note si besoin, puis cliquer **Ça marche** ou **Ça bloque**. Le résultat et la note sont envoyés au serveur et écrits dans `donnees/consoles.json`.
5. Après **Ça marche**, le sous-onglet affiche « Étape validée. » et passe à l'étape suivante encore `a_faire` après l'étape courante, s'il y en a une. Après **Ça bloque**, il affiche « Étape bloquée : l'agent la verra. » et reste sur l'étape.

## Données et limites

- Résultats admis : `a_faire`, `ok`, `bloque`. Les identifiants de console, parcours et étape sont contrôlés par le serveur (lettres, chiffres, tirets et soulignés).
- Un parcours contient de 1 à 64 étapes ; une étape a un titre (120 caractères au plus), une consigne (2 000 au plus) et une note (500 au plus). Un schéma accepte 32 boîtes et 32 flèches au plus ; chaque boîte est placée par `x` de 0 à 11 et `y` de 0 à 5, et chaque flèche doit relier deux boîtes existantes. Le texte des boîtes et des flèches est limité à 120 caractères.
- Le sous-onglet n'offre aucun formulaire de création de console, ni d'édition d'état de console ou de parcours. Le dépôt d'un parcours passe par le serveur (`POST /api/consoles/parcours`) ou par le fichier ; un parcours de même identifiant est remplacé.
- Si `consoles.json` manque ou est illisible, le serveur reprend un exemple par défaut (PlayStation 3, parcours « Jouer à deux aux zombies »). Les entrées invalides sont ignorées à la lecture.
- Une console sans parcours affiche « Aucun parcours pour cette console. ». Une erreur de serveur affiche « Le serveur du studio ne répond pas. », « Consoles indisponibles. » ou « Parcours indisponible. ».

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/consoles.py`, `outils/studio/web/consoles.js`, `outils/studio/serveur.py`, `outils/studio/donnees/consoles.json`.
