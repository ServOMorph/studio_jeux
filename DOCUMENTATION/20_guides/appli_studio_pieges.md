---
type: guide
description: Pièges rencontrés sur l'application C-Studio : pywebview, serveur périmé, modification en cours d'usage, fenêtre Edge, fichiers réécrits, tests qui écrivent, ports, imports Godot, licences, Ollama
tags: appli-studio, piege, apprentissage
maj: 2026-12-19
---

# Pièges rencontrés sur l'application C-Studio

## pywebview : exception .NET à la fermeture immédiate

- **Symptôme** : ouvrir une fenêtre `pywebview` puis la détruire aussitôt lève une exception .NET mentionnant `BrowserProcessId`.
- **Décision** : la fenêtre est ouverte par Edge (à défaut Chrome) en mode application (`run_studio.py`).
- **Règle** : ne pas conclure d'un essai « ouvrir puis détruire » ; avant de reprendre `pywebview`, l'essayer avec une fenêtre qui reste ouverte.
- **Limite** : rapporté par la session chef de projet et `_docs/mission_appli_studio.md` (essai du 2026-12-17), non reproduit ici. La cause n'est pas établie.

## Serveur démarré avant une livraison

- **Symptôme** : l'interface montre les nouveautés, mais leurs fonctions échouent. Exemple constaté le 2026-12-17 : onglet « Retours » et page « Équipe » présents, chat affichant « Le chat ne répond pas », `GET /api/chat` en 404 dans le journal du serveur.
- **Cause** : les fichiers de `web/` sont relus sur le disque à chaque requête, le code Python reste celui chargé au démarrage. `run_studio.py` réutilise un serveur qui répond déjà et, si une fenêtre C-Studio est déjà ouverte, la ramène au premier plan (« Le studio est déjà ouvert. »).
- **Règle** : après une livraison, arrêter le serveur avant de relancer. N'arrêter que le processus que l'on a soi-même démarré.
- **Source** : `TESTEUR/captures/05_lancer.png`, `TESTEUR/captures/lanceur_err.txt`, `run_studio.py`.

## Ne pas modifier l'application pendant qu'elle sert

- **Risque** : pendant un contrôle, ou quand l'application est ouverte chez l'utilisateur, les fichiers de `web/` modifiés sont servis aussitôt alors que le serveur garde l'ancien code : le contrôle ne porte plus sur une version définie, et l'écran de l'utilisateur peut casser.
- **Règle** : travailler dans une copie d'atelier (`CODEUR/atelier/studio/`, sans `donnees/`), essayer sur un autre port (4199), puis faire intégrer par le chef de projet.
- **Source** : `CODEUR/brief_tranche4.md` (ne rien modifier pendant le contrôle), `CODEUR/brief_tranche6.md` (copie d'atelier).

## `--start-maximized` sans effet sur Edge en mode application

- **Symptôme** : fenêtre de 1920x1080 non maximisée, les 48 pixels du bas sous la barre des tâches.
- **Correction** : `run_studio.py` ouvre la fenêtre avec `--window-position=0,0`, puis la replace sur le dernier écran choisi (écran principal par défaut) et la maximise par l'API Windows (`ecrans.placer`). Le sélecteur **Écran** de l'en-tête déplace la fenêtre sur l'écran cliqué et mémorise ce choix dans `donnees/ecran.json`. Constatée au contrôle de la tranche 3 pour l'agrandissement.
- **Règle** : contrôler la position de la vraie fenêtre ; une capture de navigateur sans fenêtre ne montre pas ce défaut.
- **Source** : `TESTEUR/bilan_tranche1_2.md` (défaut G2).

## Un lanceur qui rend la main n'est pas un jeu terminé

- **Symptôme** : « terminé sans erreur » affiché alors que le jeu tourne, second lancement possible.
- **Correction** : `outils/studio/groupe.py` suit le processus et ses descendants ; l'état final dit « résultat non vérifié ».
- **Source** : `TESTEUR/bilan_tranche1_2.md` (défaut G1).

## Un lanceur peut réécrire des fichiers du projet

- **Constat** : `run_game.py` de Jeu pour Nino recopie `game_art` dans `game` avant de lancer.
- **Décision** : le registre lance Godot directement sur `game`.
- **Règle** : lire un lanceur avant de l'inscrire dans `projets.json` ; un bouton « Lancer » ne doit pas modifier le projet.
- **Source** : champ `note` de l'entrée `nino_2d` de `outils/studio/projets.json` ; `run_game.py` non relu pour cette page.

## Projets qui sollicitent un modèle local

- **Constat** : IA_Life sollicite un LLM local (Ollama). Ses boutons sont désactivés.
- **Règle** : avant d'activer les boutons d'un projet, chercher s'il appelle Ollama ou un autre moteur GPU ; si oui, le contrôler au regard de la règle GPU (portail VertIA ou jeton).
- **Commandes prévues pour IA_Life** : `python run.py` et `python tools/run_manual_checks.py`.
- **Lecture du TESTEUR, rien exécuté** : avec les réglages par défaut, `run.py` n'appelle pas Ollama (une configuration enregistrée n'a pas été examinée) ; `run_manual_checks.py` ferait très probablement une requête réelle. Ne pas l'activer hors portail GPU.
- **Source** : `outils/studio/projets.json`, `TESTEUR/bilan_tranche5_tests_projets.md`.

## Des tests qui écrivent chez l'utilisateur

- **Constat** : les tests de Jeu pour Nino 2D écrivent la sauvegarde du jeu (`user://meta_state.json`) ; ceux de Jeux_2D_Auto_Claude suppriment et réécrivent des sauvegardes et points de contrôle suivis par git. Ceux de Nuit Cendrée laissent de petits fichiers de test qui s'accumulent.
- **Règle** : avant d'activer un bouton « Tester », vérifier ce que les tests écrivent. Un code de retour 0 ne dit rien sur ce point.
- **Méthode du TESTEUR** : travailler sur une copie du projet, rediriger `APPDATA` vers un dossier vide, y placer des fichiers témoins à la place des sauvegardes, comparer leur contenu et l'état git avant et après.
- **Source** : `TESTEUR/bilan_tranche5_tests_projets.md`, `TESTEUR/bilan_ecritures_tests.md`.

## Deux agents sur le même port d'essai

- **Symptôme** : les requêtes d'un agent arrivent au serveur de l'autre, et chacun croit essayer sa propre version.
- **Cause** : le port 4199 était donné au CODEUR comme au TESTEUR.
- **Règle** : un port d'essai par agent, inscrit dans son brief ; vérifier que le port est libre avant de démarrer.
- **Source** : `TESTEUR/bilan_tranche6.md` (« Requêtes du CODEUR sur 4199 », sans effet ce jour-là), session chef de projet.

## Godot et les fichiers `.import` voisins

- **Symptôme** : un `.gltf` issu d'un projet Godot, chargé à l'exécution, produit des erreurs de textures introuvables.
- **Cause** : Godot consulte le fichier `.import` voisin et cherche le cache d'import du projet d'origine.
- **Correction** : la visionneuse embarque en mémoire les fichiers liés au `.gltf` avant de le charger (non constatée au contrôle).
- **Source** : `outils/studio/visionneuse/main.gd`, `TESTEUR/bilan_tranche6.md`.

## « Licence trouvée » n'est pas « licence libre »

- **Constat** : à la tranche 6, la pastille « trouvée » signifiait qu'un fichier de licence citait l'asset ; des bras non commerciaux (CC BY-NC-SA) la portaient.
- **Correction** : classement libre, restreint, à vérifier, inconnue (tranche 7, non constatée). Il reste un tri par mots-clés.
- **Source** : `TESTEUR/bilan_tranche6.md`, `outils/studio/assets.py`.

## Une copie hors git fait échouer un test

- **Symptôme** : dans un miroir du code hors dépôt, ou non suivi, `test_version` échoue alors que le code est correct.
- **Cause** : la version est lue par git sur le dossier lui-même ; sans commit, la réponse est vide.
- **Règle** : distinguer cet échec d'une régression, et rejouer les tests dans `outils/studio/` après intégration.
- **Source** : `outils/studio/etat.py`, `outils/studio/tests/test_tranche2.py`.

## Lancements d'essai : toujours sur l'écran 3

- **Consigne de l'utilisateur** (2026-12-17, transmise par la session chef de projet) : toute application ou tout jeu lancé par un agent s'ouvre sur l'écran 3 (`\\.\DISPLAY3`, x de 1920 à 3839), jamais sur le principal (x de 0 à 1919).
- **Piège** : `run_studio.py` demande la position `0,0` puis replace C-Studio sur le dernier écran choisi (écran principal par défaut) ; les jeux lancés depuis l'application sont mis en plein écran sur l'écran principal (`preparation.placer_le_jeu` sans écran explicite), et la visionneuse Godot ne reçoit aucune position. Le sélecteur **Écran** de l'en-tête ne déplace que C-Studio. Un lancement tel quel ne respecte donc pas la consigne.
- **Règle** : avant de lancer, prévoir le placement sur l'écran 3 (position à x = 1920 ou plus), puis relever la position réelle de la fenêtre. À défaut de placement possible, ne pas lancer et le signaler.
- **Source** : `run_studio.py`, `outils/studio/ecrans.py`, `outils/studio/preparation.py`, `outils/studio/routes_assets.py`, `outils/studio/web/ecrans.js`. Aucun placement sur l'écran 3 essayé par la documentation.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Sous-onglet Orchestrateur](appli_studio_orchestrateur.md)
- [Godot lancé depuis Python sous Windows](godot_chemin_path_windows.md)
