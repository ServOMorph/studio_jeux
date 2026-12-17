# Compte rendu — mission Fable « application Studio Jeux » (2026-12-17)

État au 2026-12-17 à 13:25. **Mission en cours, nouveautés gelées jusqu'au retour de l'utilisateur** (voir « Mise à jour de 13:25 » en fin de document ; les tableaux ci-dessous datent de 13:10).
Cadre : `_docs/mission_appli_studio.md`. Session exécutante : la session de lancement (Studio Jeux).

## Critères de réussite
| Critère | État | Moyen de contrôle |
|---|---|---|
| 1. Voir les projets avec leur état réel | constaté | TESTEUR, huit entrées comparées aux fichiers (`TESTEUR/bilan_tranche1_2.md`) |
| 2. Lancer Nuit Cendrée et ses tests, lire le résultat | constaté | TESTEUR : menu du jeu affiché ; tests 477 réussis, 0 échec, en 104 s |
| 3. Saisir un retour, reçu par l'agent concerné | constaté pour Nuit Cendrée seulement | TESTEUR : retour vu par `tools/retours.py list` du jeu. Autres jeux : conservé dans le studio, non transmis |
| 4. Écrire à Claude et recevoir une réponse | constaté par le TESTEUR, essai de l'utilisateur à faire | réponse reçue en 4 s ; `tests_manuels.md` |
| 5. Parler au micro et entendre la réponse | **non constaté** | code préparé ; portail VertIA : « Session inconnue » pour `studio_jeux` |
| 6. Voir quel agent travaille, et sur quoi | préparé | page Équipe ; l'activité est déclarée à la main par `activite.py`, pas détectée |

## Fait
| Élément | Moyen de vérification | Résultat observé |
|---|---|---|
| Application `outils/studio/` (Flask, `127.0.0.1:4100`), lanceur `run_studio.py` | `python -m pytest outils/studio/tests -q`, relancé par moi après chaque intégration | 62 réussis à 13:03 |
| Fenêtre sur l'écran principal | mesure Win32 après lancement | maximisée (-8,-8,1928,1040) ; ouverte depuis 12:39, redémarrée à 12:44, 12:49, 13:03 |
| Tranches 1 à 4 (projets, lancer, tester, retours, chat, équipe, page Studio, voix préparée) | TESTEUR, parcours Playwright et jeu réel | aucun défaut bloquant |
| Tranche 5 (finitions) | TESTEUR | conforme ; chat ouvert : trois cartes par ligne et défilement |
| Tranche 6 (éditeur d'assets 3D, visionneuse Godot) | TESTEUR, visionneuse pilotée par événements simulés sur une copie | quatre défauts, corrigés ensuite par le CODEUR |
| Tranche 7 (assets 2D, sons, classement des licences) et corrections | pytest ; essais du CODEUR | **contrôle du TESTEUR en cours** |
| Tests des autres jeux, sur copies | TESTEUR, ligne de commande | Nino 2D 49/49 ; CoreDive 1243/0 et 79/0 ; Ponganoid 158 ; Jeux_2D 91 réussis, 2 ignorés |
| Écritures des tests | TESTEUR, APPDATA isolé et fichiers témoins | Nuit Cendrée, CoreDive, Ponganoid : aucune sauvegarde touchée |
| Documentation d'apprentissage | lecture par moi des bilans de l'agent, fichiers non relus | guides d'utilisation, « ajouter un jeu », pièges, méthode en tranches, dans `DOCUMENTATION/20_guides/` |
| Agents CODEUR, TESTEUR, DOCUMENTATION | `ls`, `.claude/zones.md` | créés par VibeObs, sessions ouvertes par l'utilisateur |
| Commits locaux | `git log` | a8a1b82, 49c10ad, f16b449, aa2e420, c2b2d1a, 9647eb1, ad3fdd3 ; aucun push |

## Non fait, et pourquoi
- **Voix** : VertIA en « Pause utilisateur » et session `studio_jeux` non déclarée dans `vram_lock.py`. Aucune
  transcription ni lecture réelle.
- **Boutons inactifs** : IA_Life (ses contrôles appellent probablement Ollama, d'après la lecture du code) ;
  LoomKeeper_v3 (ni jeu ni tests) ; tests de PixelArt (aucune suite) ; tests de Nino 2D et de Jeux_2D_Auto_Claude
  (ils écrivent dans des sauvegardes).
- **Import d'assets** : préparé seulement ; aucune destination, `duel_clairiere` et `coredive_3d` étant intouchables.
- **Retours hors Nuit Cendrée** : non transmis à une session.
- **Détection de l'activité des agents** : non faite, l'activité est déclarative.
- **Zones des agents et documentation** : non commitées (laissées au `/close` de chaque zone).
- **Texte du prompt** : jamais validé mot pour mot.
- **Écrans restants de la charte** (Design, Publication) : non commencés.

## Écarts avec la demande
- Lancement sans validation du texte exact, sur « je ne suis plus dispo maintenant, go ».
- Sept projets demandés, huit entrées affichées (Jeu pour Nino en 2D et en 3D).
- Fenêtre par Edge en mode application et non par une fenêtre native : l'essai de `pywebview` a provoqué une
  exception .NET affichée à l'utilisateur.
- Les agents de l'application sont les sessions ouvertes par l'utilisateur ; l'application ne leur envoie rien.
- Aucune surveillance de quota (décision de l'utilisateur : réinitialisations disponibles). Le suivi du Tableau de
  bord de la mission CoreDive tourne toujours, non arrêté.
- J'ai donné le même port d'essai à deux agents : le CODEUR a envoyé quelques requêtes au serveur du TESTEUR.
- L'application a été redémarrée trois fois sur l'écran de l'utilisateur pendant son absence.
- La lecture de `D:\ServOMorph\Jeux_Claude\run.py` par DOCUMENTATION sortait du périmètre de sa zone (déclaré par elle).

## À valider par l'utilisateur
1. Le cadre `_docs/mission_appli_studio.md`.
2. Phases (7) et métiers (11, dont 6 sans agent) de la page Studio : proposition du chef de projet.
3. Transcription vocale : le son est déposé dans `VertIA/inbox`, alors que VertIA était en lecture seule.
4. Lecture des réponses par Piper (processeur) et non par une voix sur carte graphique.
5. Chat : modèle Sonnet, lecture seule, limité au dossier `studio_jeux`.
6. IA_Life : activer ou non le bouton Lancer (pas d'appel à Ollama d'après le code).
7. Classement des licences par mots-clés, volontairement prudent : 31 libres, 123 restreints, 466 à vérifier, 141
   inconnus sur Nuit Cendrée (chiffres du CODEUR). Ce n'est pas un avis juridique.
8. Inventaire d'assets : dossiers masqués par défaut (addons, docs, archives, tests…).
9. Nuit Cendrée : 5270 fichiers accumulés par les tests dans son dossier de données ; les cinq journaux Godot conservés
   sont ceux des tests du jour.
10. Risque résiduel : une écriture simultanée du jeu et de l'application dans le fichier de retours peut en perdre un.
11. Sort de Duel Clairière dans l'application (absent aujourd'hui).

## Améliorations du processus
- Rédiger le prompt au fil des questions, dans un fichier : l'utilisateur est parti avant d'avoir vu le texte.
- Un essai d'outil ne doit rien afficher à l'écran sans prévenir.
- Avant de rendre une commande lançable, établir ce qu'elle écrit : deux suites de tests auraient écrasé des sauvegardes.
- Ne pas modifier une application pendant son contrôle ni pendant qu'elle est ouverte : travail en copie, puis intégration.
- Un port d'essai par agent.
- Le contrôle par un agent distinct de l'auteur a trouvé tous les défauts sérieux de la mission ; à garder.

## Commande `/lancement_fable` améliorée
Ancienne version archivée : `_archives/lancement_fable_2026-12-17_avant_appli_studio.md`. Six modifications, section 1 :
1. Point 8 : pour des sessions permanentes, noter dossier d'écriture, modèle et port d'essai distinct, et demander si
   leurs messages attendent une approbation.
2. Point 11 : un rendez-vous à heure dite précise ce qui est promis et ce qui ne l'est pas.
3. Point 12 (nouveau) : quelle session exécute la mission.
4. Brouillon du prompt tenu dans un fichier dès le point 6.
5. Essais d'outils sans fenêtre ni processus laissé ouvert, annoncés s'ils affichent quelque chose.
6. Deux clauses de prompt ajoutées : établir ce qu'écrit une commande d'un projet en lecture seule avant de l'exposer ;
   contrôle par un autre agent avant commit et travail en copie quand le programme est ouvert chez l'utilisateur.
Aucune n'ajoute d'outil, de dossier ni d'action. **Non modifié, à trancher par l'utilisateur** : la règle « ne rien
lancer avant l'accord explicite sur le texte exact » (contournée aujourd'hui par un « go ») et la section 4, qui
suppose toujours une réserve de quota (cas « pas de réserve » non prévu) ; les changer affaiblirait une règle de sécurité.

## Mise à jour de 13:25
- Version ouverte sur l'écran principal : `2c06f0a` (fenêtre maximisée mesurée ; 116 tests réussis, relancés par moi à 13:17).
- Tranche 7 contrôlée par le TESTEUR : défaut important trouvé (15 images de titres de Nuit Cendrée classées « licence
  libre confirmée » à tort), corrigé puis recontrôlé : comptes de Nuit Cendrée confirmés par lui (16 libres, 9 restreints,
  595 à vérifier, 141 inconnus), aucun autre faux « libre » sur Nino, CoreDive, IA_Life, PixelArt.
- Tranche 8 (onglet Documents des fiches, recherche, renvois cliquables, page Design, maquette en cadre isolé) livrée,
  contrôlée, trois défauts corrigés et recontrôlés (`TESTEUR/bilan_tranche8.md`, `TESTEUR/bilan_final_2c06f0a.md`).
- Contrôle final : aucune erreur de console, aucune réponse en erreur, aucun débordement ; Lancer et Tester non rejoués
  sur cette version (dernier essai réel : 477 tests, 0 échec, lors du contrôle de la tranche 7).
- Critères, d'après le parcours du TESTEUR : 1, 2, 4 constatés ; 3 constaté pour l'écriture dans le fichier de retours de
  Nuit Cendrée ; 6 constaté sur l'activité déclarée ; 5 préparé (voix refusée : session non déclarée).
- Limites ajoutées : le filtre des noms sensibles du lecteur de documents laisse passer des noms collés
  (`motdepasse.txt`, `cleapi.txt`, `identifiants.txt`) ; aucun fichier de ce genre vu dans les projets. La suite d'une
  conversation du chat n'a été essayée que par le CODEUR.
- Écart ajouté : le lecteur affiche les documents de tous les projets, y compris `_contexte/` ; dossiers d'outillage et
  d'archives masqués par défaut.
- Commits ajoutés : 8c795de, eb93ea7, 2c06f0a. Documentation de l'agent DOCUMENTATION à jour jusqu'à la tranche 7 ;
  tranche 8 non documentée.
