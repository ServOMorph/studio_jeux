# Vue Monde de l'Orchestrateur : direction artistique « jeu vidéo », plus lisible et plus intuitive

Demande de l'utilisateur : « le visuel est pas assez gaming, améliore pour que ça soit plus lisible, plus
intuitif en mode gaming ».

Modifier UNIQUEMENT `DESIGN/appli_studio/atelier_monde/studio/web/monde.js` et `.../web/monde.css`
(copie de l'application ; ne touche jamais `outils/`).

## Intouchable
- Le cadrage à l'arrivée : `recentrer()`, `disposer()`, `TUILE`, `ECART`, `ZOOM_MIN`, `ZOOM_MAX`, la variable
  `cadrer` et sa logique restent au caractère près. Toute l'équipe doit rester visible à l'ouverture.
- Les noms de classes, `data-panneau`, `data-monde`, `data-repere`, identifiants et blocs `.monde`,
  `.monde-barre`, `.monde-plan`, `.monde-cote`. Les interactions (glisser, zoom, clic, clavier, manette, formulaire).

## Direction visuelle
Base charte C-Studio : bleu nuit, or, crème. Ambiance écran de jeu de stratégie (HUD), sans surcharge.
1. Fond : sol en grille en perspective discrète, étoiles, vignettage.
2. Carte d'agent : panneau sombre aux coins coupés, bordure épaisse lumineuse selon l'ÉTAT (vert pulsant =
   en action, ambre fixe = en attente, gris en tirets = inconnu, bleu clair = terminé quand `etat_declare`
   vaut « termine » ou « terminé »), bandeau à la couleur du rôle avec une icône de rôle dessinée. L'état doit
   se lire sans le texte et sans la couleur seule (icône : triangle lecture, pause, ?, coche).
3. Sous chaque carte, taille fixe : nom en gros (au moins 17 px), pastille d'état pleine et contrastée
   (EN ACTION, EN ATTENTE, INCONNU, TERMINÉ), tâche sur une ligne si le zoom le permet. Les textes ne se
   chevauchent ni entre eux ni avec la carte voisine au cadrage initial.
4. Personnages : sprites pixel plus grands et distincts par genre (session, pilote avec casque ou couronne,
   zone, chat, sous-agent), ombre au sol ; au travail : écran, étincelles ; en attente : « zzz ».
5. Liens : épais et nets ; flux de points lumineux animés du parent vers l'enfant qui travaille, liens des
   autres atténués ; liens du PILOTE d'une couleur distincte avec flèche. Réduire l'effet de fouillis.
6. Sélection : crochets de ciblage animés ; survol : carte mise en avant et curseur pointeur.
7. Légende : remplacer la phrase par des puces HTML colorées avec icônes (états, liens) et les commandes en
   touches, dans `.monde-legende`, sur deux lignes au plus.
8. Répertoire : lignes façon HUD, barre de couleur à gauche selon l'état, pastille d'état ; sous le titre,
   compteur « N en action · N en attente ».
- `prefers-reduced-motion` : pas d'animation. Polices à 16 px minimum dans le HTML (règle existante).
- Performance : pas de flou coûteux par image (limiter `shadowBlur`), dessin fluide avec 20 agents.

Vérifier avec `node --check`. Pas d'emojis dans le code ni de commentaires décoratifs.
