---
type: guide
description: Méthode de travail en tranches : brief écrit, code par le CODEUR, contrôle indépendant par le TESTEUR, commit par le chef de projet, activité déclarée
tags: methode, equipe, apprentissage
maj: 2026-12-17
---

# Travailler en tranches

Méthode suivie pour l'application Studio Jeux le 2026-12-17, à reprendre pour les prochains jeux.

Une tranche est un petit lot livrable, contrôlé et commité avant de compter comme acquis.

## Les étapes

| Étape | Qui | Sortie |
|---|---|---|
| 1. Cadrer la mission : objectif, critères de réussite, périmètre de fichiers, interdits | chef de projet, à partir des réponses de l'utilisateur | `_docs/mission_<sujet>.md` |
| 2. Écrire le brief de la tranche | chef de projet | `CODEUR/brief_trancheN.md` |
| 3. Coder et tester | CODEUR | code, tests automatiques, bilan au chef de projet |
| 4. Contrôler comme un utilisateur, sans corriger | TESTEUR | plan, captures, bilan des défauts |
| 5. Intégrer et commiter | chef de projet | un commit par tranche |
| 6. Documenter | DOCUMENTATION | guides, pièges, index |

Les défauts du contrôle entrent dans le brief de la tranche suivante.

## Ce que contient un brief

- le dossier d'écriture autorisé et ce qui est interdit ;
- les points à produire, numérotés, avec leur comportement attendu ;
- un critère de fin vérifiable (commande de tests, captures demandées) ;
- le bilan attendu : fichiers, résultat exact des tests, ce qui n'est pas fait, choix à valider.

## Contrôle indépendant

- Le TESTEUR n'est pas l'auteur du code : il rejoue le parcours dans l'application réelle.
- Chaque défaut est classé (bloquant, gênant, mineur) avec sa capture.
- Ce qui n'a pas été essayé est listé comme « non contrôlé ».
- Seul l'utilisateur juge le visuel, la jouabilité et la voix : ces essais vont dans `tests_manuels.md`.
- Les traces d'essai (retours, messages) sont listées, puis supprimées si elles gênent.

## Activité déclarée

Chaque début et fin de tâche se déclare avec `outils/studio/activite.py`, ce qui alimente la page Équipe. Sans déclaration, la page n'affiche rien : elle ne détecte pas les sessions.

## Travailler à plusieurs sans se gêner

- Un dossier d'écriture par agent ; deux codeurs au plus, sur des dossiers différents.
- Pendant un contrôle, le codeur n'ajoute que des fichiers neufs et prépare un correctif d'intégration.
- Application ouverte chez l'utilisateur : copie d'atelier, voir [les pièges](appli_studio_pieges.md).
- Un port d'essai par agent.
- Un critère « préparé » (voix) n'est pas un critère réussi : le dire tel quel.

## Limite constatée

Un commit peut précéder son contrôle : la tranche 7 était encore en cours de contrôle après son commit. Tant que le bilan n'est pas rendu, ses fonctions restent « non constatées ».

## Sources

`_docs/mission_appli_studio.md`, `CODEUR/brief_tranche1.md`, `CODEUR/brief_tranche4.md`, `CODEUR/brief_tranche5.md`, `TESTEUR/bilan_tranche1_2.md`, `TESTEUR/plan_tranche1.md`.
