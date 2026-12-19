---
type: guide
description: Chat latéral de C-Studio : conversation par écran, Claude rapide, session Claude Code, bouton Urgent, captures, voix et limites
tags: appli-studio, chat, urgent, utilisation
maj: 2026-12-19
---

# Chat et bouton Urgent

Décrit `outils/studio/chat.py`, `outils/studio/web/chat.js`, `outils/studio/permanent.py`, `outils/studio/demandes.py`, `outils/studio/contexte.py` et les routes `/api/chat*` de `outils/studio/serveur.py`.

Le panneau de chat est à droite de tous les sous-onglets de C-Studio. Il se replie par le bouton **Chat**. Il existe une conversation par écran affiché : l'en-tête « Écran : … » indique l'écran courant et seuls ses messages apparaissent. Les brouillons et les captures jointes restent rattachés à leur écran.

## Envoyer, session, Urgent

Sous le champ de message se trouvent quatre boutons :

- **Envoyer** (ou la touche Entrée ; Maj+Entrée passe à la ligne) : envoie le message au Claude rapide. Le bouton est grisé tant qu'une réponse est en cours sur cet écran ou qu'un envoi est en cours. Le serveur refuse aussi une seconde demande sur un écran occupé (« Une réponse est déjà en cours. »).
- **Demander à la session** : envoie directement à la session Claude Code qui écoute le chat. Le bouton est grisé si la session n'écoute pas (texte « La session Claude Code n'écoute pas. ») ; l'infobulle reprend l'explication. La réponse est libellée « Claude (session) ».
- **Urgent** (infobulle « Remise immédiate à la session ») : envoie la demande en priorité à la session, **sans passer par le Claude rapide**, et reste disponible même si une réponse est en cours sur l'écran. Il n'est grisé que pendant l'envoi HTTP.
- **Capture** : décrit plus bas.

La session est considérée à l'écoute quand elle a consulté ses demandes récemment (60 secondes, ou 15 minutes si une réponse de session est en cours). Le bouton **Urgent** fonctionne aussi quand elle n'écoute pas : la demande est conservée et signalée « La session n'écoute pas : demande gardée, elle lui sera remise à son retour ». Le serveur inscrit la demande dans `donnees/demandes.json` avec `priorite: "urgent"`, `origine: "bouton"` et `rangee: false`, puis ajoute le message utilisateur et une réponse d'état `transmise` portant le texte de relais. La session récupère ces demandes par `/api/chat/attente` et répond par `/api/chat/<id>/reponse`.

**Nouvelle conversation** vide l'écran courant, archive ses messages dans `donnees/chat_archives/` s'il y en a, oublie la session de cet écran et ferme le processus Claude qui lui était associé. La commande est refusée si une réponse est en cours sur cet écran.

## Claude rapide

Le Claude rapide est un processus Claude gardé ouvert par conversation, relancé avec sa session tant qu'elle existe, arrêté après 10 minutes sans message ; trois conversations au plus restent vivantes. Le modèle est lu dans `outils/studio/chat_config.json` (`haiku` par défaut). Les outils sont **Read**, **Glob** et **Grep** seulement : le Claude rapide lit les fichiers du studio et ne modifie, ne crée, ne lance et n'enregistre rien. Certains chemins sensibles lui sont refusés (notamment les fichiers `.env`, clés et jetons).

Chaque message est précédé d'un bloc court (1 500 caractères au plus) décrivant l'écran affiché : projet et sa fiche pour un écran de projet, détail de tranche ou vue d'ensemble pour l'Orchestrateur, liste des jeux pour les pages Jeux et Tests. La réponse s'affiche progressivement, sa durée apparaît en dessous ; un dépassement du délai de 300 secondes produit « Pas de réponse dans le délai imparti. ».

La réponse peut être routée par deux marqueurs, invisibles dans l'affichage :

- `[RD]` : la demande est ajoutée à la file R&D (`donnees/rd.json`), avec priorité urgente si le message contient « urgent » ; le statut affiché est « Ajouté à la file R&D » ou « Urgent : ajouté à la file R&D ».
- `[RELAIS]` : la demande est ajoutée à `donnees/demandes.json`. Si le message contient « urgent » (formes fléchies), elle part en priorité urgente vers la session (« Urgent : transmis à la session », ou le texte d'absence de session). Sinon elle est rangée dans la section « Boîte d'entrée » de `roadmap_dynamique.md` (« Rangé dans la roadmap ») ; si cette section manque, elle reste en file (« Boîte d'entrée de la roadmap introuvable : demande gardée en file »).

## Captures et voix

- **Capture** ouvre la sélection de zone de Windows ; au retour du focus sur la fenêtre, l'image PNG du presse-papiers est jointe si elle a changé. Ctrl+V dans le champ joint aussi une image du presse-papiers.
- Quatre captures au plus par message ; un message avec capture seule est accepté. Les images sont stockées sous `donnees/captures/<uuid>.png`, en PNG, 10 Mo au plus. Une erreur de lecture du presse-papiers invite à coller avec Ctrl+V.
- Le bouton **Micro** (dans la barre du chat) dicte un message : après transcription, le texte est ajouté au champ puis envoyé. La case **Lire les réponses** fait lire la réponse suivante à voix haute. Les détails et la marche à suivre en cas de portail arrêté sont dans [Utiliser l'application](appli_studio_utilisation.md).

## Pastilles et limites connues

- Une réponse non lue sur un autre écran pose une pastille sur le bouton du sous-onglet concerné et sur le bouton de son groupe dans le menu de gauche ; elle s'efface à l'ouverture de l'écran consulté.
- Les messages sont transmis au service en ligne de l'abonnement : ne jamais y mettre de secret ni de donnée personnelle.
- Le Claude rapide est en lecture seule ; toute modification ou tout travail à confier passe par les marqueurs `[RD]`/`[RELAIS]`, le bouton **Demander à la session** ou le bouton **Urgent**.
- Si le studio s'arrête pendant une réponse, les messages restés en cours deviennent « Réponse interrompue par l'arrêt du studio. » au redémarrage.
- Une demande urgente non répondue reste dans `donnees/demandes.json` tant que la session ne l'a pas traitée ; aucune purge automatique n'est faite par l'interface.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Sous-onglet Agent R&D](appli_studio_rd.md)
- [Sous-onglet Orchestrateur](appli_studio_orchestrateur.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/chat.py`, `outils/studio/web/chat.js`, `outils/studio/permanent.py`, `outils/studio/demandes.py`, `outils/studio/contexte.py`, `outils/studio/serveur.py`.
