# Besoins visuels pour la recherche d'assets gratuits

De DESIGN vers RECHERCHE. 2026-12-17. Recherche à refaire tous les trois jours ; fiches dans
`RECHERCHE/assets/<jeu>/`. Présentation à Nino le mercredi 23 (surprise), gel le lundi 21 à 20 h.

## Communs
- Godot 4.5 : glTF/GLB (FBX si animation Mixamo), textures PNG/JPG, squelette et animations inclus si animé.
- Licence gratuite compatible avec une vente (CC0 de préférence, sinon attribution notée). Preuve et lien par fiche.
- Ne pas proposer d'assets de jeux existants.

## 1. Nuit Cendrée (`D:\ServOMorph\Jeux_Claude`)
Style : tir à la première personne, zombies, arène de nuit ; direction réaliste.
Déjà livrés, à ne pas rechercher de nouveau : `assets/models/` (packs labo, 8 voitures, armes Quaternius) ;
voir `_docs/assets_3d_rapport.md` et `assets/LICENCES.md`.
- Bras à la première personne avec animations : les bras GDQuest bloquent la vente.
- 4 bonus flottants, un modèle distinct chacun (statique).
- Armes plus réalistes (GLB, échelle en mètres).
- Zombies distincts supplémentaires, animés (facultatif).
- Polices libres (OFL) pour les titres, en plus de Cinzel.

## 2. IA_Life (`D:\ServOMorph\IA_Life`)
Style : personnages low poly, rendu stylisé ; scène construite par code.
État relevé le 2026-08-17 dans `DESIGN/pistes_graphisme.md`, à revérifier avant de chercher.
- Textures PBR de sol (herbe, terre) et de murs (pierre).
- Décor nature low poly : ronciers à mûres, buissons, arbres, rochers.
- Personnages low poly animés (repos, marche, mort), en remplacement possible du personnage généré.

## 3. CoreDive 3D (`jeux/coredive_3d`)
Style : exploration par biomes, troisième personne. Joueur et boss humanoïdes en Mixamo ; le reste en formes
construites par le code.
- Ennemis animés couvrant les comportements au sol, volant, enraciné, sauteur, tourelle (15 types, voir `gdd.md`).
- Décor par biome : Galeries Verdoyantes, Mines Obscures, Îles Célestes et le biome final.
- Établi, portail, ressources à récolter.

## 4. Duel (`jeux/duel_clairiere`)
Style : clairière en forêt, disque de 26 m, combat à mains nues et à l'arc.
Le GDD dit « aucun asset de store » (choix de session non validé par l'utilisateur).
- Arbres frappables (9), lisière, lapin animé (5), arc et flèche.

## Si rien ne convient
Le signaler dans la fiche : la création passe par Codex (commande `anim3d`), lancée par l'orchestrateur.
