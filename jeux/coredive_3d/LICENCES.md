# Licences des assets — CoreDive Challenge 3D

## Personnages (hors git)
Modèles et animations Mixamo (paladin, warrok, akai, maria), recopiés depuis
`jeux/duel_clairiere/assets/mixamo/` dans `assets/mixamo/`. Ils ne sont pas versionnés
(`.gitignore` : `jeux/*/assets/mixamo/`, `*.fbx`). Conditions d'usage : celles du compte Mixamo
de l'utilisateur ; elles n'ont pas été relues pendant cette mission.

## Décors, ennemis, effets, interface
Construits par le code (`addons/studio_monde3d/fabrique.gd`, `data/ennemis.json`, `scripts/ui/`),
sauf les deux modèles de `assets/modeles/`, chargés par `scripts/modeles.gd` (repli sur les formes
construites par le code si un fichier manque).

| Fichier | Œuvre d'origine | Auteur | Page | Licence lue | Traitement |
|---|---|---|---|---|---|
| modeles/arch_gate.glb (et sa texture extraite à l'import) | Arch Gate | Kay Lousberg | https://poly.pizza/m/fdpw2itXb8 | CC0 1.0, lue dans les données de la page le 2026-12-18 | fichier d'origine ; les deux grilles sont retirées par le code, surface lumineuse du portail faite par le code |
| modeles/etabli.glb | CoreDiveEtabli.glb, production interne (Codex, atelier Anim3D, `D:\ServOMorph\Anim3D\productions\20261218-005726-RetoucheEtabli\`) | studio | — | production du studio | cristal recoloré par niveau d'établi par le code |

## Polices
Police par défaut de Godot.

## Audio

Tous les fichiers de `assets/audio/` proviennent d'œuvres publiées sous licence CC0 1.0 (domaine public, https://creativecommons.org/publicdomain/zero/1.0/). La licence a été lue sur la page OpenGameArt de chaque œuvre le 2026-12-16. Les auteurs sont identifiés par leur compte OpenGameArt. Les packs Kenney proviennent du compte officiel `kenney` sur OpenGameArt (kenney.nl refusait le téléchargement automatisé).

Traitement commun aux effets : conversion mono 44,1 kHz, suppression du silence initial (seuil -50 dB), normalisation RMS (moyenne -20 dBFS, crête plafonnée à -1 dBFS), micro-fondus d'entrée/sortie, encodage OGG Vorbis `-q:a 5`.
Traitement commun aux musiques : `loudnorm` (I=-18 LUFS, TP=-1,5 dB, LRA=11), stéréo 44,1 kHz, durée d'origine conservée, encodage OGG Vorbis `-q:a 5`, boucle activée à l'import.

## Effets

| Fichier | Pack / œuvre d'origine | Auteur | Page | Licence lue | Fichier source dans le pack | Traitement spécifique |
|---|---|---|---|---|---|---|
| effets/saut.ogg | 50 RPG sound effects | kenney | https://opengameart.org/content/50-rpg-sound-effects | CC0 | RPGsounds_Kenney.zip : OGG/cloth3.ogg | aucun |
| effets/double_saut.ogg | 63 Digital sound effects | kenney | https://opengameart.org/content/63-digital-sound-effects-lasers-phasers-space-etc | CC0 | Digital_SFX_Set.zip : phaseJump1.mp3 | transposé x0,8 |
| effets/atterrissage.ogg | 50 RPG sound effects | kenney | https://opengameart.org/content/50-rpg-sound-effects | CC0 | OGG/dropLeather.ogg | aucun |
| effets/pas.ogg | 50 RPG sound effects | kenney | https://opengameart.org/content/50-rpg-sound-effects | CC0 | OGG/footstep00.ogg | aucun |
| effets/attaque_melee.ogg | 20 Sword Sound Effects (Attacks and Clashes) | starninjas | https://opengameart.org/content/20-sword-sound-effects-attacks-and-clashes | CC0 | sword_-_starninjas_1.zip : sword.4.ogg | aucun |
| effets/attaque_distance.ogg | 80 CC0 RPG SFX | rubberduck | https://opengameart.org/content/80-cc0-rpg-sfx | CC0 | 80-CC0-RPG-SFX_0.zip : spell_01.ogg | aucun |
| effets/impact.ogg | 75 CC0 breaking / falling / hit sfx | rubberduck | https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx | CC0 | sfx_breaking_and_falling.zip : bfh1_hit_03.ogg | aucun |
| effets/coup_recu.ogg | 80 CC0 creature SFX | rubberduck | https://opengameart.org/content/80-cc0-creature-sfx | CC0 | 80-CC0-creature-SFX_0.zip : grunt_02.ogg | aucun |
| effets/minage.ogg | 75 CC0 breaking / falling / hit sfx | rubberduck | https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx | CC0 | bfh1_rock_hit_01.ogg | aucun |
| effets/minerai_casse.ogg | 75 CC0 breaking / falling / hit sfx | rubberduck | https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx | CC0 | bfh1_rock_breaking_02.ogg | aucun |
| effets/fabrication.ogg | 100 CC0 SFX | rubberduck | https://opengameart.org/content/100-cc0-sfx | CC0 | 100-CC0-SFX_0.zip : tools_01.ogg | aucun |
| effets/decouverte_recette.ogg | 85 Short music jingles | kenney | https://opengameart.org/content/85-short-music-jingles | CC0 | jingleSounds_Kenney.zip : OGG/jingles_STEEL/jingles_STEEL04.ogg | aucun |
| effets/maitrise_recette.ogg | 85 Short music jingles | kenney | https://opengameart.org/content/85-short-music-jingles | CC0 | OGG/jingles_STEEL/jingles_STEEL07.ogg | aucun |
| effets/mort.ogg | Sci-Fi Sounds | kenney | https://opengameart.org/content/sci-fi-sounds | CC0 | sci-fi_sounds.zip : Audio/lowFrequency_explosion_001.ogg | aucun |
| effets/resurrection.ogg | 63 Digital sound effects | kenney | https://opengameart.org/content/63-digital-sound-effects-lasers-phasers-space-etc | CC0 | powerUp3.mp3 | transposé x0,85 |
| effets/victoire_boss.ogg | 85 Short music jingles | kenney | https://opengameart.org/content/85-short-music-jingles | CC0 | OGG/jingles_STEEL/jingles_STEEL01.ogg | aucun |
| effets/menu_ouvrir.ogg | Interface Sounds | kenney | https://opengameart.org/content/interface-sounds | CC0 | kenney_interfaceSounds.zip : Audio/open_002.ogg | aucun |
| effets/menu_valider.ogg | Interface Sounds | kenney | https://opengameart.org/content/interface-sounds | CC0 | Audio/confirmation_001.ogg | aucun |
| effets/menu_refus.ogg | Interface Sounds | kenney | https://opengameart.org/content/interface-sounds | CC0 | Audio/error_002.ogg | aucun |
| effets/grappin.ogg | 80 CC0 RPG SFX | rubberduck | https://opengameart.org/content/80-cc0-rpg-sfx | CC0 | chain_03.ogg | aucun |
| effets/portail.ogg | Teleport Spell | ogrebane | https://opengameart.org/content/teleport-spell | CC0 | teleport.wav | aucun |
| effets/potion.ogg | Liquid Bottle Drink Set | qubodup | https://opengameart.org/content/liquid-bottle-drink-set | CC0 | qubodup-bottle-and-drink-sounds.7z : bottle-open-02.flac + swallow-02.flac | concaténation des deux sons |
| effets/explosion.ogg | Sci-Fi Sounds | kenney | https://opengameart.org/content/sci-fi-sounds | CC0 | Audio/explosionCrunch_002.ogg | aucun |
| effets/alerte_zone.ogg | 100 CC0 SFX | rubberduck | https://opengameart.org/content/100-cc0-sfx | CC0 | gong_01.ogg | aucun |
| effets/tir_ennemi.ogg | 80 CC0 RPG SFX | rubberduck | https://opengameart.org/content/80-cc0-rpg-sfx | CC0 | spell_fire_07.ogg | aucun |
| effets/ennemi_mort.ogg | 80 CC0 RPG SFX | rubberduck | https://opengameart.org/content/80-cc0-rpg-sfx | CC0 | creature_die_01.ogg | aucun |
| effets/boss_rugit.ogg | Big scary troll sounds | darsycho | https://opengameart.org/content/big-scary-troll-sounds | CC0 | troll-roars.ogg | extrait 6,95 s à 8,95 s, transposé x0,8 |
| effets/cicatrice.ogg | 80 CC0 RPG SFX | rubberduck | https://opengameart.org/content/80-cc0-rpg-sfx | CC0 | spell_02.ogg | transposé x0,7 |

## Musiques

| Fichier | Œuvre d'origine | Auteur | Page | Licence lue | Fichier source | Traitement spécifique |
|---|---|---|---|---|---|---|
| musiques/titre.ogg | Sirens in Darkness | cynicmusic (The Cynic Project) | https://opengameart.org/content/sirens-in-darkness | CC0 | 012_Sirens_in_Darkness.mp3 | aucun (crédit souhaité par l'auteur, non obligatoire) |
| musiques/hub.ogg | Lonely Echoes | tsorthan-grove | https://opengameart.org/content/lonely-echoes | CC0 | lonely_echoes_loop.flac | rééchantillonné 48 kHz vers 44,1 kHz |
| musiques/biome1.ogg | Deep Humidity | tinyworlds | https://opengameart.org/content/deep-humidity | CC0 | deep-humidity.ogg | mono dupliqué en stéréo |
| musiques/biome2.ogg | Dark Cavern Ambient | paul-wortmann | https://opengameart.org/content/dark-cavern-ambient | CC0 | dark_cavern_ambient_002.ogg (version en boucle continue) | aucun |
| musiques/biome3.ogg | Harmony in the Mists | tsorthan-grove | https://opengameart.org/content/harmony-in-the-mists | CC0 | harmony_in_the_mists_loop.flac | rééchantillonné 48 kHz vers 44,1 kHz |
| musiques/biome4.ogg | Heavy Dungeon | mintodog | https://opengameart.org/content/heavy-dungeon | CC0 | heavy_dungeon_bpm160.ogg | aucun |
| musiques/boss.ogg | Boss Battle Music (Epic Boss Battle) | subspaceaudio (Juhani Junkala) | https://opengameart.org/content/boss-battle-music | CC0 | Juhani Junkala - Epic Boss Battle [Seamlessly Looping].wav | aucun |
| musiques/voile.ogg | Whispers in the Fog | ruhinre | https://opengameart.org/content/whispers-in-the-fog | CC0 | whispers_in_the_fog.ogg | aucun |
| musiques/miroir.ogg | The Final Battle | skrjablin | https://opengameart.org/content/the-final-battle | CC0 | the_final_battle.ogg | aucun |
| musiques/victoire.ogg | Medieval: Victory Theme | randommind | https://opengameart.org/content/medieval-victory-theme | CC0 | victory.wav | aucun |
| musiques/defaite.ogg | Medieval: Defeat Theme | randommind | https://opengameart.org/content/medieval-defeat-theme | CC0 | defeat.wav | aucun |
