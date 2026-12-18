# Hook de /close — zone studio_jeux

## Fin

Fermeture des fenêtres obsolètes (demande de l'utilisateur du 2026-12-18). S'exécute après le commit. Non bloquant : un échec est signalé en une ligne.

1. Lancer `python run_systeme.py obsoletes` : liste numérotée des fenêtres du périmètre de studio_jeux que plus aucune session « à rouvrir » n'utilise (terminaux et fenêtres VS Code dont la session est terminée ou marquée « non » dans le relevé). Ne propose jamais la fenêtre de la session qui clôt, une session d'un autre projet, une session à rouvrir, C-Studio, ni une fenêtre dont le titre est partagé (le titre ne dit plus laquelle). Liste vide : ne rien dire.
2. Sinon, présenter la liste en une ligne par fenêtre et demander à l'utilisateur laquelle fermer (une question : tout fermer, certaines, aucune). Fermer une fenêtre termine la session qu'elle porte : sans accord explicite de l'utilisateur, ne rien fermer.
3. Sur accord : `python run_systeme.py fermer <numéros|tous>`. La fermeture est polie (demande de fermeture de la fenêtre, jamais un arrêt de processus) ; une fenêtre qui reste ouverte attend une confirmation de l'utilisateur, ne pas insister. Rapporter dans le bilan les fenêtres fermées et celles restées ouvertes.
4. Faire ensuite `python run_systeme.py relever` pour que le relevé reflète les fenêtres restantes, puis ne rien changer d'autre : le relevé et son choix « rouvrir » appartiennent à l'utilisateur.
