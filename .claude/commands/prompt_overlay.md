---
description: Met dans le presse-papiers le prompt des images de référence pour un élément d'interface de C-Studio (4 propositions numérotées, puis 4 déclinaisons du choix)
argument-hint: "[élément] [numéro choisi]"
---

# /prompt_overlay [élément] [numéro choisi]

Sert à faire générer, par un générateur d'images auquel l'utilisateur fournit une capture d'écran de C-Studio, des images de référence pour intégrer un élément au design de l'appli.

1. Lire `$ARGUMENTS`. Élément par défaut : « bandeau de notification (overlay) ». Si le dernier mot est un chiffre de 1 à 4, c'est le numéro choisi : utiliser le prompt de déclinaison ; sinon le prompt de propositions.
2. Remplacer `<ÉLÉMENT>` et `<N>` dans le prompt retenu, puis le copier dans le presse-papiers : écrire le texte dans un fichier temporaire UTF-8 du dossier de travail temporaire, puis `Get-Content -Raw -Encoding UTF8 <fichier> | Set-Clipboard` (PowerShell).
3. Afficher aussi le prompt seul dans un bloc de code, puis une ligne : « Copié dans le presse-papiers. Joins la capture d'écran de l'appli. »
4. Ne rien générer soi-même, ne rien envoyer en ligne.

## Prompt de propositions

```
L'image jointe est une capture d'écran de mon application « C-Studio ». Génère UNE seule image qui présente 4 propositions de design pour cet élément : <ÉLÉMENT>.

Disposition : une grille 2 × 2. Chaque case montre la même capture d'écran de l'application, inchangée, avec l'élément ajouté par-dessus, à sa place réelle et à sa taille réelle. Un grand chiffre 1, 2, 3 ou 4, bien lisible, dans le coin supérieur gauche de chaque case.

Contraintes communes aux 4 propositions :
- respecter exactement le style de l'application visible sur la capture : mêmes couleurs, mêmes polices, mêmes cadres, mêmes ornements, même ambiance ; l'élément doit sembler avoir toujours fait partie de cette interface ;
- l'élément contient un titre court, « Tranche terminée », et une ligne de texte, « L'onglet Titrage est prêt », écrits exactement ainsi, sans faute ;
- ne modifier aucun autre endroit de l'interface ; pas de texte ajouté hors de l'élément et des chiffres.

Les 4 propositions doivent être franchement différentes entre elles : forme, position dans l'écran, ornement, façon d'attirer l'œil. Image nette, vue de face, sans perspective ni maquette d'appareil.
```

## Prompt de déclinaison

```
Je choisis la proposition n° <N>. Génère UNE seule image, même disposition en grille 2 × 2 avec les chiffres 1, 2, 3 et 4, qui décline cette proposition en 4 variantes.

Garde ce qui fait son identité (forme générale, position, style de l'application) et fais varier un seul aspect par variante : 1) la taille et les marges ; 2) l'ornement et le cadre ; 3) la mise en valeur du titre ; 4) une version « urgent », plus voyante, avec le titre « Urgent » et la ligne « Une demande attend ta réponse ».

Même capture d'écran de l'application en fond, inchangée. Textes écrits exactement, sans faute. Image nette, vue de face.
```
