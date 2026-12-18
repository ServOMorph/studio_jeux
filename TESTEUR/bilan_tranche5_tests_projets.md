# Bilan — tranche 5 et tests des autres projets (2026-12-17, 12:39-12:45)

## À traiter en premier : deux boutons « Tester » touchent des sauvegardes
Ne pas cliquer sur Tester pour ces deux jeux dans l'application ouverte.

- **Jeu pour Nino (2D)** : la suite GUT écrit `user://meta_state.json`, la sauvegarde du jeu. Constaté en isolant `APPDATA` : le fichier est créé par les tests. Lancés sans isolation (cas du bouton), ils écraseraient `%APPDATA%\Godot\app_userdata\CoreDive Challenge\meta_state.json` (actuellement daté du 2026-09-13).
- **Jeux_2D_Auto_Claude** : les tests suppriment puis réécrivent `src/data/saves/autosave.json` et réécrivent les points de contrôle, fichiers suivis par git. Constaté sur la copie.
- Correctif possible : retirer la commande `tester` de ces deux entrées de `projets.json`, ou lancer les tests sur une copie / avec `APPDATA` redirigé.

## Tests des projets
Lancés un à la fois sur des copies (dossier temporaire), `APPDATA` redirigé pour les deux Godot, pytest avec `-p no:cacheprovider`. Les projets d'origine sont inchangés (`journaux_tests/etat_avant.txt` et `etat_apres.txt` identiques).

| Projet | Code | Durée | Résultat |
|--------|------|-------|----------|
| Jeu pour Nino 2D (GUT 9.5.0) | 0 | 5 s | 5 scripts, 49 tests, 49 réussis, 113 assertions |
| CoreDive 3D | 0 | 4 s | règles 1243 réussis / 0 échec ; interface 79 / 0 |
| Ponganoid_v6 | 0 | 11 s | 158 réussis |
| Jeux_2D_Auto_Claude | 0 | 4 s | 91 réussis, 2 ignorés |

Journaux complets : `TESTEUR/journaux_tests/`. CoreDive : aucune sauvegarde créée dans le dossier isolé.

## IA_Life (lecture seule, rien exécuté)
- `run.py` lance le jeu complet ; le décideur par défaut est `automate`, aucun argument ne le change. Pas d'appel Ollama avec les réglages par défaut (une configuration choisie dans le jeu ou persistée n'a pas été examinée). Le jeu fenêtré utilise le GPU pour le rendu.
- `tools/run_manual_checks.py` lance `run_manual_checks.gd`, qui crée des personnages `llm_survie` avec le vrai moteur Ollama (`127.0.0.1:11434`, `gemma3:1b`) et appelle `_physics_process` sur au moins l'un d'eux : **une requête réelle à Ollama est probable** (déduit du code, non observé). Ne pas l'activer hors portail GPU.

## Tranche 5 (instance isolée sur 4199, données dans un dossier temporaire)
pytest : 32 passed in 8.50s. Aucune requête d'écriture envoyée.

Constaté en 1920x1040 et 1920x1001 :
- Chat replié : huit jeux sans défilement, quatre par ligne, aucun titre coupé.
- Pastilles de priorité et statut, cases non modifiables, aucun marqueur brut sur la fiche Nuit Cendrée.
- États accentués sur la page Équipe ; version « 17/12/2026 (aa2e420) » visible.
- Case « Lire les réponses » lisible ; texte du bouton « Enregistrer le retour » centré.

Mineur : chat ouvert (état au démarrage), trois cartes par ligne et défilement (LoomKeeper, PixelArt).
Non contrôlé : message d'erreur lisible du portail (aurait demandé un nouvel appel à VertIA).

Serveur 4199 arrêté. Serveur et fenêtre du port 4100 non touchés ; aucun fichier créé dans `outils/studio/donnees/`.
