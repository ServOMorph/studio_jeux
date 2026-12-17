# Brief CODEUR — tranche 7 (assets 2D et sons, dans l'atelier)

Mêmes règles que la tranche 6 : travail dans `CODEUR/atelier/studio/` (réaligne d'abord ta copie sur `outils/studio/`,
commit 9647eb1, en lecture), port 4199, aucune installation, aucun code tiers, aucun commit, j'intègre.
Le TESTEUR contrôle la tranche 6 : si son bilan demande des corrections, elles passeront avant cette tranche.

## À produire
1. Inventaire étendu aux images (`.png`, `.jpg`, `.webp`, `.svg`) et aux sons (`.wav`, `.ogg`, `.mp3`), mêmes règles
   de licence que la 3D, hors caches, `.import` et vignettes. Onglets « 3D », « 2D », « Sons » dans la page Assets.
   L'inventaire ne doit pas ralentir la page : calcul à la demande par projet, résultat gardé en mémoire avec bouton
   « Actualiser » ; pagination au lieu de la limite fixe de 100.
2. 2D : aperçu de l'image servie en lecture seule par une route qui n'accepte qu'un identifiant de l'inventaire
   (jamais un chemin du client) ; dimensions, poids, présence de transparence ; fond damier, zoom net (pixel art sans
   lissage). Planches de sprites : l'utilisateur saisit colonnes, lignes et images par seconde, l'aperçu joue
   l'animation ; ces réglages sont gardés dans `donnees/assets/<projet>.json`.
3. Sons : lecteur du navigateur, durée, poids.
4. Tests pytest : inventaire 2D et sons sur un faux projet, refus d'un identifiant inconnu, route d'aperçu qui ne sort
   pas de l'inventaire, réglages de planche.

## Bilan attendu
Liste exacte des fichiers à intégrer, résultat des tests, essai réel sur Jeu pour Nino (sprites) et Nuit Cendrée
(sons), captures dans `CODEUR/captures_tranche7/`, choix à valider.
