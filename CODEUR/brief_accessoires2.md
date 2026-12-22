# Brief : accessoires des 50 skins restants

Demande de l'utilisateur, mot pour mot (22/12/2026) : « ok avec opencode continue en créant les accessoires ».

## Dossier d'écriture unique
Le dossier courant (CODEUR/atelier_accessoires2). N'écris rien ailleurs. Ne lis que `skins_1.js` à `skins_5.js`.

## À lire
Cinq fichiers de 10 skins `{id, nom, svg}`, svg en viewBox 0 0 250 230.

## À livrer
`accessoires_1.js` à `accessoires_5.js` (le numéro suit celui des skins), 6 accessoires par skin, soit 60 par fichier. Traite un fichier à la fois, vérifie-le (`node --check`), puis passe au suivant, jusqu'aux cinq.

```js
Object.assign(window.ACCESSOIRES = window.ACCESSOIRES || {}, {
  chien_caramel: [ { id: 'chien_caramel_os', nom: 'Os', place: 'main', svg: `<g>...</g>` }, ... ],
  ...
});
```
- `id` d'accessoire : commence par l'id du skin, unique. `nom` en français avec accents.
- `place` : `tete`, `yeux`, `cou`, `main` ou `dos`. Au moins quatre places différentes par skin.
- Accessoires propres à chaque créature, variés d'un skin à l'autre (pas les mêmes six recolorés).
- `svg` : placé exactement sur le skin, contours `stroke="#011a37"`, aplats, sans `id`, `class`, `<style>`, `<script>`, texte, dégradé ni filtre. Un accessoire ne cache pas les deux yeux.
- Un accessoire `dos` est dessiné derrière le corps : il doit dépasser pour rester visible.

## Interdits
Commit, push, installation, réseau, arrêt d'une application, écriture hors du dossier courant.

## Rapport
STATUT, FICHIERS, VERIFS, OUVERT.
