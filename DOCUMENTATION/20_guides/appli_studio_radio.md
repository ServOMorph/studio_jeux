---
type: guide
description: Radio de C-Studio : pistes musicales des jeux, écoute enchaînée, validation, suppression et génération d'une nouvelle musique par le portail VertIA
tags: appli-studio, radio, musique
maj: 2026-12-19
---

# Radio de C-Studio

Décrit `outils/studio/radio.py`, `outils/studio/web/radio.js`, leur branchement dans `outils/studio/serveur.py` et l'onglet Radio rangé dans le groupe Création (avec Assets, Design, Titrage et Vidéos).

## Pistes proposées

La radio rassemble deux origines de pistes, filtrées par le sélecteur **Jeu** (« Tous les jeux » par défaut).

- **Fichiers des jeux** : parcours récursif du dossier de chaque projet du registre, profondeur 4 au plus. Seuls les fichiers `.ogg`, `.mp3`, `.wav`, `.flac` et `.m4a` situés sous un dossier nommé `music`, `musique`, `musiques`, `musics` ou `bgm` sont retenus. Les dossiers commençant par `.` ou `_` et les dossiers `build`, `node_modules`, `archives`, `archive`, `__pycache__`, `addons`, `tests` sont ignorés. Ces fichiers ne sont jamais déplacés ni supprimés par la radio : l'état `ecartee` les retire seulement de la liste. Origine affichée : `jeu`.
- **Pistes générées** : fichiers placés dans `donnees/radio/pistes/` par le studio, enregistrés dans `donnees/radio.json` avec jeu, titre, prompt, durée, date, état et fichier. Origine affichée : `studio`, avec la mention « générée » dans la liste.
- La liste est triée par jeu puis par date décroissante. Chaque ligne montre le titre, le nom du jeu, l'état et l'origine. États affichés : `a_ecouter` « à écouter », `validee` « validée », `en_attente` « en file », `en_generation` « en génération », `echec` « échec ».
- Le dossier des musiques de jeu est relu au plus une fois par minute (cache de 60 s). `GET /api/radio` renvoie `pistes`, `en_attente` (pistes en file ou en génération) et `jeux`. Une réponse 409 ou une erreur d'écriture est propagée à l'interface.

## Écoute et navigation

- La page comporte le sélecteur **Jeu**, le compteur de générations en cours ou en file, un lien **Actualiser**, le bloc **Pistes** à gauche et le poste à droite.
- Le poste affiche le titre, les informations (jeu, état, date, et pour un fichier de jeu la mention « fichier du jeu (jamais effacé du jeu, seulement retiré de la radio) », ou le message d'erreur) et un lecteur audio HTML5 alimenté par `GET /api/radio/piste/<id>`.
- **Précédente** et **Suivante** parcourent les pistes lisibles du jeu filtré, en boucle. À la fin d'une piste, la suivante démarre automatiquement. Une piste non lisible n'est pas jouée.
- Pendant qu'il reste des générations en attente, la page relit `/api/radio` toutes les 5 s. **Actualiser** relit immédiatement.
- Cliquer une ligne sélectionne la piste. Le champ **Description de la musique à générer** est prérempli avec le prompt de la piste, ou à défaut avec son titre et le nom du jeu, sauf si le champ a déjà le focus.

## Valider, supprimer, régénérer

- **Valider** appelle `POST /api/radio/<id>/valider`. Pour une piste générée, un nom de fichier doit être enregistré sur la piste ; pour un fichier de jeu, l'état `validee` est enregistré dans `radio.json`. Le bouton est désactivé si la piste choisie n'existe pas, est en génération ou n'est pas lisible.
- **Supprimer sans régénérer** appelle `POST /api/radio/<id>/supprimer` sans prompt. Une piste générée est retirée de l'état et son fichier est déplacé dans `donnees/radio/corbeille/`. Un fichier de jeu passe à `ecartee` dans `radio.json`. Le fichier d'origine du jeu n'est jamais supprimé.
- **Supprimer et régénérer** exige une description non vide dans le champ prévu. Le serveur retire la piste comme ci-dessus, puis met en file une nouvelle génération pour le même jeu avec cette description et la durée du champ **Durée (s)**. Le titre de la nouvelle piste reprend le titre de l'ancienne.
- **Générer une nouvelle musique** exige un jeu (celui du filtre, ou celui de la piste sélectionnée si le filtre est « Tous les jeux ») et une description non vide. La demande est envoyée à `POST /api/radio/generer` avec `{ jeu, prompt, duree }`.
- Les boutons d'action sont désactivés pendant l'envoi ; un message de confirmation ou d'erreur s'affiche sous le poste. Une piste en cours de génération ne peut pas être supprimée (409).

## Génération par le portail

- La durée est bornée par le serveur entre 10 et 600 s (60 s par défaut) ; le prompt est normalisé (espaces réduits) et coupé à 1 000 caractères ; le jeu doit figurer dans le registre, sinon la demande est refusée en 400.
- Chaque demande crée une piste `en_attente` et l'ajoute à une file traitée par un seul ouvrier, dans l'ordre d'arrivée. La piste passe à `en_generation`, puis le serveur lance `python -X utf8 D:\ServOMorph\VertIA_v3\vertia_gen.py musique.generer --session studio_jeux --prompt <prompt> --param duree=<duree> seed=<graine> instrumental=true --timeout 3600`.
- Le fichier audio rendu est copié dans `donnees/radio/pistes/<id><extension>` et la piste passe à `a_ecouter`. En cas d'échec ou de délai dépassé, elle passe à `echec` avec un message (300 caractères au plus) sans bloquer les demandes suivantes.
- Au démarrage, une piste restée `en_attente` ou `en_generation` est marquée `echec` (« Génération interrompue par un arrêt du studio »). L'état est conservé dans `donnees/radio.json`.
- La validation, la suppression et la génération sont exposées aussi par les routes `/api/radio/<id>/valider`, `/api/radio/<id>/supprimer` et `/api/radio/generer`.

## Limites

- La radio ne crée, ne convertit et ne modifie aucun fichier de musique des jeux ; elle ne fait qu'écouter, marquer et générer des pistes séparées.
- Un fichier de jeu écarté reste hors liste tant que son état `ecartee` demeure dans `radio.json`.
- La génération dépend du portail VertIA et de la session `studio_jeux` ; en cas d'indisponibilité, la piste porte l'erreur rendue.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Vidéos](appli_studio_videos.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/radio.py`, `outils/studio/web/radio.js`, `outils/studio/serveur.py`, `outils/studio/web/index.html`, `outils/studio/web/app.js`, `outils/studio/projets.json`, `outils/studio/tests/test_radio.py`.
