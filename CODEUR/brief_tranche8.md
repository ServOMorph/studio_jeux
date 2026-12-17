# Brief CODEUR — tranche 8 (lire les documents depuis l'application), dans l'atelier

Mêmes règles : `CODEUR/atelier/studio/` réaligné sur `outils/studio/` (commit ad3fdd3), port 4198, aucune installation,
aucun code tiers, aucun commit, j'intègre. Le TESTEUR contrôle la tranche 7 : ses défauts passeront en priorité.

Objectif de l'utilisateur : « tout doit pouvoir être vu, lu et testé depuis l'appli ».

1. Onglet « Documents » de chaque fiche : arborescence des fichiers `.md` et `.txt` du projet (hors caches, `.godot`,
   `node_modules`, `.venv`, dossiers de plus de 2000 fichiers résumés), regroupés : à la racine, contexte
   (`_contexte/`), conception (`DESIGN/`, `docs/`, `_docs/`), autres. Lecture seule, par identifiant d'inventaire,
   jamais par chemin venu du client. Rendu par `markdown.js` étendu aux titres, tableaux, cases à cocher, liens
   (les liens relatifs vers un autre document de l'inventaire s'ouvrent dans le lecteur, les liens externes ne sont
   pas suivis), images relatives du projet servies par la même règle. Recherche plein texte dans les documents du projet.
   Fichiers exclus de l'inventaire : `.env*`, tout ce dont le nom contient `secret`, `credential`, `token`, `jeton`,
   `password`.
2. Fiche : les lignes « Tests manuels » ouvrent la section correspondante de `tests_manuels.md` dans le lecteur ;
   les actions ouvertes ouvrent leurs fichiers `réf:` quand ils sont dans l'inventaire.
3. Page « Design » (menu, icône crayon déjà présente) : documents et images de `DESIGN/` de studio_jeux (charte,
   maquette, références), avec le même lecteur ; la maquette s'ouvre dans un cadre isolé (`sandbox`).
4. Tests pytest : inventaire, exclusions, refus d'un identifiant inconnu ou d'un chemin sortant du projet, recherche.

Bilan : liste exacte des fichiers à intégrer, résultat des tests, essai réel sur Nuit Cendrée et Jeu pour Nino,
captures dans `CODEUR/captures_tranche8/`, choix à valider.
