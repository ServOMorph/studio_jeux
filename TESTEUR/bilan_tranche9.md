# Contrôle de la tranche 9, 13h38

Instance isolée 4199, navigateur sans fenêtre. Mesures de mise en page sur 1f920c8 (le dépôt est passé à 5d13620 pendant le contrôle ; visionneuse, Lancer et Tester rejoués sur 5d13620). Aucun message envoyé au chat. Le chat relié à la session n'a pas été contrôlé.

## Défauts

1. **Carte après Lancer et Tester** : les deux résultats poussent les informations et « Voir la fiche » hors de la carte de Nuit Cendrée, qui doit défiler ; l'image est écrasée (`captures/t10_apres_tests.png`, 1280x720).
2. **Petit texte à 1280x720** (échelle 0,7) : version 9,1 px, pastilles « P1 » et de licence 8,4 px à l'écran.
3. **Sous 650 px de haut ou 1200 px de large**, la page redéfile (mesuré à 1190x640). La fenêtre maximisée d'un écran 1280x720 aurait environ 640 px utiles : déduction, non essayé.

## Constaté conforme

- 1280x720, 1366x768, 1600x900, 1920x1040, 2560x1400 : page sans défilement ; toutes les commandes visibles atteignables, aucune recouverte (Jeux, chat replié, fiche, Documents, Retours, Tests, Équipe, Studio, Assets, Design) ; huit cartes visibles sans défilement avant tout résultat.
- Navigation : six entrées, nom au survol (attribut `title`), entrée courante marquée, Tab puis Entrée avec contour visible, fiche puis retour aux huit jeux, chat replié puis rouvert.
- Maquette encadrée : 4 clics sur 4 sur la cible à chaque taille.
- Version : présente en haut à droite aux cinq tailles ; elle n'est absente que de la capture du CODEUR, pas un défaut observé.
- Cartouche « Pas encore de capture » pour IA_Life et LoomKeeper.
- Visionneuse ouverte depuis Assets puis fermée ; Nuit Cendrée lancée et fermée, état détecté ; tests terminés sans erreur en 108 s. Alignement des clics dans la visionneuse non concerné (fenêtre Godot).
- Aucune erreur de console. Projets : 0 créé, 0 supprimé, 4 caches `.godot` de Nuit modifiés.

## Non constaté

**Deux lancements de `run_studio.py`** : non essayé (consigne écran 3). Lecture du code seulement : au second lancement le serveur répond déjà, une seconde fenêtre Edge du même profil serait ouverte, et `agrandir_fenetre` agirait sur toutes les fenêtres « C-Studio », dont la première. Aucune garde d'instance unique.

## Écran principal

La visionneuse et Nuit Cendrée ont été ouvertes puis fermées sur l'écran principal vers 13h35, avant réception de la consigne écran 3.
