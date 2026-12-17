# Brief : sauvegarde de reprise automatique de l'équipe

## But
Créer `outils/bureau/reprise.py` : un script Python (bibliothèque standard seulement) qui écrit un instantané de l'état du studio pour pouvoir reprendre le travail exactement où il en était après une coupure. Aucun appel à un modèle, aucun réseau hors `127.0.0.1`.

## Périmètre
Tu n'écris que : `outils/bureau/reprise.py`, `outils/bureau/tests/test_reprise.py`. Tu ne modifies aucun autre fichier, ne fais aucun commit, n'installes rien. Racine du projet : `D:\ServOMorph\studio_jeux`.

## Commandes
- `python outils/bureau/reprise.py ecrire` : écrit `_contexte/reprises/reprise_AAAAMMJJ_HHMMSS.md` et recopie le même contenu dans `_contexte/reprises/derniere.md` ; ne garde que les 30 instantanés les plus récents (supprime les plus anciens `reprise_*.md` de ce dossier uniquement) ; affiche le chemin écrit.
- `python outils/bureau/reprise.py boucle --minutes 15` : appelle `ecrire` tout de suite puis toutes les N minutes (minimum 5), jusqu'à interruption clavier.
- `python outils/bureau/reprise.py lire` : affiche `derniere.md`, ou « Aucune reprise enregistrée. ».
- Option commune `--racine <dossier>` (par défaut : deux niveaux au-dessus du dossier du script) pour les tests.

## Contenu de l'instantané (sections Markdown, dans cet ordre)
1. Titre avec date et heure locales.
2. « Quotas » : résultat de `GET http://127.0.0.1:4000/api/quotas` (délai 3 s) résumé en une ligne par service (nom, niveau, pourcentages) ; en cas d'échec : « quotas indisponibles ».
3. « Git » : branche, dernier commit (`git log -1 --oneline`), sortie de `git status --short` limitée à 60 lignes (dire combien sont omises).
4. « Roadmap » : sections « En cours » et « À faire » de `roadmap_dynamique.md` recopiées telles quelles (titres `## ` contenant ces mots, sans tenir compte de la casse), limitées à 40 lignes chacune ; fichier absent : le dire.
5. « Agents » : pour chaque entrée de `_docs/agents_permanents.json` (liste d'objets `id, nom, dossier, actif` ; accepter aussi un objet avec une clé `agents`), les 5 dernières lignes de `<dossier>/_contexte/journal_session.md` si le fichier existe, sinon « pas de journal ». Mettre en premier les lignes contenant « REPRISE » (la dernière trouvée dans le fichier), puis les 5 dernières.
6. « Délégations » : les 8 sous-dossiers les plus récents de `_codex/runs` (par nom décroissant), avec « rapport présent » ou « rapport absent » selon l'existence de `rapport.md`.
7. « Point de reprise général » : contenu de `_contexte/reprise_equipe.md` s'il existe.
Chaque lecture est protégée : une source absente ou illisible donne une ligne explicite, jamais une exception. Lecture en UTF-8 avec `errors="replace"`. Écriture atomique (fichier temporaire puis `os.replace`).

## Tests (`outils/bureau/tests/test_reprise.py`, pytest, dossier temporaire via `--racine`, aucun accès réseau réel : la fonction de quotas doit être remplaçable par monkeypatch)
- `ecrire` sur une racine vide : fichier créé, toutes les sections présentes avec leurs messages d'absence.
- Racine garnie : roadmap, registre à 2 agents dont un sans journal, journal contenant une ligne REPRISE ancienne suivie de 10 lignes : la ligne REPRISE figure.
- Rotation : 35 écritures (noms forcés distincts) laissent 30 `reprise_*.md` plus `derniere.md`.
- `lire` sans fichier et avec fichier.
- `boucle --minutes 1` refusée (code de sortie non nul).

## Rendu
Lance `python -m pytest outils/bureau/tests -q` et `python outils/bureau/reprise.py ecrire` (racine réelle), puis écris dans ton rapport : fichiers créés, nombre de tests réussis, chemin de l'instantané écrit, ce qui n'a pas été contrôlé.

## Reprise
Une première exécution de ce brief a été interrompue en cours de route. Commence par regarder ce qui existe déjà dans le périmètre d'écriture (fichiers créés ou partiellement modifiés), garde ce qui est correct, puis termine le travail.
