# Mascotte, troisième tour : des accessoires lisibles

Modifier UNIQUEMENT `DESIGN/appli_studio/maquette/mascotte.js` et `mascotte.css`. Lire
`DESIGN/appli_studio/brief_mascotte.md` et `brief_mascotte_tour2.md` (exigences toujours valables).
Ne change pas ce qui fonctionne (on/off, gags, bulles, clics).

Constats du contrôle visuel 1920x1080 (robot affiché à environ 180 px) :
- Jeux : la manette et les mains se confondent avec l'écran du visage ; on ne voit pas de manette.
- Tests : blouse réduite à deux traits, fiole presque invisible sur le corps.
- Paramètres : la clé à molette n'est pas identifiable, l'accessoire est minuscule.
- Publication : casque peu lisible, pas de fusée ni de fumée visibles au repos.
- Jambes absentes : seuls deux ovales flottent sous le corps.

Règles : chaque accessoire principal dépasse de la silhouette du corps (devant sous le menton ou sur les côtés),
mesure au moins 55 unités SVG, a un contour bleu nuit épais et une couleur qui contraste avec le corps crème
ET le fond bleu nuit. Manette large tenue sous le menton ; grosse fiole à mousse tenue à bout de bras sur le
côté ; grande clé à molette tenue en diagonale dépassant au-dessus de l'épaule ; petite fusée au côté avec
flamme et fumée ; blouse blanche couvrant le bas du corps avec col et poche. Vraies jambes reliant le corps aux
pieds. Élargis le viewBox si nécessaire sans agrandir le robot au-delà de 190 px.
Vérifier avec `node --check`. Pas d'emojis dans le code ni de commentaires décoratifs.
