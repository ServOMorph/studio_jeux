# Mascotte, deuxième tour : la rendre vraiment très marrante

Lire `DESIGN/appli_studio/brief_mascotte.md` (exigences toujours valables), puis
`DESIGN/appli_studio/maquette/mascotte.js` et `mascotte.css` (premier tour, fonctionnel : à conserver).
Modifier UNIQUEMENT ces deux fichiers.

Constats du contrôle visuel du premier tour (1920x1080) :
1. Trop sage : entre onglets, le robot se ressemble presque ; il faut le reconnaître d'un coup d'oeil.
   Accessoires plus grands, et un élément fort par onglet : jeux (casque-micro, manette tenue à deux mains),
   design (béret, palette, taches de peinture sur la tête), tests (blouse, fiole qui mousse et explose parfois,
   visage noirci), publication (casque de pilote, fumée, petit envol), équipe (grand coucou, pancarte),
   parametres (grosse clé à molette, étincelles, un boulon qui tombe).
2. Ajouter des gags spontanés rares (toutes les 12 à 25 s) : éternuement, antenne qui tombe et qu'il remet,
   court-circuit, roulade, jonglage, coucou en dépassant du bord.
3. Des jambes et des pieds ; expressions plus marquées (yeux en spirale, coeurs, larmes de rire).
4. Clic direct sur le robot : réaction propre (chatouilles), sans jamais bloquer les boutons de l'application.
5. Il ne doit pas masquer les cartes : largeur 180 px maximum au repos, bulle de 220 px maximum.
6. Respecter `prefers-reduced-motion`. Arrêt (off) : aucun minuteur ni écouteur actif.
Vérifier avec `node --check`. Pas d'emojis dans le code ni de commentaires décoratifs.
