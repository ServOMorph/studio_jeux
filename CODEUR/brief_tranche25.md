# Tranche 25 : défauts du contrôle (TESTEUR/bilan_tranche15_17_18_19_20_22.md)

Écriture autorisée : `CODEUR/atelier_correctifs/studio/` seulement (copie de `outils/studio/`). Aucune installation, aucun commit, aucun navigateur visible.

1. MAJEUR : Orchestrateur, vue classique, un groupe de vitesses ouvert : « + groupe », Quotas, Agents, Tranches et la pagination sortent du cadre, sans défilement ni page suivante (597 px masqués à 1280x720, 476 à 1920x1040). Corriger sans défilement : tout reste atteignable (par exemple un seul panneau ouvert à la fois, les autres repliés ou paginés avec le composant de pages existant).
2. Onglet Assets : aucun texte sous 11 px (9,1 px mesuré sur les onglets à 1280x720).
3. Onglet Assets : premier affichage de 29 à 64 s à froid. Trouver la cause et la réduire (cache persistant dans les données, ou chargement en tâche de fond au démarrage du serveur), sans écrire dans les projets.

Tests : `python -m pytest CODEUR/atelier_correctifs/studio/tests -q` (test_version peut échouer hors git), `node --check` sur chaque js touché.
Rapport : fichiers modifiés, résultat exact des tests, ce qui n'est pas constaté.

Ajouts du 2026-12-17 19:55 (constats du pilote, TESTEUR/bilan_e7_lancer.md) :
4. Premier appel de `/api/projets` mesuré à 44 s après le démarrage du serveur. Trouver la cause (lecture de l'état git ou des fichiers de chaque projet) et la réduire : calcul en tâche de fond au démarrage, cache en mémoire, réponse immédiate avec l'état connu. Ne rien écrire dans les projets.
5. Hors périmètre de cette tranche, à ne pas traiter : placement des fenêtres des jeux à l'écran.
L'atelier a été recopié depuis `outils/studio/` au commit e2d75ac : base de la fusion = e2d75ac.
