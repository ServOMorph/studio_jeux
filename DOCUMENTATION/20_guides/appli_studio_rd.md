---
type: guide
description: Sous-onglet Agent R&D de C-Studio : file de demandes ordonnée et chat direct avec la zone RECHERCHE
tags: appli-studio, rd, recherche, utilisation
maj: 2026-12-19
---

# Sous-onglet Agent R&D

Décrit `outils/studio/rd.py` et `outils/studio/web/rd.js`.

Le sous-onglet **R&D** (groupe Agents), dont la page s'intitule **Agent R&D**, réunit deux choses : la file de demandes de recherche enregistrée dans `donnees/rd.json` et un chat direct avec l'agent de la zone `RECHERCHE`. Il est indépendant du chat latéral des autres sous-onglets.

## File R&D

La section **File R&D** affiche les entrées de `donnees/rd.json`. Chaque entrée montre :

- une pastille **urgent** ou **normale** selon la priorité ;
- l'état traduit (`a_faire` « à faire », `en_cours` « en cours », `en_attente` « en attente », `termine`/`terminee` « terminé(e) », `fait`/`faite`, `fini(e)`, `livre(e)`, `ok`, `done` « terminé », ainsi que les états personnalisés avec les soulignés remplacés par des espaces) ;
- la date de création, le texte de la demande ;
- « Échéance : … » si une échéance est présente, sinon « Sans échéance » ;
- « · Dépend de : … » si l'entrée déclare des dépendances.

L'ordre d'affichage est calculé par le serveur : les urgents d'abord, puis une échéance valide avant une échéance absente (la plus ancienne d'abord), puis les entrées dont toutes les dépendances sont terminées avant les autres, puis l'ancienneté (date croissante). Une échéance non lisible est traitée comme absente ; une dépendance inconnue n'est pas satisfaite. Une entrée dont l'état est `termine`, `terminee`, `fait`, `faite`, `fini`, `finie`, `livre`, `livree`, `resolu`, `resolue`, `ok` ou `done` compte comme terminée pour les dépendances.

Le lien **Actualiser** relit la file, les messages et l'état d'écoute. Quand la page R&D est visible, ces trois lectures sont aussi refaites toutes les 2 secondes.

## Chat direct

- Sous le titre **Chat direct**, une ligne d'état indique soit « L'agent R&D écoute. », soit « L'agent R&D n'écoute pas : les messages sont gardés. ».
- Les messages de l'historique `donnees/chat_recherche.json` s'affichent dans l'ordre : les vôtres avec « Vous : », les réponses avec « Agent R&D : ». Les captures jointes à un message utilisateur sont affichées en vignettes cliquables ; un texte de relais éventuel apparaît en note ; le texte est rendu en Markdown.
- Une réponse en attente sans texte affiche « En attente de l'agent R&D... ». Une réponse terminée n'affiche plus cette attente.
- Le champ **Votre message à l'agent R&D** accepte 8 000 caractères. **Envoyer** transmet le message ; un message vide n'est pas envoyé.
- Le serveur ajoute votre message et une réponse marquée en cours, puis répond « Transmis à l'agent R&D » si l'agent écoute, sinon « L'agent R&D n'écoute pas : message gardé, il lui sera remis à son retour ». Le texte affiché dans la zone d'information reprend ce statut.
- L'agent R&D est considéré comme à l'écoute quand il a consulté sa file récemment : moins de 60 secondes depuis sa dernière consultation, ou moins de 15 minutes si une de ses réponses est en cours. Une session absente retrouve les messages non répondus à sa prochaine consultation.

## Ce que le sous-onglet ne fait pas

- Aucun bouton ne permet d'ajouter, de modifier, de classer ni de changer l'état d'une entrée de la file R&D. Ces opérations passent par le serveur ou le fichier ; l'interface se contente de lire la file triée.
- Aucun bouton de capture n'est présent dans cette page, même si le serveur accepte des captures pour le chat R&D envoyées par d'autres moyens. Le formulaire envoie le texte seul.
- La page n'efface ni les messages ni l'historique : une conversation R&D se poursuit dans le journal `chat_recherche.json`.
- En cas de serveur injoignable, les zones affichent « File R&D indisponible. », « Chat indisponible. » ou « Le serveur du studio ne répond pas. ». Une file vide affiche « File vide. » et un historique vide « Aucun message. ».

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Chat et bouton Urgent](appli_studio_chat_urgent.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/rd.py`, `outils/studio/web/rd.js`, `outils/studio/serveur.py`, `outils/studio/donnees/rd.json`.
