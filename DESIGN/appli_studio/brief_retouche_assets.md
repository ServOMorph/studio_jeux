# Retouche de deux bonus de Nuit Cendrée (demande validée par l'utilisateur)

Tu travailles dans `D:\ServOMorph\Anim3D`. Lis `.claude/commands/anim3d.md` (dont « Contexte d'usage ») et
applique-la sans poser de question : personne ne répond pendant l'exécution. Ne modifie pas les dossiers
d'origine : copie chacun dans un nouveau dossier créé par `scripts/nouveau.py` et retouche la copie.

## 1. `productions/20261217-183406-BonusCoupFatal`
Constat : de nuit, à 10 m (`apercu_contexte.png`), le crâne se voit à peine ; le rouge est en aplats ; rendu
trop jouet. Attendu : silhouette lisible de nuit (liseré ou acier plus clair, surfaces émissives rouges
franches et plus larges avec nuances, halo de cœur), identification immédiate à 45 px, rendu moins cartoon.

## 2. `productions/20261217-162411-BonusKaboom`
Constat : comparé à `reference.png`, la braise de mèche n'émet pas (rose pâle) et les anneaux orange sont
délavés ; aucun `apercu_contexte.png`. Attendu : braise incandescente et anneaux orange saturés, fidèles à la
référence, lisibles de nuit ; produire `apercu_contexte.png`. Ces animations existantes sont conservées.

## Exigences et limites
- Mêmes noms de fichiers et budgets que les originaux. Matériaux émissifs séparés et saturés, sans virer au blanc.
- Écrire seulement dans `D:\ServOMorph\Anim3D`. Aucune installation, publication, ni modification de
  `AGENTS.md`, `CLAUDE.md` ou des réglages. Aucun moteur d'IA locale sur le GPU.
- Vérifier chaque `apercu_contexte.png` ; sinon déclarer « non validé en contexte ».

## Compte rendu (10 lignes maximum)
Dossiers créés, contrôles effectués et résultats, ce qui reste imparfait.
