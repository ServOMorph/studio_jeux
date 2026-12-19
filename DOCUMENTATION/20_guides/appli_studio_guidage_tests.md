---
type: guide
description: Guidage pas à pas des tests manuels dans C-Studio : bouton Me guider, page Tests, verdicts enregistrés, bilan et format de tests_manuels.md
tags: appli-studio, tests, guidage
maj: 2026-12-19
---

# Guidage pas à pas des tests manuels

Décrit `outils/studio/guidage.py`, `outils/studio/web/guidage.js`, la lecture des tests dans `outils/studio/etat.py` et l'affichage dans `outils/studio/web/app.js`. Les contrôles viennent de `tests_manuels.md` ; les verdicts sont conservés dans `donnees/guidage_tests.json`. Le fichier des tests n'est jamais modifié par l'application.

## D'où viennent les contrôles

- `tests_manuels.md` est découpé en sections par les titres de niveau 2 (`## `). Le titre de la section est le nom du contrôle ; le texte qui suit, jusqu'au titre suivant, est le contenu affiché. Le titre de niveau 1 et le texte hors section sont ignorés.
- Dans `outils/studio/projets.json`, un projet lit le fichier désigné par `etat.tests_manuels`, relatif au dossier du projet. `etat.filtre_tests_manuels`, s'il est présent, ne garde que les titres contenant ce texte, sans tenir compte de la casse. Exemple : CoreDive 3D pointe vers `../../tests_manuels.md` avec le filtre `CoreDive`.
- Le bouton **Me guider (N)** apparaît quand le projet a au moins un test manuel : dans la fiche du projet, sous « Tests manuels », et sur la page Tests. N est le nombre de contrôles lus.
- La page Tests ajoute toujours un bloc **C-Studio et hors jeux** avec son bouton **Me guider** (identifiant `c_studio`). Ce guidage reprend les sections de `tests_manuels.md` à la racine qui ne sont retenues par aucun projet du registre. Si un projet prend tout le fichier sans filtre, ou si le fichier est absent, la liste est vide.
- Un contrôle retiré du fichier n'apparaît plus. Son ancien verdict n'est pas relu et disparaît du fichier de guidage à la première écriture d'un autre verdict du même projet.

## Déroulement dans le dialogue

Le bouton ouvre un `<dialog>` modal (`id="guidage"`). Il charge les contrôles par `GET /api/projets/<identifiant>/guidage`, puis se place sur le premier contrôle sans verdict.

- L'en-tête indique le projet, le rang « contrôle i sur n » et le verdict déjà posé s'il existe. Une barre montre la part de contrôles ayant un verdict.
- Le contrôle affiche son titre, son texte rendu en Markdown et une zone **Remarque** limitée à 2 000 caractères.
- Boutons : **Précédent** (désactivé au premier contrôle), **Ça marche**, **Ça bloque**, **Plus tard**, **Bilan**, **Fermer**. À l'ouverture et au changement de contrôle, le focus est posé sur **Ça marche**, ou sur **Fermer** si ce bouton manque.
- **Ça marche** enregistre le verdict `ok`, **Ça bloque** enregistre `bloque` et exige une remarque non vide : sans texte, le dialogue affiche « Écris en une phrase ce qui bloque. » et remet le focus dans la remarque. **Plus tard** enregistre `passe` sans valider.
- Après un enregistrement réussi, le dialogue passe au contrôle suivant. Un refus affiche son message dans le dialogue ; une réponse 404 sur un contrôle disparu demande de fermer puis rouvrir le guidage.
- **Bilan** liste chaque contrôle avec son verdict, le total validé, bloqué, remis à plus tard et restant à faire. Chaque titre du bilan est cliquable pour revenir au contrôle. Le texte rappelle que les verdicts sont enregistrés et d'annoncer « guidage fait » à la session, qui retire les contrôles validés et reprend ceux qui bloquent.
- **Fermer** ferme le dialogue. À la réouverture, le guidage repart du premier contrôle sans verdict ; les contrôles déjà notés restent visibles dans le bilan.

## Verdicts et enregistrement

- Les verdicts acceptés par le serveur sont `ok`, `bloque` et `passe`. Un état vide signifie « à faire ».
- `POST /api/projets/<identifiant>/guidage` reçoit `{ "titre", "verdict", "note" }`. Le titre doit être une section courante du projet ; le verdict doit être dans la liste ; la note est une chaîne d'au plus 2 000 caractères et devient obligatoire, après suppression des espaces, pour `bloque`.
- Erreurs : corps invalide, verdict inconnu, note trop longue ou remarque vide pour un blocage renvoient 400 ; projet ou contrôle inconnu renvoie 404 ; fichier de guidage illisible renvoie 409 sans être écrasé ; échec d'écriture renvoie 500.
- Le fichier `donnees/guidage_tests.json` est un objet par identifiant de projet, puis par titre de contrôle, avec `verdict`, `note` et `date` ISO à la seconde. Il est écrit sous verrou et seules les sections encore présentes sont conservées. Si le fichier est absent, la lecture rend une liste sans verdict.

## Ajouter ou corriger un contrôle

1. Ajouter ou modifier une section `## Titre du contrôle` dans le `tests_manuels.md` lu par le projet, ou dans le fichier racine pour le bloc hors jeux.
2. Vérifier que le filtre du projet (`filtre_tests_manuels`) laisse passer le titre.
3. Ouvrir la fiche ou la page Tests, cliquer **Me guider** : le contrôle apparaît à son rang ; s'il était déjà noté, son verdict est relu sauf si le titre a changé.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Ajouter un jeu](appli_studio_ajouter_un_jeu.md)

## Sources

`outils/studio/guidage.py`, `outils/studio/web/guidage.js`, `outils/studio/etat.py`, `outils/studio/web/app.js`, `outils/studio/serveur.py`, `outils/studio/projets.json`, `outils/studio/tests/test_guidage.py`, `tests_manuels.md`, `outils/studio/web/style.css`.
