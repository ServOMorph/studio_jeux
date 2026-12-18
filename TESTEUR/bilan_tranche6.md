# Contrôle de la tranche 6 (éditeur d'assets 3D), 9647eb1

Instance isolée sur 4199 (données temporaires). Visionneuse pilotée sur une copie, par événements injectés (`pilote_visionneuse.gd`) : ni souris physique ni confort jugés. Une visionneuse réelle ouverte depuis la page, capturée puis fermée.

## Défauts à rendre au CODEUR

1. **Pose résiduelle entre animations.** `character.glb` (IA_Life) : « Idle » seul reste debout ; après « Death », « Idle » et « Arrêter » gardent la pose inclinée. Cause probable : la pose n'est pas remise au repos avant `play` et après `stop` (`visionneuse/main.gd`, `_lire`). Capture `captures/t6_pose_residuelle.png`.
2. **Modèle large sous le panneau.** `gdquest_arms/fps_arms.glb` : au cadrage initial, un bras entier est caché (1087 sommets sur 2174). `_cadrer()` utilise toute la fenêtre sans retirer la largeur du panneau. La berline est aussi en partie dessous. Captures `t6_bras_sous_panneau.png`, `t6_visionneuse_reelle.png`.
3. **« Licence trouvée » trompeur.** La pastille dit seulement qu'un fichier de licence cite l'asset. Sont ainsi « trouvées » : les bras GDQuest (CC BY-NC-SA, non commercial) ; `labo/*.glb`, `arms/fps_arms.fbx`, les tombes `.obj`, que `assets/LICENCES.md` marque « Déclarée, sans fichier de licence local ». Le jour où une destination d'import existera, l'import sera proposé pour eux. À décider : libellé plus exact ou licence affichée.
4. **Fil de fer peu lisible** : traits sombres sur fond bleu sombre (`t6_fil_de_fer.png`).
5. Mineurs : à 1280 de large, les onglets passent sur deux lignes (`t6_page.png`) ; un `.gltf` issu d'un projet Godot produit des erreurs de textures en console (il s'affiche texturé, cartes de relief non vérifiées) ; « Lire » et « Arrêter » restent actifs sans animation.

## Constaté conforme

- Orbite, molette, rotations X/Y/Z, échelle 0,001 à 1000, quatre modes d'affichage, dimensions et triangles mis à jour. La caméra recadre à chaque changement d'échelle : seules les dimensions montrent l'échelle.
- Lecture et boucle des animations (`character.glb`, bras, `zombie_attack.fbx`), arrêt de la lecture.
- `.gltf` réel (`ammo_box_1k.gltf`) affiché. `.obj` réel : listé, « Aperçu non pris en charge ».
- 176 fichiers sur Nuit Cendrée : 100 affichés avec avis ; filtre ; « animation seule » affiché, message clair dans la visionneuse.
- Import : aucun bouton, message d'absence de destination ; refus de l'API corrects.
- Vignette créée ; seconde visionneuse refusée ; aucun débordement horizontal à 1040 et 800.
- Licences relues : `berline_bleue.glb` connue (CC0, fichier voisin), `Arche.glb` et `ammo_box_1k.gltf` à vérifier (non cités), `character.glb` inconnue : classements conformes à la règle codée.
- Aucune écriture dans les sept projets (instantané avant/après : 0 créé, modifié, supprimé). Rien dans `outils/studio/donnees/`. Port 4199 libéré, aucun Godot restant.

## Non essayé

Enregistrement réussi d'un réglage (bouton de la page et de la visionneuse), réouverture avec ce réglage, préparation d'import réussie (aucune destination).

## Requêtes du CODEUR sur 4199

Sans effet : les parcours navigateur étaient terminés à 12:51.
