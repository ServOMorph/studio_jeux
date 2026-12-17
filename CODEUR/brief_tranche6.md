# Brief CODEUR — tranche 6 (éditeur d'assets 3D, première version)

Cadre : `_docs/mission_appli_studio.md`. **L'application est ouverte sur l'écran de l'utilisateur (port 4100) : ne modifie
plus `outils/studio/` directement.** Travaille dans une copie : `CODEUR/atelier/studio/` (copie de `outils/studio/` au
commit aa2e420, sans `donnees/`), essais sur le port 4199. Je ferai l'intégration. Aucune installation, aucun code
tiers (pas de three.js ni autre bibliothèque téléchargée), aucun commit.

## Périmètre fonctionnel (décision de l'utilisateur : 3D d'abord, puis 2D ; pas de modélisation)
Parcourir les modèles de chaque jeu, les voir en 3D, jouer leurs animations, régler échelle, orientation et matériaux,
contrôler la licence, importer dans le jeu.

## Architecture retenue
- Inventaire côté serveur (`assets.py`) : pour chaque projet du registre, liste en lecture seule des fichiers
  `.glb`, `.gltf`, `.fbx`, `.obj` (hors `.godot/`, `build/`, caches), avec taille, date, dossier, et la licence trouvée
  à proximité (fichier `LICENCES.md`, `LICENSE*`, `*licen*` du même dossier ou d'un parent dans le projet ; sinon
  « licence inconnue », jamais devinée). Champ `assets` optionnel par projet dans le registre pour limiter les dossiers.
- Page « Assets » de l'application : filtre par projet et par texte, liste avec vignette, licence, bouton « Voir en 3D ».
- Visionneuse : un petit projet Godot 4.5 dans `visionneuse/` (scène construite par le code, GDScript), lancé en
  fenêtre par le serveur avec `D:/Godot/godot.exe --path <visionneuse> -- --modele=<chemin>` (commande fixe côté
  serveur, chemin pris dans l'inventaire, jamais fourni tel quel par le client). Elle charge le `.glb`/`.gltf` à
  l'exécution (GLTFDocument), sans rien écrire dans le projet du jeu : orbite à la souris, liste et lecture des
  animations, échelle, rotation par pas de 90°, affichage fil de fer / matériaux, dimensions de la boîte englobante,
  nombre de triangles. `.fbx` et `.obj` : listés, « aperçu non pris en charge » si le chargement à l'exécution échoue.
- Vignettes : mode `--capture=<png>` de la visionneuse (fenêtre brève, une image, puis quitte), rangées dans
  `donnees/vignettes/` ; générées à la demande (bouton), pas au démarrage.
- Réglages (échelle, orientation) : enregistrés dans `donnees/assets/<projet>.json`, pas dans le jeu.
- Import dans un jeu : **préparé seulement**. L'écran propose une destination dans `jeux/` de studio_jeux et affiche
  la commande ; aucune copie vers un projet en lecture seule, et aucune copie d'un asset sans licence connue.

## Tests
pytest : inventaire sur un faux projet, licence trouvée ou inconnue, refus d'un chemin hors inventaire, réglages.
Godot : un test sans fenêtre de chargement d'un petit `.glb` créé par le test, si faisable sans rendu.
Essai réel : ouvrir un modèle de `D:\ServOMorph\Jeux_Claude\assets\models\` dans la visionneuse et produire une vignette ;
ferme la fenêtre que tu ouvres. Captures dans `CODEUR/captures_tranche6/`.

## Bilan attendu
Fichiers de l'atelier créés ou modifiés (liste exacte, pour mon intégration), résultat des tests, ce qui marche en
réel, ce qui ne marche pas, choix à valider.
