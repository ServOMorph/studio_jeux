# Dossier d'intégration : mascotte qui marche sur les cartes

Statut : prêt, NON intégré (décision de Studio Jeux). Validé par injection dans une page séparée sur Jeux, Tests et
Consoles : robot posé sur le bord haut de la première rangée de cartes, marche réelle, aucune erreur de page
(capture : `capture_marche_final.png`).

## Fichiers à copier
- `DESIGN/appli_studio/mascotte_marche.css` vers `outils/studio/web/mascotte_marche.css` (8 lignes)
- `DESIGN/appli_studio/mascotte_marche.js` vers `outils/studio/web/mascotte_marche.js` (45 lignes)

## Lignes à ajouter dans `outils/studio/web/index.html`
Après la ligne 13 (`mascotte.css`) :
`  <link rel="stylesheet" href="/web/mascotte_marche.css">`
Après la ligne 103 (`mascotte.js`, le script doit venir après) :
`  <script src="/web/mascotte_marche.js"></script>`

## Comportement
- Le robot marche à 45 px/s sur le haut de la première carte (ou du `.paper` sur les pages sans cartes), entre la fin
  des sous-onglets et le bord droit moins 240 px (chat), pause 1,6 s à chaque bout.
- Il s'arrête (sans quitter sa place) si `.m-off`, état différent de `eveil`, réaction en cours (`data-react` autre que
  `none`) ou `prefers-reduced-motion`.
- Le bouton de bascule de la mascotte passe en haut à droite (`right:290px; top:68px`, fixe).

## Risques
1. `left` et `top` sont écrits en style en ligne à chaque image ; ils masquent la règle `mascotte.css:171`
   (`left:53%; top:min(22px,1.1vw)`). Mascotte seule dans le coin si le script est retiré : rien à nettoyer, la règle revient.
2. Boucle `requestAnimationFrame` permanente (lecture de `getBoundingClientRect` par image) : coût non mesuré ;
   à regarder dans le moniteur de performances sur un écran chargé (Atelier).
3. Dépend des sélecteurs `.content`, `.cards .card`, `.paper` et `.sous-onglets button` : un renommage dans l'appli
   fige le robot en haut à gauche (aucune erreur levée).
4. Si l'appli est affichée avec `zoom` (grand écran), les positions viennent de `getBoundingClientRect` : validé à
   1920x1080 seulement, pas sur une fenêtre réduite ni sur mobile.
5. Le robot passe sous le contenu cliquable (`pointer-events:none`) : aucun clic perdu ; hypothèse : il peut masquer le haut
   d'un titre de carte (non testé).
6. À l'état « dort » ou « baille », le robot reste figé à sa dernière position, y compris hors de l'écran visible
   après un changement d'onglet (hypothèse, non testé).

## Contrôle après intégration
Capture de Jeux, Tests, Consoles et d'un onglet sans cartes (Atelier) ; robot visible, sans chevauchement de la
barre de sous-onglets ; `pytest` inchangé.
