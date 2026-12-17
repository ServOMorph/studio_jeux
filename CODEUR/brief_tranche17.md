# Tranche 17 : onglet Assets complet (3D puis 2D)

Demande de l'utilisateur (chat, écran « Assets : Nuit Cendrée », 15:12) : « lance un agent sur le dev complet de cet onglet ». Décision antérieure : éditeur d'assets, 3D d'abord puis 2D. Destiné à une démonstration le 2026-12-23 : ce qui se voit et marche d'abord.

## Cadre
- Écriture : `CODEUR/atelier_assets/studio/` (copie de `outils/studio/` sans `donnees/`, faite par toi) et `CODEUR/livraison_tranche17/` seulement. Ne pas toucher `outils/` ni les autres ateliers.
- Les autres projets sont en lecture seule : aucun asset d'origine modifié ni supprimé. Toute modification s'enregistre comme copie ou réglage dans les données de l'application.
- Module neuf autant que possible, branchements minimaux décrits un par un (d'autres tranches sont en cours sur les mêmes fichiers).
- Aucune installation, aucune bibliothèque ni code tiers, aucun moteur d'IA sur GPU. Essais sur le port 4196, aucune fenêtre visible.

## À produire
Partir de l'existant (liste d'assets, classement des licences, visionneuse Godot). Parcours de bout en bout sur Nuit Cendrée : trouver un asset (recherche, filtres, aperçu dans la page), l'ouvrir en 3D (rotation, animations, échelle, teinte), enregistrer une variante, la retrouver ; puis même parcours en 2D (recadrage, teinte, taille, export d'une copie).
Contraintes de l'application : aucun défilement de 1280x720 à 1920x1040, panneaux pliables, manette, Host/Origin, aucun texte sous 11 px, aucun emoji.

## Livraison
Fichiers, branchements, résultat de pytest, captures, ce qui n'est pas fait.
