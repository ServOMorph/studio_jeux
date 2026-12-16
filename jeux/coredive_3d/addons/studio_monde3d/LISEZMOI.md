# studio_monde3d

Composants 3D réutilisables, sans dépendance à un jeu. Source de vérité : `commun/godot/addons/`.
Recopie dans un jeu : `python outils/synchroniser_commun.py <nom_du_jeu>`.

- `fabrique.gd` (`Fabrique`) : pièces, matériaux, shaders (portail, lave, zone, spectre), décors,
  particules, étiquettes, environnement, construits par le code.
- `skin_mixamo.gd` (`SkinMixamo`) : charge un personnage Mixamo et ses clips d'animation.
- `gabarits.gd` (`Gabarits`) : plans de salles 3D tirés par graine (blocs, portes, ancres, fosses).
