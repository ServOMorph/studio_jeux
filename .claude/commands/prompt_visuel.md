---
description: Écrit le prompt ChatGPT pour chercher le visuel d'un élément de jeu (4 propositions numérotées sur une image, 3 niveaux de choix, puis image finale)
argument-hint: "[jeu] [élément à améliorer]"
---

# /prompt_visuel [jeu] [élément]

Écrit un prompt autonome que l'utilisateur colle dans ChatGPT pour faire évoluer le visuel d'un élément de jeu (zone, décor, personnage, objet, écran).

1. Lire `$ARGUMENTS`. Jeu ou élément absent ou ambigu (plusieurs lectures possibles) : poser une seule question, puis attendre.
2. Lire le code, les données et le document de conception du jeu qui décrivent l'élément. N'écrire dans le prompt que ce qui y figure : disposition, dimensions, couleurs, lumière, point de vue du joueur, éléments à conserver, contraintes du moteur. Aucune invention.
3. Remplacer les champs entre chevrons du modèle ci-dessous.
4. Afficher le prompt seul dans un bloc de code, puis une ligne disant s'il faut joindre une capture de l'existant.
5. Le copier aussi dans le presse-papiers (fichier temporaire UTF-8, puis `Get-Content -Raw -Encoding UTF8 <fichier> | Set-Clipboard`) et le signaler par `python outils/bureau/overlays.py demander`.
6. Ne rien générer soi-même, ne rien envoyer en ligne.

## Modèle de prompt

```
Tu es directeur artistique. Je veux améliorer le visuel de <ÉLÉMENT> d'un jeu <GENRE ET VUE>, destiné à <PUBLIC>. Univers original, aucun élément d'un jeu existant.

L'existant (à respecter) : <DESCRIPTION TIRÉE DU JEU>. Style <STYLE>, réalisable dans <MOTEUR>.

Déroulé, une image à la fois, puis tu attends ma réponse :
- Niveau 1 : une seule image contenant 4 visuels très différents (ambiance, matériaux, formes), en grille 2x2, numérotés 1 à 4. Même point de vue dans les quatre : <POINT DE VUE>.
- Je choisis un numéro.
- Niveau 2 : une seule image avec 4 déclinaisons de mon choix, pris comme référence, numérotées 1 à 4.
- Je choisis un numéro.
- Niveau 3 : une seule image avec 4 déclinaisons plus fines de ce nouveau choix (lumière, détails, couleurs), numérotées 1 à 4.
- Je choisis un numéro.
- Final : tu génères en grand, format 16:9, le visuel retenu, sans numéro ni texte.

Commence par le niveau 1.
```
