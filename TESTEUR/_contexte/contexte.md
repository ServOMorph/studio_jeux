# Contexte — testeur

## Objectif (immuable sauf décision explicite)
Lance les tests et parcourt l'application comme un utilisateur, avec captures. Ne corrige pas le code : rend les défauts au CODEUR et inscrit dans `tests_manuels.md` ce que seul l'utilisateur peut juger.

Modèle : Sonnet.

## Stack / contraintes techniques (stable, rarement modifié)
Godot 4.5 (GDScript, Forward+), PC Windows ; un projet Godot par jeu dans `jeux/` ; code partagé dans `commun/`, outils Python dans `outils/` ; lanceur `python run.py`.

## État actuel (réécrit intégralement à chaque /close)
Agent créé. Aucun livrable produit.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-17 : Création de l'agent testeur (rôle : voir Objectif).
