---
description: Lance, suit et clôt les agents du studio (sessions Claude en fenêtre, agents délégués opencode) avec le moins d'étapes possible
argument-hint: "lancer <quoi> | clore <qui> | etat | relancer"
---

# /agent_studio lancer | clore | etat | relancer

Outils : `python run_agents.py` (racine), registre `_docs/agents_permanents.json`, lanceur délégué `_codex/run_opencode.ps1`, `ListAgents`, `SendMessage`. Lire l'horloge (`date +%H:%M`) avant chaque ligne de journal.

## etat
1. `ListAgents`, puis `python run_agents.py --liste`.
2. Rendre en 6 lignes au plus : agents permanents présents, absents, sessions de tranche en cours, délégations opencode ou Codex en cours (tâches de fond de la session).

## relancer
Suivre `_contexte/on_start.md`, section « Post-synthèse » : agents actifs du registre absents de `ListAgents`, quota contrôlé d'abord.

## lancer <quoi>
1. **Choisir l'exécutant**, dans cet ordre, et l'annoncer en une ligne :
   - texte court et répétitif sans donnée sensible (message de commit, résumé de journal, tri de messages, données de test) : LLM local par le portail VertIA, `python D:\ServOMorph\VertIA_v3\vertia_gen.py capacites` pour lire la capacité de texte disponible, puis `python D:\ServOMorph\VertIA_v3\vertia_gen.py <capacité> --session <session déclarée dans vram_lock.py> --prompt "<texte>"` ; 20 appels ou plus : un seul jeton GPU pour le lot. Jamais d'Ollama lancé hors portail. Si le portail ne répond pas, si la session n'est pas déclarée ou si une génération d'image ou de musique attend : passer à l'exécutant suivant et le dire ;
   - tâche de code bornée, sans décision de conception : agent délégué opencode (ne coûte pas de quota Claude). Ses permissions (`opencode.json`) ne lui laissent lancer que `pytest`, `node --check` et `py_compile` : tout serveur d'essai, script ou contrôle Playwright demandé dans le brief reste à lancer par la session ;
   - agent permanent du registre : `python run_agents.py --seulement <id>` ;
   - tâche qui demande du jugement ou plusieurs lots : session Claude en fenêtre, modèle `sonnet` par défaut ; `opus` ou un autre modèle seulement si l'utilisateur le nomme.
2. **Écrire le brief** dans `CODEUR/brief_<sujet>.md` (jamais un nom déjà pris : vérifier avec `ls` avant d'écrire). Il contient : la demande de l'utilisateur mot pour mot, le dossier d'écriture unique, les fichiers à lire d'abord, ce qui est à livrer, les tests, les interdits (commit, push, installation, réseau, arrêt de l'appli, `CLAUDE.md`, réglages), le rapport attendu et la commande de déclaration d'activité.
3. **Lancer** :
   - opencode : créer l'atelier par `python -c "import run_agents; print(run_agents.creer_atelier('<nom>'))"` (copie de `outils/studio` sans caches ni captures, refusée si l'atelier existe), puis `powershell -NoProfile -ExecutionPolicy Bypass -File _codex/run_opencode.ps1 -Brief <brief> -Name <nom>` en tâche de fond, entrée fermée (`< /dev/null`) ;
   - session Claude : `python run_agents.py --nom "<NOM en clair>" --modele <modèle> --atelier <nom> --consigne "Lis <chemin absolu du brief> et applique-le. Commence par les lectures demandees, puis annonce-toi a la session Studio Jeux par SendMessage."` (consigne sans apostrophe ni accent).
4. **Constater** : pour une session, son annonce par `SendMessage` ou sa présence dans `ListAgents` sous deux minutes ; sinon lire sa fenêtre (`console_distante.py lire <pid>`) et ne rien valider sans accord. Pour opencode : la première ligne du `log.txt` de son dossier `_codex/runs/` après 45 secondes (un journal qui ne contient que « Reading additional input from stdin » signale un lancement bloqué).
5. **Tracer** : une ligne au journal, une ligne dans la Boîte d'entrée de `roadmap_dynamique.md` si la demande n'y est pas, et prévenir le pilote si l'agent écrit dans un atelier à intégrer.

## clore <qui>
1. Envoyer à l'agent, par `SendMessage` avec `notify_when_idle` : « Clôture demandée : termine l'étape en cours sans en commencer une autre ; écris dans ton fichier de livraison ou ton journal ce qui est fait (avec les contrôles réellement lancés), ce qui reste et les points ouverts ; déclare ton activité à "termine" ; réponds-moi en cinq lignes, puis arrête-toi. »
2. À sa réponse : relayer le résultat au pilote s'il y a un atelier à intégrer ; noter au journal ; passer `actif` à `false` dans le registre seulement si l'utilisateur veut qu'il ne soit plus relancé.
3. Une zone du projet (design, recherche, codeur, testeur, documentation) se clôt par son propre `/close`, que l'utilisateur lance dans la fenêtre de l'agent : le lui signaler, ne pas le taper à sa place sans accord.
4. Ne jamais fermer une fenêtre ni arrêter un processus que cette session n'a pas lancé. Un agent délégué opencode ou Codex lancé par cette session s'arrête par `TaskStop` sur sa tâche de fond.
5. Les ateliers d'un agent clos restent en place : leur rangement passe par l'agent de maintenance.
