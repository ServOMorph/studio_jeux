# Contexte — design

## Objectif (immuable sauf décision explicite)
Design visuel et direction artistique des jeux du studio : style graphique, chartes visuelles, interfaces.

## Stack / contraintes techniques (stable, rarement modifié)
Hérite de la stack du projet parent (projet vierge, rien d'exploitable à ce jour).

## État actuel (réécrit intégralement à chaque /close)
Direction artistique de C-Studio (charte, maquette, titrages, mascotte, en-tête, icônes, Versions) et du jeu CoreDive 3D (refs HUB, biomes, héros, armes par Codex astra).
Les livrables sont déposés dans DESIGN/appli_studio/ et coredive_3d/ ; Studio Jeux intègre. En attente : mascotte qui marche, icônes Manette/Vidéos/Orchestrateur, héros V2.
Génération Codex gpt-6.3-astra via _codex/run_codex.ps1 et lancer-codex.js (niveau lu avant).

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-15 : Création de l'agent design (rôle : Design visuel et direction artistique des jeux du studio : style graphique, chartes visuelles, interfaces.)
- 2026-12-20 : DESIGN ne modifie ni outils/ ni le code des jeux ; dépôt dans DESIGN/, intégration par Studio Jeux. Codex lancé seulement si le niveau n'est pas ARRETER/RESERVE.
