# Mascotte : petit robot très marrant (premier tour)

Lire : `DESIGN/appli_studio/maquette/index.html` (navigation : boutons `.side [data-page]`, variable globale `current`,
fonction globale `render()`, mise à l'échelle par `document.body.style.zoom`) et `DESIGN/appli_studio/charte.md`.

Écrire UNIQUEMENT deux nouveaux fichiers : `DESIGN/appli_studio/maquette/mascotte.js` et `mascotte.css`.
Ne modifie aucun autre fichier.

- JavaScript classique autonome (pas de module, pas de dépendance, pas de réseau, pas d'image externe) :
  le fichier s'ajoute seul au DOM. Il doit fonctionner avec `<link rel="stylesheet" href="mascotte.css"><script src="mascotte.js">`.
- Robot original dessiné en SVG, expressif et drôle : antenne, grands yeux, bouche, bras ; couleurs de la charte
  (crème, or, bleu nuit). En bas à gauche, environ 170 px, au-dessus de l'interface sans masquer le bouton de chat.
- Animations différentes par onglet : jeux (tient une manette, sautille), design (peint), tests (porte des lunettes,
  secoue une fiole), publication (petite fusée), équipe (salue), parametres (tourne un boulon), autre (flâne).
- Réagit aux clics : yeux qui suivent le curseur, réaction à chaque clic, réaction différente à « Lancer » et
  « Tester », agacement drôle après des clics rapprochés, bâille et s'endort après 30 s sans activité.
- Bulles de texte courtes et drôles, en français correct avec accents, variées.
- Bouton marche/arrêt permanent, visible sur tous les onglets (« Robot : on / off »), état gardé dans localStorage ;
  éteint, aucune animation ni écouteur coûteux.
- Détecter l'onglet sans modifier l'application (lire `current` ou le bouton actif après chaque clic).
- Le robot ne bloque jamais un clic de l'application (pointer-events).
- Vérifier avec `node --check`. Pas d'emojis dans le code ni de commentaires décoratifs.
