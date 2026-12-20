Tu es un exécutant délégué du projet studio_jeux. Réponds en français. Lis d'abord `_codex/PREAMBULE.md`
et respecte-le (la génération d'images est ici explicitement demandée par l'utilisateur).

# Brief : rapprocher la maquette de la référence au moyen d'images générées

## Entrées
- Image jointe = `DESIGN/appli_studio/ref_visuelle.png` (référence à égaler).
- `DESIGN/appli_studio/charte.md` (liste « Éléments à produire »).
- `DESIGN/appli_studio/maquette/index.html` (maquette à habiller).

## Périmètre d'écriture
Uniquement `DESIGN/appli_studio/maquette/`.

## Travail
1. Génère avec ton outil de génération d'images, en donnant la référence comme modèle de style, chaque élément
   séparément, sans aucun texte dans l'image : fond bleu nuit peint ; cadre de fiche en parchemin ; cadre de barre
   latérale ; bouton doré ; aplat de pinceau de l'onglet actif ; logo croissant et étoile ; 4 icônes (manette,
   crayon, fiole, fusée) plus une 5e cohérente (équipe) ; pastilles de progression ; illustration forêt avec arche ;
   illustration ruines et montagnes ; feuillages des coins inférieurs.
2. Détourage : fond transparent réel (ou fond uni de couleur clé puis suppression avec Python/PIL). Vérifie le canal
   alpha. Range les PNG dans `maquette/img/` avec des noms explicites, redimensionnés à une taille raisonnable.
3. Intègre-les dans `index.html` (border-image en 9 tranches pour les cadres, pour éviter toute déformation).
   Le texte reste du texte HTML.
4. Conserve le comportement existant : navigation, Lancer/Tester et encart Résultat, retours, chat, mention
   « Maquette — données fictives », et les 7 projets visibles sans défilement en 1920x1080.
5. Compare le rendu à la référence (capture si possible) et corrige les écarts.

Si la génération d'images est indisponible, ne la remplace pas par des dessins en code : arrête-toi et signale-le.

## Rapport final (15 lignes maximum)
STATUT, FICHIERS, VERIFS, OUVERT.
