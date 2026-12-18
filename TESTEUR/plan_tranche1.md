# Plan de test — application « Studio Jeux », tranche 1

Rédigé le 2026-12-17, avant livraison du code. Rien n'a été lancé.
Sources : `_docs/mission_appli_studio.md`, `CODEUR/brief_tranche1.md`.

## Règles
- Ne corriger aucun code. Les défauts sont rendus à la session Studio Jeux.
- N'arrêter que les programmes lancés par ce test (identifiant de processus noté au lancement).
- Ne rien écrire hors de `TESTEUR/` et `tests_manuels.md`. Aucun fichier `.env` lu.
- Parcours joué par Playwright (Chromium), viewport 1920x1080. Script : `TESTEUR/parcours_tranche1.py`.
- Captures : `TESTEUR/captures/NN_nom.png`.

## 0. Préalables
| # | Contrôle | Attendu |
|---|----------|---------|
| 0.1 | Port 4100 avant démarrage | Libre. S'il est occupé : noter le processus, ne pas l'arrêter, demander à Studio Jeux |
| 0.2 | `python -m pytest outils/studio/tests -q` | Réussite ; consigner la sortie exacte |
| 0.3 | `git status` de `D:\ServOMorph\Jeux_Claude` et du studio, avant les essais | Référence pour 7.1 |
| 0.4 | Démarrage du serveur (noter l'identifiant de processus) | Écoute sur `127.0.0.1:4100` seulement |

## 1. Serveur et API
| # | Contrôle | Attendu |
|---|----------|---------|
| 1.1 | `GET /` | 200, interface |
| 1.2 | `GET /api/projets` | 200, huit entrées |
| 1.3 | `GET /api/projets/<id>` pour chacune | 200, détail |
| 1.4 | Requête avec en-tête `Host` non local | Refusée |
| 1.5 | Identifiant inconnu (détail, lancer, tester, tâche) | Erreur propre, pas de trace Python |
| 1.6 | `POST /tester` avec une commande dans le corps | Ignorée : seul `projets.json` compte |
| 1.7 | Deux `POST /tester` successifs sur Nuit Cendrée | Une seule tâche de test en cours |

## 2. Liste des projets
Huit entrées, dans l'ordre : Nuit Cendrée, Jeu pour Nino 2D, Jeu pour Nino 3D (`jeux/coredive_3d`),
Ponganoid_v6, IA_Life, Jeux_2D_Auto_Claude, LoomKeeper_v3, PixelArt_Jeux_Progressif.

| # | Contrôle | Attendu |
|---|----------|---------|
| 2.1 | Nombre, noms, ordre | Conformes ; capture `01_liste.png` |
| 2.2 | Dernier commit affiché, huit projets | Égal à `git log -1 --format=%ci` du dossier |
| 2.3 | Actions ouvertes | Égales à celles de `_contexte/signals.md` |
| 2.4 | « À faire » | Égal à `roadmap_dynamique.md`, à défaut `roadmap.md` |
| 2.5 | Tests manuels | Sections de `tests_manuels.md` |
| 2.6 | Fichier absent ou projet sans dépôt git | Champ vide, pas d'erreur ni de donnée inventée |

Les valeurs attendues sont relues directement dans les fichiers, sans passer par `etat.py`.
Jeu pour Nino 3D est un sous-dossier du studio : vérifier que la date affichée concerne ce dossier
et non le dernier commit du dépôt entier (écart à signaler sinon).

## 3. Fiche Nuit Cendrée
| # | Contrôle | Attendu |
|---|----------|---------|
| 3.1 | Ouverture de la fiche | Modes solo, écran scindé, à distance : « à définir » ; capture `02_fiche.png` |
| 3.2 | Actions ouvertes et tests manuels | Conformes aux fichiers de `Jeux_Claude` |
| 3.3 | Aucune donnée fictive de la maquette | Éléments non branchés masqués |
| 3.4 | Commandes du registre | Cohérentes avec le README : `python run.py`, `python check.py` |
| 3.5 | Projet sans commande | Bouton désactivé |

## 4. Bouton Tester
| # | Contrôle | Attendu |
|---|----------|---------|
| 4.1 | Clic sur Tester | Tâche créée, état « en cours » visible ; capture `03_tester_en_cours.png` |
| 4.2 | Nouveau clic pendant l'exécution | Pas de seconde tâche |
| 4.3 | Fin de tâche | Encart Résultat : état, code de retour, sortie ; capture `04_resultat_test.png` |
| 4.4 | Comparaison avec `python check.py` lancé à la main | Même code de retour et même conclusion |
| 4.5 | Accents et caractères de la sortie | Lisibles (encodage Windows) |

## 5. Bouton Lancer
| # | Contrôle | Attendu |
|---|----------|---------|
| 5.1 | Relevé des processus avant le clic | Référence |
| 5.2 | Clic sur Lancer | Le jeu démarre, l'interface reste utilisable ; capture `05_lancer.png` |
| 5.3 | État de la tâche pendant le jeu | « en cours » |
| 5.4 | Fermeture du jeu lancé par ce test (lui seul) | La tâche passe à terminée avec son code de retour |

Une capture de la page ne montre pas la fenêtre du jeu : le jeu est attesté par son processus.
Le jugement visuel et de jouabilité va dans `tests_manuels.md`.

## 6. Affichage 1920x1080
| # | Contrôle | Attendu |
|---|----------|---------|
| 6.1 | Liste et fiche à 1920x1080 | Pas de défilement horizontal, rien de coupé ni superposé |
| 6.2 | Sortie de test longue | Encart borné et défilable, la page ne se déforme pas |
| 6.3 | Conformité à la charte et à la maquette | Comparaison des captures avec `DESIGN/appli_studio/` |
| 6.4 | Console du navigateur | Aucune erreur, aucune requête en échec |

## 6 bis. Lancement par `python run_studio.py`
À jouer avec le port 4100 libre. Processus notés : lanceur, serveur, navigateur (profil `%LOCALAPPDATA%\StudioJeux`).

| # | Contrôle | Attendu |
|---|----------|---------|
| 6b.1 | Lancement | Serveur démarré, fenêtre en mode application (Edge, sinon Chrome) ouverte sur l'interface |
| 6b.2 | Position, lue par l'API Windows (rectangle de la fenêtre et de l'écran principal) | Fenêtre sur l'écran principal, maximisée ; capture de l'écran `06_fenetre.png` |
| 6b.3 | Contenu dans la fenêtre réelle | Huit entrées visibles, rien de coupé (échelle d'affichage Windows comprise) |
| 6b.4 | Fermeture de la fenêtre lancée par ce test | Lanceur terminé (code 0), serveur arrêté, port 4100 libéré |
| 6b.5 | Second lancement alors que le premier tourne | Pas d'erreur ; la première fenêtre et son serveur restent utilisables |
| 6b.6 | Lancement avec un serveur déjà démarré à part | Serveur réutilisé, non arrêté à la fermeture de la fenêtre |

Point à surveiller en 6b.5 : avec un profil déjà ouvert, le second processus Edge peut se terminer aussitôt ;
vérifier que cela ne coupe pas le serveur ni ne laisse un lanceur en échec silencieux.

## 7. Après les essais
| # | Contrôle | Attendu |
|---|----------|---------|
| 7.1 | `git status` des projets | Aucun fichier suivi modifié (caches admis) |
| 7.2 | Processus lancés par le test | Tous arrêtés, port 4100 libéré |

## Hors tranche 1
Saisie d'un retour, chat écrit, voix, suivi des agents (critères 3 à 6 de la mission).

## Forme du rendu des défauts
Pour chacun : numéro du contrôle, gravité (bloquant, majeur, mineur), étapes, attendu, constaté, capture.
Les contrôles non joués sont listés comme tels, avec la raison.
