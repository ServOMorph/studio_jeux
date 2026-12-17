# Hook de /start — zone studio_jeux

## Post-synthèse

Relance des agents permanents du studio (demande de l'utilisateur du 2026-12-17). Non bloquant : un échec est signalé en une ligne.

1. Appeler `ListAgents` et relever les sessions déjà présentes.
2. Lire `python run_agents.py --liste` : les agents « actif » du registre `_docs/agents_permanents.json`.
3. Pour chaque agent actif dont le nom figure déjà dans `ListAgents`, ajouter son identifiant à la liste `--sauf` : une session présente n'est jamais doublée.
4. Lire `~/.codex/etat_rythme.json` (niveau `claude`, valable 20 minutes). Si le niveau vaut `ARRETER` ou `RESERVE`, ou si le fichier est périmé ou illisible : ne rien relancer, le dire en une ligne et demander à l'utilisateur s'il veut relancer malgré ce niveau (consigne de VibeObs du 2026-12-17). Sinon lancer `python run_agents.py --sauf <identifiants présents>` (chaque agent s'ouvre dans une nouvelle fenêtre PowerShell).
5. Deux minutes plus tard, constater par `ListAgents` quels agents sont arrivés ; signaler les absents en une ligne (fenêtre bloquée sur une validation : la lire avec `console_distante.py`, ne rien valider sans accord).
6. Relancer l'écoute du chat de l'appli si l'appli tourne : `python outils/studio/chat_session.py attendre` en tâche de fond.
7. Lire `_contexte/reprises/derniere.md` (instantané automatique) et `_contexte/reprise_equipe.md`, puis relancer la sauvegarde si elle ne tourne pas : `python outils/bureau/reprise.py boucle --minutes 15` en tâche de fond.
8. Quotas (règle de `.claude/memory.md`, « Quotas Claude et réinitialisation Fable ») : sous niveau `RESERVE` ou `ARRETER`, le travail Claude se fait en Fable et les agents Sonnet restent en pause ; les délégations opencode partent avec `-Model opencode-go/deepseek-v4.1-flash`, entrée fermée (`< /dev/null`).

