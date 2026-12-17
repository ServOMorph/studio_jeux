# Asset statique « Roncier à mûres » pour IA_Life

Tu travailles dans `D:\ServOMorph\Anim3D`. Lis `.claude/commands/anim3d.md` et exécute cette commande en **mode statique**, sans poser de question : personne ne répond pendant l'exécution.

## Sujet
Ressource de cueillette « Roncier à mûres » du jeu IA_Life : un roncier (buisson de ronces) low poly stylisé d'environ 1 m de haut, portant 8 à 12 mûres. Chaque mûre est un objet séparé, nommé Mure_01, Mure_02, etc., enfant du roncier, pour être retirée une à une dans le jeu (ressource de cueillette). Pas d'émission exigée : le matériau séparé est celui des mûres, violet sombre.

Nom court : `RoncierMures`.

## Exigences
- Étapes 1 à 3, puis 4 bis (statique), 5 à 8 de la commande. Aucune animation dans le fichier exporté. Le fichier exporté contient le roncier et ses mûres séparées (hiérarchie conservée).
- Budget : 6 000 triangles au plus. Matériaux nommés, un matériau séparé pour les mûres (violet sombre, non émissif), un pour les feuilles, un pour les tiges.
- Livrables dans le dossier créé par `scripts/nouveau.py` : `RoncierMures.glb`, `apercu.png`, image de base et prompt, fichier Blender.
- Étape 8 obligatoire : entrée datée dans `_docs/frictions_anim3d.md`, et correction de la commande ou d'un script si une friction a une cause claire (archive dans `_archives/` d'abord).

- Objet simple : la planche technique de l'étape 3 est facultative, saute-la si elle n'apporte rien.

## Limites
- Écrire seulement dans `D:\ServOMorph\Anim3D`. Ne rien installer, ne rien publier, ne rien pousser, aucun achat.
- Ne toucher ni à `AGENTS.md`, ni à `CLAUDE.md`, ni aux réglages.
- Si la génération d'image est indisponible, modélise directement d'après la description ci-dessus et écris-le dans le compte rendu.
- Aucun moteur d'IA locale sur le GPU (pas de Qwen, pas de ComfyUI).

## Compte rendu attendu
Chemin du dossier, nombre de triangles, contrôles réellement effectués (et leur résultat), approximations, frictions notées, modifications faites à la commande ou aux scripts, durée.
