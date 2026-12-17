# Compte rendu — mission Fable « CoreDive Challenge en 3D » (2026-12-16)

Mission exécutée dans la session de lancement (décision de l'utilisateur), de 16:34 à 18:10 environ.

## Raison de l'arrêt
**Ajout du 2026-12-17.** Après la levée de la réserve par l'utilisateur (21:38) : éclairage retouché,
12 captures produites (dont une partie relue), exécutable `build/CoreDive3D.exe` construit (158 Mo,
jamais lancé), règles 1243/0 et interface 79/0. Robot non rejoué. Arrêt à 21:44 sur « stop jusqu'à la
réinitialisation des quotas ». Les sections « Non fait » ci-dessous datent d'avant cet ajout.

**Mise à jour de 21:16 — réserve de quota atteinte.** Le suivi a repris à 21:15 (correctif du
Tableau de bord demandé par l'utilisateur). Mesure lue à 21:16 : relevé 21:15:37, jauge 66 %,
repère 59,68 %, écart -6,32 points, soit au-delà de la réserve de -5. La mission se clôt pour cette
raison ; aucune tranche n'est reprise. Le texte ci-dessous décrit la suspension de 17:14 à 21:15.

Aucune des deux raisons prévues par le prompt (liste de repli épuisée, réserve atteinte) :
**les relevés de quota se sont arrêtés à 17:01** (jauge 48 %, repère 57,16 %, écart 9,16 points)
alors que `GET /api/pilotage/mission` répond toujours « enCours : true ». Un relevé de plus de
10 minutes étant périmé, aucune nouvelle tranche n'a été ouverte après ce constat (17:14) ; seule
la tranche entamée (mort, Voile, cicatrices) a été menée à son terme. L'écart réel à l'arrêt est
inconnu. Les tranches F et G et tous les travaux de repli restent à faire.

## Fait
| Élément | Moyen de vérification | Résultat observé |
|---|---|---|
| Projet Godot 4.5 `jeux/coredive_3d/` | `godot_console --headless --path … --import` | aucune erreur d'analyse au dernier passage |
| Règles et données (équipement, fabrication, Grimoire, points de connaissance, cicatrices, générateur, gabarits, Miroir) | `python run_coredive.py tests` | `TESTS reussis=1243 echecs=0` |
| Interface : HUD et 8 menus | `tests/test_interface.gd` | `TESTS INTERFACE reussis=79 echecs=0` |
| Run complet joué par le robot : HUB, 4 biomes, 4 boss, 1 mort, Arène du Voile, 1 résurrection avec cicatrice, Miroir battu, fin de run et points de connaissance | `--robot=run_complet --dev-infini --dev-degats=6 --mort-forcee --vitesse=4`, sans fenêtre | `ROBOT OK`, 533 s de jeu, 6 assistances, graine 1029470139776750170 |
| Sons et musiques : 28 effets, 11 musiques, branchés par `scripts/son.gd` | contrôle de chargement par l'agent audio (39/39) | chargés ; **aucun son écouté** |
| Licences | `jeux/coredive_3d/LICENCES.md` | CC0 OpenGameArt, licence lue par l'agent audio sur chaque page ; non relue par moi |
| Composants communs | `python outils/synchroniser_commun.py coredive_3d` | `commun/godot/addons/studio_monde3d` recopié dans le jeu |
| Documents de design | lecture | `DESIGN/coredive_3d/cadrage.md`, `gdd.md` (13 points « à valider ») |
| Lanceur | `python run_coredive.py tests` | 1243/0 et 79/0 ; les commandes `robot`, `robot-exe`, `captures`, `export`, `dev` **n'ont pas été lancées par le lanceur** |
| Commits locaux | `git log` | `03d1f10` (tranche A), `4b5af29` (tranches B à E) ; aucun push |

## Non fait, et pourquoi
- **Exécutable Windows et parcours rejoué par l'exécutable** (tranche G) : non commencé, relevé périmé.
- **Captures par biome, boss et menu** : aucune produite pour le jeu ; le scénario `captures` est
  écrit mais n'a jamais été lancé. L'agent interface dit avoir regardé 12 captures de menus ; je ne
  les ai pas relues.
- **Tranche F (graphismes, effets, mixage)** : non commencée. Les décors et ennemis sont des formes
  construites par le code ; leur aspect n'a été vu par personne.
- **Équilibrage** : non fait. Le robot ne réussit qu'invulnérable et avec des dégâts forcés à 6.
- **Travaux de repli** (7 gardiens du Voile supplémentaires, porteurs et recettes restantes,
  options et remappage) : non commencés.
- **Jeu en fenêtre** : jamais lancé avec affichage pendant cette mission ; tous les contrôles sont
  sans fenêtre.

## Écarts avec la demande
- Les trois documents satellites du design v3 n'ont pas été lus en entier.
- La session exécutante a lu elle-même les relevés (pas de transmission inter-sessions).
- Le robot utilise des aides de test (`--dev-infini`, `--dev-degats=6`, replacement après 14 s de
  blocage, compté comme « assistance ») ; il fabrique peu (2 objets) et ne visite aucune salle
  secrète.
- Le parcours robot n'est pas déterministe : un parcours sur les derniers lancés a échoué avant
  correction du robot ; après correction, 1 parcours complet et 9 parcours courts ont réussi.
- Tranche A : `python run.py commun` n'a pas été utilisé tel quel, car il recopie aussi les
  composants dans `jeux/duel_clairiere/`, interdit de modification ; la recopie a été limitée à
  `coredive_3d`.
- Défaut connu : une erreur Godot `!is_inside_tree()` apparaît à la mort du joueur (sans effet
  observé sur le parcours) ; non corrigée.
- Qualité des graphismes, des sons, plaisir de jeu, prise en main clavier et manette :
  **non constatés**, inscrits dans `tests_manuels.md` (7 contrôles).

## Améliorations du processus
- Prévoir dans le prompt le cas « les relevés s'arrêtent » : aujourd'hui la mission se fige sans
  que personne ne soit prévenu.
- Quand la mission s'exécute dans la session de lancement, le dire dans le prompt (qui lit les
  relevés, qui arrête le suivi).
- Faire afficher la graine par tout parcours automatique dès le début : elle a manqué pour
  reproduire un échec.
- Séparer « le robot réussit » de « le jeu est jouable » dans les critères : le premier ne dit
  rien de la difficulté réelle.

## Commande `/lancement_fable` améliorée
Ancienne version archivée : `_archives/lancement_fable_2026-12-16_avant_coredive.md`.
Une seule modification, section 4 : ajout de la puce « Relevés interrompus » (signaler à
l'utilisateur après 10 minutes sans mesure, finir l'étape entamée, puis rendre le compte rendu en
nommant cette cause). Elle n'ajoute ni outil, ni dossier, ni action.
Non modifié, et signalé : le cas d'une mission exécutée dans la session de lancement (la règle
« Fable ne lit aucun fichier de relevé » ne s'y applique pas telle quelle) ; le codifier
toucherait une règle de sécurité, la décision revient à l'utilisateur.

## Suite proposée
1. Relancer ou réparer le suivi des quotas, puis reprendre à la tranche F.
2. Arrêter le suivi quand la mission est close : `POST http://127.0.0.1:4000/api/pilotage/mission/arreter`
   (à lancer par l'utilisateur, la commande exige le jeton du Tableau de bord).
