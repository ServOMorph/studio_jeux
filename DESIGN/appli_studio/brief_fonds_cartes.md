Tu es un exécutant délégué du projet studio_jeux. Réponds en français. Lis d'abord `_codex/PREAMBULE.md`
et respecte-le (la génération d'images est ici explicitement demandée par l'utilisateur).

# Brief : varier les fonds des cartes de jeux

## Entrées
- Image jointe = `DESIGN/appli_studio/maquette/img/cadre-fiche.png` (1000x667, fond actuel, identique sur les 7 cartes).
  L'utilisateur trouve son style parfait mais veut que les cartes ne soient pas toutes les mêmes.

## Périmètre d'écriture
Uniquement de NOUVEAUX fichiers `DESIGN/appli_studio/maquette/img/cadre-fiche-2.png` à `cadre-fiche-7.png`.
Ne modifie, ne renomme et ne supprime aucun autre fichier.

## Travail
1. Génère avec ton outil de génération d'images 6 variantes, l'image jointe servant de modèle : même style peint,
   mêmes dimensions 1000x667, parchemin clair au centre (texte sombre lisible), bord compris dans les 80 px
   extérieurs (découpe en 9 tranches de 80 px), aucun texte.
2. Variantes nettement distinguables à petite taille : teintes différentes (miel, ivoire, ocre rosé, sable verdi...),
   bords différemment déchirés, taches, plis, coin corné, brûlure légère, ornements de coin différents.
3. Hors du parchemin : même traitement que l'original (vérifie son canal alpha et ses pixels de bord).
4. Vérifie chaque fichier (dimensions, mode, relecture visuelle). Si la génération d'images est indisponible,
   arrête-toi et signale-le ; pas de dessin en code.

## Rapport final (10 lignes maximum)
STATUT, FICHIERS, VERIFS, OUVERT.
