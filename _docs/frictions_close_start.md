# Frictions /close et /start — Studio Jeux (2026-12-17)

Proposition à valider ou modifier par VibeObs. Aucune commande modifiée. Constats tirés de `close.md`, `start.md`,
`CLAUDE.md` et de l'état réel du 2026-12-17 (journal 129 lignes, roadmap 119 lignes, 27 chemins non commités).
Les hypothèses sont marquées « hyp. ». Classement : du plus coûteux au moins coûteux.

## 1. Étapes 3 et 12 : tout le journal est relu puis « reporté » ligne à ligne
- Constat : `close.md` étape 3 (synthèse < 25 lignes) et étape 12 (« chaque ligne du journal est reportée dans la synthèse,
  `signals.md` ou `contexte.md` »). `journal_session.md` : 129 lignes, dont environ 60 lignes « action » ou « fichier » qui
  sont des événements finis (tranche livrée, commit, redémarrage) et déjà dans `git log`.
- Conséquence : lecture complète deux fois, report de dizaines de lignes sans valeur, synthèse qui perd de toute façon l'essentiel.
- Modification : étape 12, remplacer la phrase par « chaque ligne `décision` est reportée (contexte, signals ou archive) ; une
  ligne `action` n'est reportée que si elle est ouverte ; une ligne `fichier` n'est reportée que si le fichier n'est pas dans
  un commit (`git log`) ». Étape 3 : « lire le journal une seule fois, ne pas le relire à l'étape 12 ».
- Risque : une action ouverte rédigée comme événement (« à faire par l'utilisateur », ligne 9) serait oubliée ; garder le mot
  « ouverte » comme critère et le faire écrire ainsi par les sessions.

## 2. Étape 13 : commit en conflit avec les autres sessions, journal vidé en bloc
- Constat : `git add <dossier>/_contexte/ CHANGELOG.md [autres fichiers modifiés identifiés]` ; « préférer un commit
  légèrement trop large » contredit « ne pas inclure de fichiers sans lien avec la session » (aucun critère de « lien »).
  `git status` du jour : `roadmap_dynamique.md`, `tests_manuels.md`, `.claude/zones.md` modifiés ; `CODEUR/`, `RECHERCHE/`,
  `TESTEUR/`, `_codex/` non suivis. Le pilote commit en parallèle (journal : 740925b). Dernier puce de l'étape 13 : vider tout
  le journal après le commit.
- Conséquence : soit `roadmap_dynamique.md`, `_docs/archives/` et `tests_manuels.md` restent hors commit (état de suivi perdu
  si le disque tombe), soit on embarque le travail d'autres sessions (commit « trop large »). Vider le journal en bloc efface
  les lignes écrites par une autre session pendant la clôture (hyp. : plusieurs sessions écrivent dans ce journal ; lignes 64,
  95, 115 relatent des actions du pilote, auteur non établi).
- Modification : étape 13, remplacer « autres fichiers modifiés identifiés » par une liste explicite : `_contexte/`,
  `CHANGELOG.md`, `README.md`, `roadmap*.md`, `_docs/archives/roadmap_dynamique_fait.md`, `tests_manuels.md`, plus les fichiers
  que le journal cite en `fichier`. Tout autre chemin modifié ou non suivi est classé « autre session » et listé à l'étape 15,
  jamais ajouté. Supprimer la phrase « préférer un commit légèrement trop large ». Journal : noter N = nombre de lignes lues à
  l'étape 3 ; après le commit, retirer seulement les N premières lignes (`tail -n +N+1`), jamais le fichier entier.
- Risque : un fichier légitime oublié de la liste reste en résidu visible à l'étape 15 (perte nulle, rattrapage au close suivant).

## 3. Étapes 7, 6-bis, 9-ter : jusqu'à trois arrêts interactifs pendant une clôture
- Constat : 6-bis (question artifacts), 7 (confirmation documentation), 9-ter (« Travailler maintenant sur les améliorations ? »).
  Aucun mode de clôture minimal. L'utilisateur a décidé le 2026-12-17 (journal, 17:08) que Fable ralentit pour laisser le temps
  d'un « /close bien propre » sous contrainte de quota.
- Conséquence : une clôture lancée avec peu de quota consomme des tours et peut s'arrêter à mi-parcours, journal non vidé.
- Modification : ajouter un argument `--rapide` (start.md a déjà `--complet`) : exécute 1-6, 13, 15 ; saute 6-bis, 7, 8, 9 (bump),
  9-ter ; chaque étape sautée écrit une ligne `à faire au prochain /close : <étape>` dans `signals.md` (contexte chaud). Hors mode
  rapide : regrouper les trois questions en un seul bloc posé juste après l'étape 3, défaut « non ».
- Risque : README et CHANGELOG en retard d'un close ; accepté car rattrapé et consigné.

## 4. Double (triple) tenue des tâches : signals, roadmap dynamique, tests_manuels
- Constat : `CLAUDE.md` « Roadmap dynamique » : `roadmap_dynamique.md` est « la seule liste des tâches ». `close.md` étape 4
  impose pourtant une action complète (`fait quand`, `réf`) dans `signals.md`. État réel : `signals.md` porte l'arrêt du suivi
  Tableau de bord, la veille d'outils, `vram_lock.py`, CoreDive F et G, qui figurent aussi dans « En attente de moi » de la
  roadmap ; les 2 actions P1 duel dupliquent `tests_manuels.md`. « Suite du développement » (signals) pointe vers la roadmap.
- Conséquence : trois écritures par close, trois endroits qui divergent (signals date de la session CoreDive du matin).
- Modification : étape 4, ajouter « si `roadmap_dynamique.md` existe, une action déjà inscrite dans « En attente de moi » ou « À
  faire » n'est pas recopiée dans `signals.md` : une ligne unique de renvoi vers la roadmap suffit ; le champ « Prochaine étape
  exacte » devient « voir roadmap_dynamique.md, En cours » quand la session a tenu la roadmap ».
- Risque : `/start` n'affiche plus que la ligne de renvoi ; voir le point 5 pour que la roadmap reste visible.

## 5. /start n'affiche pas ce que le close suivant doit trouver vrai
- Constat : `start.md` étape 3 charge `roadmap*.md` mais l'étape 4 n'affiche que deux sections de `signals.md` et une ligne de
  compteurs sans la roadmap. Aujourd'hui `signals.md` « Prochaine étape exacte » dit « rejouer le robot CoreDive », alors que la
  tâche réelle est la roadmap C-Studio. « En attente de moi » (10 décisions et essais) et la Boîte d'entrée ne sont jamais montrées.
- Conséquence : risque de perte de décisions en attente entre deux sessions ; le lendemain l'affichage est faux.
- Modification : start.md étape 4, compteurs : `Roadmap : En cours <titre> · Boîte d'entrée non triée : n · En attente de moi : n ·
  Tests manuels : n` (comptes lus dans les fichiers, retirés si zéro). Même étape : journal non intégré affiché en 10 dernières
  lignes + nombre total (le contenu complet est déjà chargé à l'étape 3).
- Risque : comptes faux si la roadmap change de gabarit ; les calculer par motif de titre, pas par position.

## 6. Décisions durables et décisions d'état mélangées dans le journal
- Constat : étapes 3 et 5 (`contexte.md` : 10 entrées, 5 lignes). Le journal du jour mêle règles durables (lancements sur DISPLAY3,
  « aucun défilement », délégation au LLM local, 3 réinitialisations avant le 31/12) et états temporaires (BOOST, RALENTI, vitesse
  jusqu'à 18 h 30). `contexte.md` ne contient aucune de ces règles ; `roadmap` « Boîte d'entrée » est « triée puis retirée ».
- Conséquence : les règles de pilotage disparaissent au prochain `/close` (hyp. : certaines sont dans `.claude/memory.md`, non lu).
- Modification : étape 3, deux étiquettes au report : `durable` (vers `contexte.md` ou `memory.md` via `/create_memory`, proposé
  seulement) et `temporaire` (jamais reporté, daté, mis dans « Contexte chaud » avec échéance).
- Risque : classement par la session ; la proposition reste soumise à l'utilisateur, pas d'écriture directe dans `memory.md`.

## 7. Horodatages faux dans le journal, sans règle de lecture
- Constat : lignes 89 (15:41) après 88 (15:46), 97 (16:15) après 96 (16:20), 109 (16:30) après 108 (17:05) ; ligne 123 corrige
  16:55 à 18:22 « heures estimées fausses ». `CLAUDE.md` « Journal » : ajout seul, jamais de réécriture.
- Conséquence : `close.md` étape 3 (« signaler toute contradiction ») ne dit pas qui prime ; la synthèse peut ordonner les
  événements dans le désordre.
- Modification : étape 3, ajouter « l'ordre du fichier fait foi, pas l'heure ; une ligne `Correction :` prime sur les lignes
  qu'elle vise ». Et dans `CLAUDE.md` (procédure à trois accords, hors périmètre de ce document) : lire l'horloge avant chaque
  ligne.
- Risque : faible.

## 8. Étapes 8 et 9 : README et CHANGELOG recopient ce que `git log` dit déjà
- Constat : `CHANGELOG.md` s'arrête à v0.3 (matin). La session du jour compte plus de 24 tranches, chacune déjà commitée
  (`feat(studio): tranche 24 ...`). Étape 9 : « reprendre les livrables produits de l'étape 3 ».
- Conséquence : réécriture longue d'un contenu connu ; seuil d'exclusion de l'étape 9 ne cite pas `outils/` ni `CODEUR/`.
- Modification : étape 9, « entrée = une ligne par commit non `close` depuis le dernier `close(` (`git log --oneline`), regroupés
  par préfixe » ; étape 8, README limité à la section « État actuel » recopiée de `contexte.md`.
- Risque : CHANGELOG moins rédigé.

## 9. Étape 4 : rotation des sessions de même date
- Constat : `signals.md` contient déjà « Session du 2026-12-17 » (CoreDive, matin). Étape 4 : « écraser la section Dernière
  session avec la synthèse (date du jour) » et rotation si plus d'un bloc `# Session du`.
- Conséquence : deux blocs de titre identique, rotation vers `archive_sessions.md` ambiguë (lequel est le plus récent ?).
- Modification : titre `# Session du AAAA-MM-JJ HH:MM`, rotation par heure.
- Risque : aucun pour les fichiers existants (titres sans heure restent valides).

## 10. Statuts de la roadmap dynamique : « Terminé » presque vide, « En cours » plein de tâches finies
- Constat : `roadmap_dynamique.md` « En cours » : tranches 15 à 22 « intégrées et commitées » ; « Terminé » : 1 ligne. `close.md`
  étape 6 n'archive que « Terminé ». `CLAUDE.md` dit que la session tient les statuts en séance : non fait ici. Seuil 150 lignes :
  119 aujourd'hui, aucune action prévue au dépassement. 25 entrées de la Boîte d'entrée datées du jour, dont des demandes déjà
  exécutées (« Messager », « déclaration »).
- Modification : étape 6, ajouter « une ligne de `En cours` contenant « intégrée et commitée » ou « rendue » sans reste à faire
  est proposée à l'archivage, liste dans le bilan » ; au-delà de 150 lignes, archiver d'abord `Terminé` puis les entrées triées.
- Risque : décision de classement laissée à la session ; la proposition reste un bilan, pas une action.

## 11. Étape 6 et `tests_manuels.md` : aucun contrôle de péremption
- Constat : `tests_manuels.md` (21 sections) : « Application Studio Jeux — retour vu depuis le jeu » cite un retour « à supprimer » ;
  la roadmap (E11) indique qu'il est supprimé. Close ne lit ce fichier qu'à l'étape 9 (exclusion de bump).
- Modification : étape 6, une phrase : « compter les sections de `tests_manuels.md`, signaler en bilan celles contredites par le
  journal ». Risque : faible.

## 12. Ordre de chargement de /start contraire à CLAUDE.md, branchement non fait
- Constat : `start.md` étape 3 : signals, contexte, roadmap, journal. `CLAUDE.md` : relire « En cours » et « À faire » « après le
  journal ». `start.md` n'a pas de ligne « reprendre la première tâche faisable » ; `_docs/regles_roadmap_dynamique.md` § 2 la
  place dans `_contexte/on_start.md`, qui n'existe pas dans cette zone (ls). Ce fichier est non suivi.
- Modification : start.md étape 3, mettre le journal avant la roadmap ; ajouter « Roadmap dynamique : première tâche faisable
  de « En cours » puis « À faire » ». Risque : faible.

## 13. start.md 4c : « à la racine, action métier d'une zone »
- Constat : la zone racine `studio_jeux` est elle-même la zone métier des jeux ; `zones.md` n'a pas de zone « jeux ».
  Le contrôle lit un `signals.md` par candidat (CODEUR, TESTEUR, RECHERCHE, DESIGN, DOCUMENTATION existent).
- Modification : 4c, ne tester que les actions dont tous les `réf:` pointent dans le dossier d'une autre zone ; supprimer le
  deuxième critère (« action métier d'une zone ») quand la racine porte le code. Risque : un classement faux passe inaperçu.

## Les 5 modifications à faire en premier
1. Étape 13 (point 2) : liste explicite des fichiers ajoutés, retirer « commit trop large », vider le journal partiellement.
2. Étapes 3 et 12 (point 1) : reporter seulement les lignes `décision` et les actions ouvertes, lire le journal une seule fois.
3. Argument `--rapide` et regroupement des questions (point 3), pour une clôture sûre sous quota.
4. Roadmap dynamique prioritaire sur signals (point 4) et compteurs de roadmap dans /start (point 5).
5. Étiquettes `durable` et `temporaire` des décisions, plus règle d'ordre du journal (points 6 et 7).
