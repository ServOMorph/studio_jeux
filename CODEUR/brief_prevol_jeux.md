# Brief : contrôle de pré-vol du lancement des jeux (E7)

Règles communes : aucun commit, aucune installation, aucun accès web, aucun secret, aucune suppression de fichier existant, ne touche pas au port 4100 ni à `outils\studio` sauf mention contraire, n'arrête aucun programme que tu n'as pas lancé. Racine : `D:\ServOMorph\studio_jeux`.

## But
Créer `TESTEUR/prevol_jeux.py` : script Python (bibliothèque standard) qui vérifie, **sans lancer aucun jeu ni ouvrir aucune fenêtre**, que chaque jeu déclaré dans `outils/studio/projets.json` (clé `projets`, champs `id, nom, dossier, moteur, lancer, tester, image, note`) a tout ce qu'il faut pour démarrer.

## Périmètre d'écriture
`TESTEUR/prevol_jeux.py`, `TESTEUR/tests/test_prevol_jeux.py`, `TESTEUR/prevol/` (rapports). Les dossiers des jeux sont en **lecture seule** : n'y écris rien, n'y lance rien.

## Contrôles par jeu
- dossier présent ; commande `lancer` non vide (sinon « non lançable », avec la `note`) ;
- premier mot de la commande trouvable (chemin absolu existant, ou `shutil.which`) ;
- chaque argument qui ressemble à un fichier (`.py`, `.exe`, `.godot`, ou chemin relatif existant attendu comme `run.py`, `main.py`, `../../run_coredive.py`) existe, résolu depuis le dossier du jeu ; pour `--path <dossier>`, le dossier contient `project.godot` ;
- pour un script Python de lancement : `python -m py_compile` vers un dossier temporaire (ne pas écrire de `__pycache__` dans le jeu : utiliser `compile(open(...).read(), nom, 'exec')`) ;
- image de la carte : si `image` est renseignée, le fichier existe sous `outils/studio/web/img` (chercher aussi ailleurs sous `outils/studio/web`), sinon le signaler.
- Résultat par jeu : « prêt », « non lançable (voulu) », « en défaut » avec la raison.

## Sorties
`python TESTEUR/prevol_jeux.py` affiche un tableau texte et écrit `TESTEUR/prevol/dernier.md` ; code de sortie 1 si un des jeux `nuit_cendree`, `coredive_3d`, `ponganoid_v6`, `nino_2d` est en défaut. Option `--projets <fichier>` pour les tests.

## Tests
pytest avec des faux projets dans un dossier temporaire : jeu prêt, dossier absent, script absent, commande vide, exécutable introuvable, `--path` sans `project.godot`, erreur de syntaxe dans le script. Lance `python -m pytest TESTEUR/tests/test_prevol_jeux.py -q` puis le script sur le vrai fichier. Rapport final : tests réussis, tableau obtenu, ce qui n'est pas contrôlé (le lancement réel).

## Reprise
Une première exécution de ce brief a été interrompue en cours de route. Commence par regarder ce qui existe déjà dans le périmètre d'écriture (fichiers créés ou partiellement modifiés), garde ce qui est correct, puis termine le travail.
