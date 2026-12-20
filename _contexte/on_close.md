# Hook de /close — zone studio_jeux

## Fin

Fermeture des fenêtres obsolètes (demande de l'utilisateur du 2026-12-18). S'exécute après le commit. Non bloquant : un échec est signalé en une ligne.

1. Lancer `python run_systeme.py obsoletes` : liste numérotée des fenêtres du périmètre de studio_jeux que plus aucune session « à rouvrir » n'utilise (terminaux et fenêtres VS Code dont la session est terminée ou marquée « non » dans le relevé). Ne propose jamais la fenêtre de la session qui clôt, une session d'un autre projet, une session à rouvrir, C-Studio, ni une fenêtre dont le titre est partagé (le titre ne dit plus laquelle). Liste vide : ne rien dire.
2. Sinon, présenter la liste en une ligne par fenêtre et demander à l'utilisateur laquelle fermer (une question : tout fermer, certaines, aucune). Fermer une fenêtre termine la session qu'elle porte : sans accord explicite de l'utilisateur, ne rien fermer.
3. Sur accord : `python run_systeme.py fermer <numéros|tous>`. La fermeture est polie (demande de fermeture de la fenêtre, jamais un arrêt de processus) ; une fenêtre qui reste ouverte attend une confirmation de l'utilisateur, ne pas insister. Rapporter dans le bilan les fenêtres fermées et celles restées ouvertes.
4. Faire ensuite `python run_systeme.py relever` pour que le relevé reflète les fenêtres restantes, puis ne rien changer d'autre : le relevé et son choix « rouvrir » appartiennent à l'utilisateur.

## Fin — fermeture complète (sur demande de l'utilisateur)

Ajout du 2026-12-18. Ne s'exécute que si l'utilisateur demande de fermer aussi les agents et C-Studio (question distincte, une seule, après l'étape 4 ci-dessus). Sans accord explicite : rien ne se ferme.

5. Fenêtres des sessions « à rouvrir » (agents en terminal, VS Code dont DESIGN) : noter le choix « rouvrir » de chaque entrée (`python run_systeme.py voir`), passer les entrées concernées à « non » (`choisir <n> non`, jamais la session qui clôt), relancer `obsoletes`, puis `fermer tous` sur accord. Remettre ensuite exactement les choix notés (`choisir <n> oui`) pour que le prochain `/start` rouvre ces sessions, puis `relever`.
6. Fenêtres de terminal restantes de studio_jeux dont le titre est partagé (doublons d'un même agent, titre générique comme « Chargement du contexte de zone ») : lister par `bureau.fenetres()` (sortie en UTF-8), n'ajouter à la fermeture que celles dont le titre nomme sans ambiguïté un agent de studio_jeux (par exemple « Roadmap studio_jeux au 23 décembre ») ; pour un titre générique pouvant venir d'un autre projet, demander à l'utilisateur avant. Fermeture polie (WM_CLOSE) puis contrôle de la liste.
7. C-Studio en dernier : `python outils/bureau/prevenir_fermeture.py "<raison>" 120` (code 0 requis, sinon ne pas fermer), puis `curl http://127.0.0.1:4100/api/taches` sans `"etat":"en_cours"` ; fermer la fenêtre (WM_CLOSE sur le titre « C-Studio ») puis arrêter le serveur `outils/studio/serveur.py` par son pid ; contrôler que le port 4100 ne répond plus.
8. Journaliser la fermeture dans `_contexte/journal_session.md` et indiquer dans le bilan les fenêtres fermées, celles restées ouvertes et les choix « rouvrir » restaurés. La fenêtre de la session qui clôt reste ouverte sauf demande expresse.
