# Brief : une animation propre à chaque mascotte

Demande de l'utilisateur, mot pour mot (22/12/2026) : « je veux qu'ils est tous des animations différentes traite avec opencode go ».
Demande précédente, toujours valable : au repos, la mascotte ne saute pas, elle reste à plat.

## Dossier d'écriture unique
Le dossier courant (CODEUR/atelier_mascottes_anim). N'écris rien ailleurs. Ne lis rien d'autre que `mascottes.js`.

## À lire
`mascottes.js` : 54 mascottes `{id, nom, svg}`. Chaque svg contient m-ambiance > m-reaction > m-jambes, m-yeux (m-pupille), m-bras-g, m-bras-d, bouche, et ses éléments propres (queue, oreilles, antennes, tentacules, flammes, feuilles...).

## À livrer
1. `mascottes_anim.css` : pour chacune des 54 mascottes, au moins deux animations en boucle au repos, propres à elle, en rapport avec ce qu'elle est (la grenouille gonfle sa gorge, la méduse ondule ses tentacules, l'abeille bat des ailes, la flamme vacille...).
2. `mascottes.js` : tu peux seulement AJOUTER des classes `m-x-...` sur des éléments des svg (ou les grouper dans un `<g class="m-x-...">`) pour les animer. Aucun dessin modifié, aucun id ni nom changé.

## Règles CSS
- Chaque sélecteur commence par `.mascotte[data-etat="eveil"]:not(.m-off) .m-svg[data-mascotte="<id>"] `.
- Une animation par `@keyframes m-a-<id>-<partie>`. Deux mascottes n'ont jamais le même contenu de keyframes avec la même durée.
- Pieds au sol : n'anime jamais `.m-jambes`, `.m-jambe*`, `.m-pied*`, `.m-ombre`, `.m-reaction`. Sur `.m-ambiance`, aucune translation ni rotation (seul un `scale` léger, origine en bas, est permis).
- Anime uniquement `transform` et `opacity`. Pour un élément, utilise `transform-box:fill-box` et un `transform-origin` juste. Un élément qui a déjà un attribut `transform` doit être enveloppé dans un `<g>` pour être animé.
- Mouvements discrets, durées de 1 à 6 s, sans clignotement rapide. Pas de `!important`, d'`url(`, d'`@import`.

Écris le CSS par paquets de 9 mascottes et avance jusqu'aux 54. Vérifie `node --check mascottes.js`.

## Interdits
Commit, push, installation, réseau, arrêt d'une application, écriture hors du dossier courant.

## Rapport
STATUT, FICHIERS, VERIFS, OUVERT.
