# Brief : documentation de C-Studio à jour (E11)

Règles communes : aucun commit, aucune installation, aucun accès web, aucun secret, aucune suppression de fichier existant, ne touche pas au port 4100 ni à `outils\studio` sauf mention contraire, n'arrête aucun programme que tu n'as pas lancé. Racine : `D:\ServOMorph\studio_jeux`.

## But
Mettre à jour la documentation de l'application sous `DOCUMENTATION/` (dossiers `10_concepts`, `20_guides`, `30_decisions`, `40_specs`, catalogue `INDEX.md`).

## Périmètre d'écriture
Uniquement les fichiers `.md` sous `DOCUMENTATION/` (sauf `DOCUMENTATION/agent_role.md` et `DOCUMENTATION/_contexte/`, interdits). Tout le reste du dépôt est en lecture seule.

## Travail
1. Lis `DOCUMENTATION/INDEX.md` et les guides existants pour reprendre leur forme et leur ton.
2. Pour chaque onglet réellement présent dans l'appli (liste : dictionnaire `PAGES` de `outils/studio/serveur.py` et boutons de `outils/studio/web/index.html`), vérifie qu'un guide existe dans `20_guides`. Écris les guides manquants (au moins : Consoles, Titrage, Vidéos, R&D, Orchestrateur avec la vue Monde et les agents permanents, Manette, vitesses et mode « repère 5 h », chat et bouton Urgent, overlays), d'après le **code lu** (`outils/studio/*.py`, `outils/studio/web/*.js`, `outils/bureau/overlays.py`). Un guide = à quoi sert l'onglet, ce qu'on y voit, ce qu'on peut y faire pas à pas, limites connues. N'invente aucune fonction : ce que tu n'as pas trouvé dans le code, ne l'écris pas.
3. Remplace l'ancien nom de l'application « Studio Jeux » par « C-Studio » dans les fichiers de `DOCUMENTATION/` **quand il désigne l'application** ; garde « Studio Jeux » quand il désigne le projet, le dépôt ou la session.
4. Mets `INDEX.md` à jour : une ligne par document, dans le format existant.

## Rendu
Rapport final : fichiers créés, fichiers modifiés, nombre de remplacements du nom, onglets pour lesquels le code ne t'a pas permis d'écrire un guide sûr.

## Reprise
Une première exécution de ce brief a été interrompue en cours de route. Commence par regarder ce qui existe déjà dans le périmètre d'écriture (fichiers créés ou partiellement modifiés), garde ce qui est correct, puis termine le travail.
