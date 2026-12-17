# Architecture du studio — studio_jeux

Studio de création de jeux vidéo, de l'idée à la commercialisation. Moteur : Godot 4.5 (GDScript).
Ce document décrit l'organisation cible. Chaque brique porte un statut : **en place**, **amorcé**
ou **prévu** (emplacement réservé, rien de construit).

## Arborescence

| Dossier | Rôle | Statut |
|---|---|---|
| `DESIGN/` | Tout le design des jeux : cadrage, game design, direction artistique. Un sous-dossier par jeu. | amorcé (`mvp_duel/`) |
| `jeux/<nom>/` | Un projet Godot par jeu, autonome et exportable. | en place (`duel_clairiere/`) |
| `commun/godot/addons/` | Code Godot partagé entre les jeux. Source unique, recopiée dans chaque jeu par `python run.py commun`. | en place (`studio_playtest`) |
| `outils/` | Outils Python du studio (hors jeu) : test de jeu commenté, synchronisation du code commun. | en place (`playtest/`, `synchroniser_commun.py`) |
| `_docs/` | Documentation de travail, veille, archives. | en place (`veille_github.md`) |
| `_contexte/` | Protocole de session (signals, contexte, journal). | en place |
| `run.py` | Lanceur unique : jeu, tests, duel automatique, export. | en place |
| `production/art`, `production/audio` | Chaîne de fabrication des assets (Mixamo, Anim3D via Codex, stores, génération locale). | prévu |
| `qualite/` | Campagnes de test, équilibrage, performances. | prévu |
| `publication/` | Fiches store, builds signés, Steam (Steamworks, GodotSteam). | prévu |
| `marketing/` | Bandes-annonces, captures, textes. | prévu |

Les dossiers « prévu » ne sont pas créés : ils le seront au premier besoin réel.

## Chaîne de production d'un jeu

| Étape | Livrable | Où | Outil |
|---|---|---|---|
| 1. Idée et cadrage | `cadrage.md` : objectif, critère de réussite, points non tranchés | `DESIGN/<jeu>/` | questions d'alignement |
| 2. Game design | `gdd.md` : règles chiffrées, commandes, décisions à valider | `DESIGN/<jeu>/` | — |
| 3. Prototype jouable | projet Godot, règles pures testées | `jeux/<jeu>/` | `python run.py tests` |
| 4. Assets | modèles, animations, sons, avec leur licence | `jeux/<jeu>/assets/` | Mixamo, stores, Anim3D |
| 5. Test automatique | duel ou parcours joué par des robots | `jeux/<jeu>/tools/` | `python run.py reseau` |
| 6. Test humain commenté | partie enregistrée au micro, transcrite, analysée | `outils/playtest/` | `StudioPlaytest` |
| 7. Build | exécutable Windows | `jeux/<jeu>/build/` | `python run.py export` |
| 8. Publication | page et build Steam | `publication/` | prévu |

## Règles de conception

- **Règles du jeu séparées de l'affichage.** Les règles chiffrées vivent dans des classes sans
  dépendance à la scène (`Regles`, `StatsJoueur`, `ScoreMatch`) : elles se testent sans interface.
- **Scènes construites par le code.** Les scènes sont assemblées en GDScript plutôt que dans des
  fichiers `.tscn` écrits à la main : un agent peut les écrire et les tester sans l'éditeur.
- **Pilotes interchangeables.** Un personnage reçoit ses intentions d'un pilote (clavier-souris ou
  robot). Le même code de jeu sert au joueur et aux tests automatiques.
- **Journal d'événements.** Le jeu émet ses événements (`Partie.evenement`) ; l'addon
  `StudioPlaytest` les enregistre quand le jeu est lancé avec `-- --playtest`.
- **Assets non redistribuables hors git.** Les FBX Mixamo et les builds sont exclus du dépôt
  (`.gitignore`). Le dépôt est public.

## Jeux et projets

| Projet | Demande | Statut |
|---|---|---|
| `jeux/duel_clairiere` | MVP : duel PvP 3D en ligne à 2 joueurs | jouable en automatique, à valider par deux humains distants |
| `jeux/coredive_3d` | CoreDive Challenge en 3D (jeu solo, d'après `D:\ServOMorph\Jeu pour Nino`) | run complet joué par le robot avec aides de test ; jamais joué par un humain ; exécutable construit, jamais lancé |
| `D:\ServOMorph\Jeux_Claude` | à intégrer au studio | système de test porté (`commun/`, `outils/playtest`) ; le jeu lui-même n'est pas déplacé |
| `D:\ServOMorph\Ponganoid_v6` | à refaire et modifier | prévu, non analysé |
| `D:\ServOMorph\Jeux_2D_Auto_Claude` | à revoir et intégrer | prévu, non analysé |
| `D:\ServOMorph\Jeu pour Nino` | à développer en 3D | prévu, non analysé |
| `D:\ServOMorph\LoomKeeper_v3` | à refaire | prévu, non analysé |
| `D:\ServOMorph\IA_Life` | à continuer | prévu, non analysé |

Intégrer un projet existant : créer `jeux/<nom>/`, y placer le projet Godot, lancer
`python run.py commun`, puis ouvrir `DESIGN/<nom>/cadrage.md`.

## Outils vérifiés (2026-12-16)

| Outil | Constat |
|---|---|
| Godot 4.5 (`D:\Godot`) | import, tests, duel à deux instances et export Windows exécutés sans interface |
| Mixamo (Chrome, profil connecté) | 5 personnages et 19 animations téléchargés |
| Codex (`codex.exe` de l'application, 0.177.4) | `gpt-6.3-astra` en effort `low` répond ; l'ancien CLI npm 0.154.0 le refuse. Non utilisé pour la maquette |
| Blender 4.5.13, ffmpeg | présents, non utilisés pour la maquette |
| Voix (transcription, réponse vocale) | code porté et testé avec des doublures ; jamais exécuté avec un vrai micro ni un vrai modèle |

## Délégation et quotas

- Codex : `gpt-6.3-astra`, effort `low`, plafond 50 % du quota 5 h et 50 % du quota semaine.
- opencode : modèle par défaut uniquement.
- Agents Claude Haiku, Sonnet ou Opus : autorisés, dans le respect des quotas.
- Veille : `_docs/veille_github.md`. Aucun code tiers n'est installé sans validation.
