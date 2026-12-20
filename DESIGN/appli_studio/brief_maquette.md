# Maquette cliquable de l'application « Studio Jeux »

## Entrées (à lire)
- `DESIGN/appli_studio/ref_visuelle.png` : référence visuelle à reproduire fidèlement (ouvre l'image).
- `DESIGN/appli_studio/charte.md` : palette, typographies, composants, états.

## Périmètre d'écriture
Uniquement `DESIGN/appli_studio/maquette/`.

## Livrable
`maquette/index.html`, qui s'ouvre par double-clic (file://), en HTML, CSS et JavaScript sans dépendance,
sans réseau ni serveur. Fenêtre de référence 1536 x 1024, mise à l'échelle pour tenir dans l'écran.
Fonds, cadres, boutons et icônes en CSS/SVG. Les illustrations peuvent être recadrées depuis la référence
(Python + PIL) dans `maquette/img/`. Police absente du poste : repli système, sans téléchargement.

## Écrans (navigation réelle au clic, retour possible partout)
1. Jeux : liste des 7 projets (Nuit Cendrée ; Jeu pour Nino 2D ; Jeu pour Nino 3D ; Ponganoid_v6 ; IA_Life ;
   Jeux_2D_Auto_Claude ; LoomKeeper_v3 ; PixelArt_Jeux_Progressif — Nino 2D et 3D sont le même projet),
   avec état, tâches et tests manuels. Fiches au style de la référence, défilement vertical.
2. Fiche Nuit Cendrée (parcours prioritaire, complet) : périmètre des modes en tête (solo avec IA, deux joueurs
   écran scindé, deux joueurs à distance via ZeroTier, plus de joueurs), puis voir l'état, « Lancer », « Tester »,
   saisir un retour, suivre ses retours (la saisie ajoute réellement une ligne à la liste, en mémoire).
3. Équipe : phases et métiers, agent de chaque métier (Fable chef de projet, DESIGN, CODEUR, TESTEUR,
   DOCUMENTATION) et sur quoi chacun travaille.
4. Chat écrit avec Claude, accessible depuis tous les écrans ; bouton vocal présent mais marqué « à venir ».
Onglets Design, Tests et Publication de la référence : pages simples ; Tests liste les tests manuels et les retours.

## Contraintes
- Textes en français avec accents.
- Toutes les données sont fictives : n'invente pas d'avancement réel et affiche en permanence
  « Maquette — données fictives ».
- « Lancer » et « Tester » simulent l'action par un message dans la page (jamais alert/confirm/prompt).

## Vérification
Contrôle la syntaxe du JavaScript (`node --check`) et, si possible, fais une capture de l'écran Jeux pour la
comparer à la référence. Signale ce que tu n'as pas pu vérifier.
