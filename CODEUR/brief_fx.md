# Brief : effets visuels (FX) au clic sur la mascotte

Demande de l'utilisateur, mot pour mot (22/12/2026) : « des fx au clic sur le robot, à gagner avec des points ».

Ta part : uniquement les effets. L'achat et le branchement sont faits par une autre session.

## Dossier d'écriture unique
Le dossier courant (CODEUR/atelier_fx). N'écris rien ailleurs, ne lis rien d'autre.

## À livrer
1. `fx.js` : 12 effets vraiment différents (étincelles, confettis, onde de choc, cœurs, bulles, étoiles, foudre, fumée, feux d'artifice, notes de musique, neige, feuilles, ou mieux).
```js
window.FX = [ { id: 'etincelles', nom: 'Étincelles', jouer(x, y) { ... } }, ... ];
```
`x`, `y` : point du clic en coordonnées de fenêtre. `jouer` crée ses éléments (DOM ou SVG, sans image, sans bibliothèque, sans emoji) et les retire seul en moins de 2 s.
2. `fx.css` : les styles et keyframes, classes et keyframes préfixées `fx-`.
3. `essai.html` : une page avec un bouton par effet, pour les voir.

## Contraintes
- Éléments en `position:fixed`, `pointer-events:none`, `z-index:65` : aucun clic bloqué, aucun défilement créé, même près d'un bord.
- Couleurs lisibles sur fond bleu nuit et parchemin : #f8b521, #fadba4, #fff3d6, contours #011a37, plus les vives nécessaires.
- Au plus 60 éléments par effet. Rien ne s'accumule en cliquant vite.
- Si `matchMedia('(prefers-reduced-motion: reduce)').matches`, `jouer` ne fait rien.
- Pas de `innerHTML` avec des valeurs externes, pas d'`eval`, pas de requête.
- `node --check fx.js`.

## Interdits
Commit, push, installation, réseau, arrêt d'une application, écriture hors du dossier courant.

## Rapport
STATUT, FICHIERS, VERIFS, OUVERT.

## Méthode obligatoire (un premier essai a échoué par dépassement de sortie)
Ne conçois pas tout en une fois. Écris immédiatement un `fx.js` avec le socle et un seul effet, puis ajoute les effets un par un, une modification courte à la fois (moins de 150 lignes). Pareil pour `fx.css`. Raisonne très brièvement.
