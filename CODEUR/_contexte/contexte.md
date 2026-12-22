# Contexte — codeur

## Objectif (immuable sauf décision explicite)
Code les tâches précises données par le chef de projet (Fable), dans les dossiers indiqués, avec un test à faire passer. L'architecture et l'intégration restent au chef de projet.

Modèle : Sonnet ; Codex en appoint.

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; code partagé dans `commun/`, outils Python dans `outils/` ; lanceur `python run.py`.

## État actuel (réécrit intégralement à chaque /close)
Robot de C-Studio : marche, menu, 54 skins et boutique à points livrés dans outils/studio (non commités au 22/12).
300 accessoires et 12 FX prêts en atelier, à installer après la démo du 23/12.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-17 : Création de l'agent codeur (rôle : voir Objectif).
- 2026-12-22 : Skins, accessoires et animations du robot gagnés avec des points ; 5 skins actifs, les autres en réserve (choix utilisateur pour les points).
