---
type: guide
description: Sous-onglet Vidéos de C-Studio : liste des clips MP4 de outils/promo/sortie, date, durée et lecteur intégré
tags: appli-studio, videos, utilisation
maj: 2026-12-19
---

# Sous-onglet Vidéos

Décrit `outils/studio/videos.py` et `outils/studio/web/videos.js`.

Le sous-onglet **Vidéos** (groupe Création) liste les fichiers `.mp4` du dossier `outils/promo/sortie` à la racine du projet et les lit dans le navigateur. Il ne copie, ne supprime et ne fabrique aucun fichier.

## Ce que l'on voit

- En tête de page, un lien **Actualiser** relit le dossier.
- À gauche, le bloc **Clips** présente une ligne par vidéo, la plus récente en haut. Chaque ligne indique le nom du fichier, sa date de modification (format `AAAA-MM-JJ HH:MM`, issue de l'horodatage du fichier) et sa durée (`N min SS s`). Une durée absente ou nulle est affichée « durée inconnue ».
- À droite, un lecteur vidéo HTML5 avec ses contrôles (lecture, son, plein écran). Le premier clip de la liste est chargé automatiquement quand la page s'ouvre ; le lecteur reste masqué s'il n'y a aucune vidéo.
- Cliquer une autre ligne sélectionne ce clip et remplace la source du lecteur. L'adresse inclut la date et la taille du fichier pour qu'un clip régénéré sous le même nom soit relu.

## Tri et formats

- Seuls les fichiers réguliers portant l'extension `.mp4` (casse indifférente) sont retenus.
- Le tri se fait par date de modification décroissante, puis par nom décroissant en cas d'égalité.
- La durée est lue directement dans l'en-tête MP4 (`moov` puis `mvhd`) ; si elle n'est pas lisible, la ligne reste affichée avec « durée inconnue ».
- Le serveur ne sert que les noms présents dans la liste du dossier et répond aux lectures par plages (utile au déplacement dans la vidéo). Le type servi est `video/mp4`.

## Pas à pas

1. Ouvrir le sous-onglet Vidéos : la liste se charge et le clip le plus récent est prêt dans le lecteur.
2. Cliquer la ligne d'un autre clip pour le lire.
3. Après avoir ajouté ou régénéré un fichier dans `outils/promo/sortie`, cliquer **Actualiser**.
4. Utiliser les contrôles du lecteur pour lire, mettre en pause, régler le son ou passer en plein écran.

## Limites connues

- Uniquement le dossier `outils/promo/sortie` et uniquement le format `.mp4` : aucun autre dossier n'est parcouru.
- Aucune commande du sous-onglet ne modifie les fichiers (pas d'import, de renommage ni de suppression).
- Si le dossier est vide, la page affiche « Aucune vidéo ». Si la liste ne peut pas être lue, un message d'erreur s'affiche : « Liste des vidéos illisible : … ».
- La lecture dépend du codec MP4 pris en charge par le navigateur Edge ou Chrome utilisé pour l'application.
- Tant qu'on reste sur le sous-onglet, un nouveau rendu de l'interface ne reconstruit pas la page et ne relance pas la lecture. Quitter le sous-onglet puis y revenir recrée la page et resélectionne le clip le plus récent.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/videos.py`, `outils/studio/web/videos.js`, `outils/studio/serveur.py`.
