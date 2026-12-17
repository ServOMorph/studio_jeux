# Backlog — studio_jeux

- [finding] CoreDive 3D : erreur Godot `!is_inside_tree()` à la mort du joueur, sans effet observé
  - fait quand: un parcours robot avec mort forcée ne l'affiche plus.
  - réf: `jeux/coredive_3d/scripts/joueur.gd`
- [finding] CoreDive 3D : le Grimoire s'ouvre défilé jusqu'au premier bouton « Maîtriser » ; lettre de rareté « Commune » presque blanche
  - fait quand: Grimoire ouvert en haut de liste et rareté lisible.
  - réf: `jeux/coredive_3d/scripts/ui/ui_menus.gd`
- [amélioration] CoreDive 3D : travaux de repli (7 Gardiens du Voile, porteurs et recettes restantes, options et remappage)
  - fait quand: chaque travail est fait ou écarté.
  - réf: `jeux/coredive_3d/data/boss.json`
- [piste] `/lancement_fable` ne couvre pas une mission exécutée dans la session de lancement (qui lit les relevés)
  - fait quand: l'utilisateur a décidé de codifier ce cas ou non.
  - réf: `.claude/commands/lancement_fable.md`
