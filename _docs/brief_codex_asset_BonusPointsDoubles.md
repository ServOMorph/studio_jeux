# Asset statique « Points doubles » pour Nuit Cendrée

Tu travailles dans `D:\ServOMorph\Anim3D`. Lis `.claude/commands/anim3d.md` et exécute cette commande en **mode statique**, sans poser de question : personne ne répond pendant l'exécution.

## Sujet
Bonus flottant « Points doubles » du jeu Nuit Cendrée : un gros insigne ou jeton épais marqué « x2 » en relief sur les deux faces, style réaliste, métal sombre avec des parties émissives or (le « x2 » et le liseré). Diamètre d'environ 0,5 m. L'objet flotte et tourne dans le jeu : lisible de tous les côtés et de loin.

Nom court : `BonusPointsDoubles`.

## Exigences
- Étapes 1 à 3, puis 4 bis (statique), 5 à 8 de la commande. Aucune animation dans le fichier exporté.
- Budget : 5 000 triangles au plus. Matériaux nommés, un matériau émissif or séparé, bien saturé et nettement lumineux (le premier essai, Kaboom, avait une émission trop pâle).
- Retour de la direction artistique sur le premier essai : couleur émissive franche et saturée (pas de teinte délavée vers le blanc ou le rose), surfaces émissives larges pour que le bonus soit identifiable à 10 m dans une arène de nuit, corps pas entièrement noir (il disparaît la nuit), métal usé avec rugosité variée et rayures, rendu réaliste et non « cartoon ».
- Livrables dans le dossier créé par `scripts/nouveau.py` : `BonusPointsDoubles.glb`, `apercu.png`, image de base et prompt, fichier Blender.
- Étape 8 obligatoire : entrée datée dans `_docs/frictions_anim3d.md`, et correction de la commande ou d'un script si une friction a une cause claire (archive dans `_archives/` d'abord).

- Objet simple : la planche technique de l'étape 3 est facultative, saute-la si elle n'apporte rien.

## Limites
- Écrire seulement dans `D:\ServOMorph\Anim3D`. Ne rien installer, ne rien publier, ne rien pousser, aucun achat.
- Ne toucher ni à `AGENTS.md`, ni à `CLAUDE.md`, ni aux réglages.
- Si la génération d'image est indisponible, modélise directement d'après la description ci-dessus et écris-le dans le compte rendu.
- Aucun moteur d'IA locale sur le GPU (pas de Qwen, pas de ComfyUI).

## Compte rendu attendu
Chemin du dossier, nombre de triangles, contrôles réellement effectués (et leur résultat), approximations, frictions notées, modifications faites à la commande ou aux scripts, durée.
