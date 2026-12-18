# IA_Life avant réactivation dans projets.json, 2026-12-17

Lecture du code seule (D:\ServOMorph\IA_Life, commit 289460ef). Rien lancé, rien copié, rien écrit dans le projet.

## Bloquant : la commande de test appelle Ollama

tools/run_manual_checks.gd, `_test_survie_no_automatic_pickup_or_meal` : le personnage « llm_survie » garde son moteur Ollama réel et le test appelle `_physics_process(0.016)`. Chaîne : character.gd:384 `_apply_survie_decision` -> llm_survie_turns.gd `step` / `_start_turn` -> llm_survie_ollama_backend.gd `request` -> HTTP POST vers 127.0.0.1:11434 (gemma3:1b).

Non vérifié (rien exécuté) : si la requête atteint Ollama avant la fin du test. Si le service tourne, le modèle peut être chargé sur le GPU hors portail.

Correctif suggéré (IA_Life, hors de mon périmètre) : dans ce test, poser `set_survie_backend(LLMSurieMockBackend.new())` avant `_physics_process`.

## Lancement (`python run.py`)

Pas d'appel trouvé sur le chemin par défaut : décideur « automate », aucune configuration d'environnement IA_LIFE définie dans ma session, logs/game_config.json sans choix de décideur. Constat de lecture, non exécuté.

## Écritures

Le projet écrit dans res://logs (donc dans le dossier du projet, pas dans APPDATA) : game_config.json, journaux, dev_checklist_state.json.
