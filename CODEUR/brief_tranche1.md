# Brief CODEUR — tranche 1 (à livrer pour 13h30 le 2026-12-17)

Cadre : `D:\ServOMorph\studio_jeux\_docs\mission_appli_studio.md` (à lire en premier).
Dossier d'écriture : `D:\ServOMorph\studio_jeux\outils\studio\` uniquement. Lecture seule autorisée par l'utilisateur
sur les sept projets cités dans le cadre. Aucune installation, aucun commit, aucun arrêt de programme tiers.

## À produire
1. `serveur.py` (Flask, `127.0.0.1:4100`, refus de toute requête dont l'en-tête Host n'est pas local) :
   - `GET /` : interface ; `GET /api/projets` : liste ; `GET /api/projets/<id>` : détail ;
   - `POST /api/projets/<id>/lancer` et `/tester` : démarre la commande du registre en arrière-plan, renvoie un
     identifiant de tâche ; `GET /api/taches/<id>` : état, code de retour, sortie (fin de sortie si longue).
   - Les commandes viennent uniquement de `projets.json`, jamais du client. Une seule tâche de test par projet à la fois.
2. `projets.json` : les projets du cadre (Jeu pour Nino en deux entrées, 2D et 3D = `jeux/coredive_3d`), avec nom,
   dossier, moteur, commande de lancement, commande de tests, fichiers d'état. Lire le README de chaque projet pour
   les commandes réelles ; une commande non trouvée reste vide et le bouton est désactivé, jamais inventée.
   Nuit Cendrée : `python run.py` et `python check.py` dans `D:\ServOMorph\Jeux_Claude` (à confirmer à la lecture).
3. `etat.py` : lit pour chaque projet, sans rien écrire : dernière date de commit, actions ouvertes de
   `_contexte/signals.md`, « À faire » de `roadmap_dynamique.md` ou `roadmap.md`, sections de `tests_manuels.md`.
   Fichier absent : champ vide, pas d'erreur.
4. `web/` : interface reprise de `DESIGN/appli_studio/maquette/index.html` (charte : `DESIGN/appli_studio/charte.md`),
   branchée sur l'API : liste des projets, fiche avec modes de jeu (affichés « à définir »), actions ouvertes, tests
   manuels, boutons Lancer et Tester, encart Résultat. Aucune donnée fictive : ce qui n'est pas branché est masqué.
5. `tests/` (pytest) : registre, lecture d'état sur un faux projet temporaire, cycle lancer/tâche avec une commande
   inoffensive, refus d'un identifiant inconnu.

## Critère de fin
`python -m pytest D:\ServOMorph\studio_jeux\outils\studio\tests -q` réussit ; le serveur démarre et `/api/projets`
renvoie les huit entrées avec un état lu dans les fichiers.

## Bilan attendu (message à Studio Jeux)
Fichiers créés, résultat exact des tests, ce qui n'est pas fait, commandes laissées vides et pourquoi.
