# Brief CODEUR — tranche 3 (corrections du contrôle et habillage)

Cadre : `_docs/mission_appli_studio.md`. Bilan du TESTEUR : `TESTEUR/bilan_tranche1_2.md` (à lire, avec ses captures).
Dossier d'écriture : `outils/studio/` uniquement. Aucune installation, aucun commit. Essais sur le port 4199.
Les 20 tests existants restent verts.

## Corrections (par priorité)
1. Lancer (G1) : tant que le processus lancé (ou ses enfants) tourne, afficher « en cours d'exécution » et désactiver
   le bouton ; refuser un second lancement du même projet. Quand le lanceur rend la main alors que le jeu tourne
   encore, ne pas afficher « terminé sans erreur » : afficher « lancé » sans conclure. Ne jamais arrêter un processus.
2. Retours hors Nuit Cendrée : rester dans `donnees/`, mais l'interface dit clairement « conservé dans le studio,
   non transmis à une session » ; pour Nuit Cendrée : « transmis au fichier de retours du jeu ».
3. Titres coupés sur les cartes quand le panneau Chat est ouvert (G3) ; pages limitées à 1100 px : utiliser la largeur.
4. Chat et retours : rendre le texte sans HTML interprété, avec un rendu simple du markdown (paragraphes, listes,
   code, gras) fait à la main, sans bibliothèque externe. Bouton « Nouvelle conversation » (l'ancienne est archivée
   dans `donnees/`, pas supprimée).
5. Encart Résultat : retrouvé après rechargement de la page (dernière tâche par projet et par action).
6. `test_registre` ne doit plus exiger exactement huit projets : il contrôle la forme de chaque entrée.
7. Retours : changer le statut et répondre depuis l'application (mêmes statuts que l'outil du jeu), avec tests sur copie.

## Habillage
Reprendre la maquette à jour de DESIGN (`DESIGN/appli_studio/maquette/index.html`, images dans `maquette/img/` :
fond, cadre-fiche, cadre-lateral, bouton, onglet, feuillage, logo, manette, crayon, fiole, fusee, equipe,
progression-*). Les images restent servies depuis ce dossier. Elles pèsent environ 10 Mo : ne pas les charger toutes
au démarrage si elles ne sont pas affichées. La lisibilité prime sur la fidélité : texte lisible sur chaque cadre.

## Critère de fin
`python -m pytest D:\ServOMorph\studio_jeux\outils\studio\tests -q` réussit ; captures Edge headless en 1920x1040 de la
liste, d'une fiche, du chat ouvert et de la page Équipe, déposées dans `CODEUR/captures_tranche3/`.

## Bilan attendu
Fichiers modifiés, résultat exact des tests, points non faits, choix à valider.
