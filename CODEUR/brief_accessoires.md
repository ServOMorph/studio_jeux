# Brief : accessoires pour 5 skins de mascotte

Demande de l'utilisateur, mot pour mot (22/12/2026) : « l'idée du studio c'est de faire gagner des skins des robot ainsi que des accessoires ou des animations. [...] EN parralèle ajoute des accessoires au skins déjà fait avec opencode. »

## Dossier d'écriture unique
Le dossier courant (CODEUR/atelier_accessoires). N'écris rien ailleurs.

## À lire
`skins.js` : 5 skins (`robot`, `chat_roux`, `grenouille_etang`, `meduse_lune`, `dragon_bonbon`), svg en viewBox 0 0 250 230. Ne lis rien d'autre. Le svg du robot contient des groupes `m-prop` masqués : ignore-les.

## À livrer
`accessoires.js`, 6 accessoires par skin (30 au total), chacun propre au skin, placé exactement sur lui (tête, yeux, cou, main, dos), et différent des autres :
```js
window.ACCESSOIRES = {
  robot: [ { id: 'robot_haut_de_forme', nom: 'Haut-de-forme', place: 'tete', svg: `<g>...</g>` }, ... ],
  chat_roux: [ ... ], grenouille_etang: [ ... ], meduse_lune: [ ... ], dragon_bonbon: [ ... ]
};
```
- `place` : `tete`, `yeux`, `cou`, `main` ou `dos`. Au moins quatre places différentes par skin.
- `svg` : fragment dessiné dans les coordonnées du skin, contours `stroke="#011a37"`, aplats, sans `id`, `class`, `<style>`, `<script>`, texte, dégradé ni filtre. Un accessoire ne cache pas les deux yeux.
- Un accessoire `dos` doit rester visible en dépassant du corps (il est dessiné derrière).

Vérifie `node --check accessoires.js`.

## Interdits
Commit, push, installation, réseau, arrêt d'une application, écriture hors du dossier courant.

## Rapport
STATUT, FICHIERS, VERIFS, OUVERT.
