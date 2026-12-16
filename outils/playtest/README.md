# Partie commentée : outil de playtest pour jeux Godot 4.5

Porté depuis `D:\ServOMorph\Jeux_Claude` (jeu « Nuit Cendrée »), généralisé : aucun nom de jeu, chemin ni événement de jeu en dur. Deux parties :

- Godot (GDScript) : `commun/godot/addons/studio_playtest/`, autoload `StudioPlaytest`.
- Python : `outils/playtest/` (ce dossier), tests dans `outils/playtest/tests/`.

Chaîne : jeu lancé avec `-- --playtest` (micro + journal) -> transcription (Whisper local, repli portail VertIA) -> archive des demandes/bugs/ressentis ; en option, écoute en direct et réponse vocale de l'IA dans le jeu.

## Fichiers

Partie Godot (`commun/godot/addons/studio_playtest/`) :

| Fichier | Rôle |
|---|---|
| `plugin.cfg`, `plugin.gd` | Plugin éditeur : l'activer enregistre l'autoload `StudioPlaytest` (le désactiver le retire). |
| `studio_playtest.gd` | Autoload `StudioPlaytest` : enregistrement micro par segments WAV coupés sur les pauses, journal `.jsonl` horodaté, `evenement()`, `annoncer()`, choix du micro (F9). |
| `annonceur.gd` | Lit les annonces déposées dans la file (`annonces/*.json` + WAV), baisse la musique, bips, sous-titre. Créé par l'autoload en mode playtest. |
| `indicateur.gd` | Indicateur « REC » avec onde du micro, nom du micro, échec micro. Créé par l'autoload en mode playtest. |
| `retours_store.gd`, `panneau_retours.gd` | Retours écrits en jeu (fils, statuts, captures) : magasin JSON et panneau `PanelContainer`. Indépendants de l'autoload. |
| `tests/` | Tests headless (`run_tests.gd`, `test_studio_playtest.gd`, `test_annonceur.gd`, `test_retours.gd`). |

Partie Python (`outils/playtest/`) :

| Fichier | Rôle |
|---|---|
| `config.py` | Nom du jeu, projet, dossiers, session GPU, passés en arguments (voir plus bas). |
| `run_playtest.py` | Lance le jeu (exécutable exporté, sinon Godot) avec `-- --playtest`. |
| `run_tout.py` / `playtest_ui.py` | Fenêtre Tk : lancement du jeu, état du GPU, bouton de transcription en direct. |
| `transcrire_playtest.py` | Transcrit une session et écrit `<sortie>/<session>_transcription.md` (voix et événements chronologiques, échos des annonces retirés), puis lance l'archivage. |
| `archiver_transcriptions.py` | Filtre le bruit Whisper, extrait demandes/bugs/ressentis, écrit `<sortie>/archives/<session>.md` et `index.md`. |
| `moteur_voix.py` | Moteur Whisper local persistant (jeton GPU `vram_lock.py`, processus travailleur) ; repli sur le portail si indisponible. |
| `ecoute_direct.py` | Affiche une ligne `VOIX <segment> \| <texte>` par phrase transcrite en direct (à brancher sur Monitor côté agent). |
| `annoncer.py` | Dépose une annonce vocale (voix Piper via le portail) dans la file lue par le jeu. |
| `retours.py` | Lit et répond aux retours saisis en jeu (`list`, `reply`, `status`, `rename`). |

## Brancher un nouveau jeu Godot

1. Copier (ou lier) `commun/godot/addons/studio_playtest/` dans `<projet>/addons/studio_playtest/`. Ne pas copier `tests/` si inutile.
2. Dans le projet : Projet > Paramètres du projet > Plugins > activer « Studio Playtest » (crée l'autoload). Sans éditeur : ajouter dans `project.godot` :
   ```
   [autoload]
   StudioPlaytest="*res://addons/studio_playtest/studio_playtest.gd"
   ```
3. Vérifier que `project.godot` contient `config/name="<nom du jeu>"` et, section `[audio]`, `driver/enable_input=true` (sans cela le micro n'est pas capturé).
4. Dans le code du jeu, journaliser les événements voulus (aucun test d'activation nécessaire) :
   ```gdscript
   StudioPlaytest.evenement("niveau_debut", {"numero": 2})
   StudioPlaytest.evenement("mort", {"cause": "chute"})
   ```
5. Si le jeu a un bus de musique à baisser pendant les annonces, l'indiquer dans `project.godot` (défaut `Music`, ignoré si le bus n'existe pas) :
   ```
   [studio_playtest]
   bus_musique="Musique"
   ```
6. Option retours écrits : instancier `preload("res://addons/studio_playtest/panneau_retours.gd").new()`, l'ajouter à une scène (menu pause en mode dev), connecter son signal `closed`. Propriété `capture_layer` : nœud masqué pendant la capture d'écran.
7. Lancer : `python outils/playtest/run_playtest.py --projet <dossier du projet>`.

Sans `--playtest` : l'autoload ne crée aucun enfant ni bus, désactive son traitement par image ; `evenement()` et `annoncer()` reviennent immédiatement.

## Interface de `StudioPlaytest`

Arguments de ligne de commande (après `--`) : `--playtest` (active), `--micro=<fragment du nom>`, `--segment=<secondes>` (défaut 6, minimum 4).

Signaux : `enregistrement_demarre(session)`, `enregistrement_arrete(session)`, `annonce_demarree(id, texte)`, `annonce_terminee(id, interrompue)`.

Méthodes : `evenement(nom, donnees = {})`, `annoncer(texte) -> bool`, `demarrer(dossier = "", avec_audio = true)`, `arreter()`, `est_actif()`, `temps()`, `journal_path()`, `micro_actif()`, `micro_level_db()`, `next_device()`, `set_device(nom)`.

Propriétés : `nom_jeu` (défaut `application/config/name`), `actif`, `nom_session`, `dossier`, `dossier_annonces`, `bus_musique` (réglage projet `studio_playtest/bus_musique`), `micro_error`.

Données (dans `user://`) : `studio_playtest/sessions/` (journal `AAAA-MM-JJ_HHhMM.jsonl`, segments `_01.wav`...), `studio_playtest/annonces/`, `studio_playtest/retours.json`, `studio_playtest/retours_captures/`. Événements réservés écrits par le composant : `enregistrement_debut`, `enregistrement_fin`, `segment`, `ecran`, `micro`, `micro_echec`, `annonce_debut`, `annonce_fin`. Tous les autres noms sont libres.

## Commandes

Depuis le dossier du projet Godot (sinon ajouter `--projet <dossier>`), avec `<P>` = `D:\ServOMorph\studio_jeux\outils\playtest` :

```
python <P>\run_playtest.py [--micro=Realtek] [--segment=8] [--dev] [--exe <jeu.exe>] [--position x,y]
python <P>\run_tout.py [--micro=...] [--auto]          # fenêtre Tk, lance le jeu
python <P>\transcrire_playtest.py [--session <nom>] [--sans-transcription]
python <P>\archiver_transcriptions.py [--session <nom>] [--date AAAA-MM-JJ]
python <P>\ecoute_direct.py                            # lignes VOIX, pour Monitor
python <P>\annoncer.py "<texte>" [--sans-voix]
python <P>\retours.py list [--actifs] | reply <id> "<texte>" | status <id> <statut> | rename <id> "<titre>"
```

Arguments communs : `--projet` (défaut : dossier courant), `--jeu` (défaut : `config/name` de `project.godot`), `--userdata` (défaut : `%APPDATA%\Godot\app_userdata\<jeu>` ; à passer si le projet utilise un dossier utilisateur personnalisé), `--sortie` (défaut : `<projet>\_docs\playtests`), `--session-gpu` (défaut `studio_jeux`).

Tests : `python -m unittest discover -s D:\ServOMorph\studio_jeux\outils\playtest\tests` ; Godot : depuis un projet quelconque, `D:/Godot/godot_console.exe --headless --path <projet> --script D:/ServOMorph/studio_jeux/commun/godot/addons/studio_playtest/tests/run_tests.gd`.

Options du dossier du projet : `<projet>\playtest_themes.json` (facultatif) `{"theme": ["mot-clé", ...]}` pour déduire le statut « fait / à traiter » des demandes depuis `<projet>\roadmap_dynamique.md`. Absent : tout est « à traiter ».

## Dépendances et modèles (constatés dans le code d'origine)

- Python 3.13 (tests exécutés avec), bibliothèque standard seule côté client ; `tkinter` pour `playtest_ui.py`.
- Godot 4.5 : `D:/Godot/godot.exe` (variable `GODOT_BIN` pour changer) ; la console `godot_console.exe` sert aux tests.
- `ffmpeg` (dans le PATH ou `D:/ServOMorph/ffmpeg/bin/ffmpeg.exe`) : normalisation audio avant transcription.
- Moteur local `moteur_voix.py` : `D:/ServOMorph/VertIA_v3/engines/voix/whisper/.venv/Scripts/python.exe` (modules `whisper`, `numpy`, `torch` CUDA), poids `D:/ServOMorph/VertIA_v3/models/whisper/large-v3-turbo.pt`, 2 Go de VRAM, `D:/ServOMorph/VertIA_v3/_orchestration/vram_lock.py`. Absent : repli sur le portail `D:/ServOMorph/VertIA_v3/vertia_gen.py` (capacité `voix.transcrire`, serveur local port 4310).
- Annonces vocales : portail VertIA, capacité `voix.generer`, moteur `piper`.
- Fenêtre : PowerShell (processus du jeu), module `AudioDeviceCmdlets` facultatif (changer l'entrée/sortie audio Windows).
- Session GPU : `vram_lock.py` refuse les sessions non déclarées. `studio_jeux` n'est pas dans sa liste `SESSIONS` (constaté en lisant le fichier) : l'y déclarer, ou passer `--session-gpu <session déclarée>`.

## Ce qui n'a pas été vérifié

- Aucune transcription Whisper, aucune synthèse Piper, aucun appel au portail VertIA ni au verrou GPU n'ont été exécutés (règle du poste). Le moteur et le portail ne sont couverts que par des tests avec faux moteur, faux verrou et faux portail.
- Aucune capture micro réelle : l'exécution headless a utilisé le pilote audio factice ; le WAV produit n'a pas été écouté.
- `playtest_ui.py` : importé et testé en partie (Transcriber, fonctions pures), fenêtre Tk jamais ouverte ; détection du jeu (PowerShell) et bascule audio non exécutées.
- `plugin.gd` (activation éditeur) non exécuté : l'éditeur n'a pas été lancé ; l'autoload par `project.godot` a, lui, été exercé.
- `panneau_retours.gd` : testé par script, jamais affiché ; capture d'écran (`capture()`) non exécutée en headless.
- Non portés : indicateur d'état de l'agent « code / attend » (`ai_presence.gd`, `devtools.py ia`), annonce de livraison, export, relance et captures à distance (`devtools.py`/`dev_tools.gd`), intégration du bouton « Retours » dans le menu pause, F2/F3/F4/F6, tests d'intégration propres au jeu d'origine. La voix de l'annonceur n'a pas été écoutée (déjà « non validé à l'oreille » dans l'original).
