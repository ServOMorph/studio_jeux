# Brief : 54 nouvelles mascottes de C-Studio

Demande de l'utilisateur, mot pour mot (22/12/2026) : « lance un agent opencode qui va crée 54 autres mascottes comme le robot mais complètement différente, on pourra la choisir en cliquant sur le robot, il faut faire un menu qui s'affiche quand on clique sur le robot ».

Ta part : uniquement les 54 dessins. Le menu est fait par une autre session.

## À lire
`reference.svg` (dossier courant) : le robot actuel. Ne lis rien d'autre.

## Dossier d'écriture unique
Le dossier courant (CODEUR/atelier_mascottes). N'écris rien ailleurs.

## À livrer
Six fichiers `mascottes_1.js` à `mascottes_6.js`, 9 mascottes chacun. Écris un fichier, vérifie-le (`node --check`), puis passe au suivant.

Format exact :
```js
(window.MASCOTTES = window.MASCOTTES || []).push(
  { id: 'chat_roux', nom: 'Chat roux', svg: `<ellipse class="m-ombre" cx="125" cy="218" rx="60" ry="7"/><g class="m-ambiance"><g class="m-reaction">...</g></g>` },
  ...
);
```
`svg` = contenu intérieur d'un `<svg viewBox="0 0 250 230">` (sans la balise `<svg>`).

## Règles de dessin
- Créatures originales, aucune reprise d'un personnage existant (film, jeu, marque). Pas de texte, pas d'emoji.
- 54 silhouettes et palettes vraiment différentes : animaux, monstres, plantes, objets vivants, créatures marines, êtres célestes, nourriture, créatures mythologiques génériques. Pas 54 variantes d'un même corps recoloré.
- Même qualité que la référence : contours épais (`stroke="#011a37"`), aplats, couleurs vives lisibles sur fond bleu nuit, 10 à 25 éléments par mascotte.
- Structure obligatoire, à l'intérieur de `m-reaction` :
  - `<g class="m-jambes">` : deux membres avec les classes `m-jambe m-jambe-g` / `m-jambe m-jambe-d` et deux pieds `m-pied m-pied-g` / `m-pied m-pied-d`, le bas des pieds à y=211 environ (une créature sans jambes a deux petits pieds, nageoires ou appuis) ;
  - `<g class="m-yeux">` centré vers (125,94), chaque pupille dans un `<g class="m-pupille">` ;
  - `<g class="m-bras m-bras-g">` et `<g class="m-bras m-bras-d">` (bras, ailes, tentacules...), attachés vers (54,108) et (196,108) ;
  - une bouche `<path class="m-b-sourire" .../>`.
- N'utilise pas d'attribut `id` dans le SVG, ni `<style>`, `<script>`, dégradés ou filtres.
- `id` de mascotte unique, en minuscules et `_` ; `nom` en français, court, avec accents.

## Interdits
Commit, push, installation, réseau, arrêt d'une application, écriture hors du dossier courant.

## Rapport
STATUT, FICHIERS, VERIFS (nombre de mascottes par fichier, `node --check`), OUVERT.
