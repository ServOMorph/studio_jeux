# Tests manuels en attente

## Duel de la Clairière — duel entre deux machines distantes (critère de réussite de la mission)
1. Les deux joueurs sont sur le même réseau ZeroTier.
2. Hôte : `python run.py`, « Héberger ». Invité : `build/DuelClairiere.exe`, adresse ZeroTier de l'hôte, « Rejoindre ».
3. Choisir deux personnages, « Prêt », jouer jusqu'à 2 manches gagnées.
Attendu : les deux écrans affichent le même score et le même vainqueur ; aucun décrochage.
Vérifié à ce jour : uniquement sur une seule machine (deux instances, robots).

## Duel de la Clairière — prise en main au clavier et à la souris
Jouer une manche : déplacement, course, saut, poing, tir à l'arc, parade, esquive, ulti.
Attendu : chaque commande répond ; la caméra suit sans traverser le décor.
Vérifié à ce jour : rien (les robots ne passent pas par le clavier ni la souris).

## Duel de la Clairière — animations des 5 personnages
Regarder chaque personnage marcher, courir, frapper, tirer, rouler, lancer son ulti.
Attendu : pas de membre tordu ni de glissement gênant.
Vérifié à ce jour : deux images fixes (Warrok, Erika, Maria), pas le mouvement.

## Duel de la Clairière — équilibrage et ressenti
Juger les valeurs de `DESIGN/mvp_duel/gdd.md` (section « Décisions prises par la session, à valider »).

## Duel de la Clairière — machine de l'ami (16 Go de RAM)
Lancer `DuelClairiere.exe` sur sa machine. Attendu : jeu fluide.
Vérifié à ce jour : rien.

## Test commenté au micro (StudioPlaytest)
`python run.py -- --playtest`, parler pendant une manche, puis suivre `outils/playtest/README.md`.
Attendu : fichiers WAV audibles, transcription, réponse vocale.
Vérifié à ce jour : journal d'événements écrit ; micro, transcription et voix jamais exécutés en réel.
Préalable : déclarer la session `studio_jeux` dans `vram_lock.py` de VertIA, ou passer `--session-gpu <session déclarée>`.

## CoreDive 3D — premier lancement et prise en main (clavier-souris)
`python run_coredive.py dev`. Nouvelle partie, HUB, entrer dans les Galeries Verdoyantes, se déplacer, sauter, double saut, frapper, miner, franchir une porte.
Attendu : chaque commande répond, la caméra ne traverse pas le décor, les salles s'enchaînent.
Vérifié à ce jour : rien à la main. Le robot traverse le jeu sans passer par le clavier ni la souris, et sans fenêtre.

## CoreDive 3D — qualité des graphismes
Regarder le HUB, chaque biome, chaque boss, l'Arène du Voile et le Miroir.
Attendu : jugement de l'utilisateur (demande : « superbes graphismes »).
Vérifié à ce jour : rien. Aucune capture du jeu n'a été produite ni relue ; décors et ennemis sont des formes construites par le code.

## CoreDive 3D — sons et musiques
Jouer avec le son : chaque action (saut, coup, minage, fabrication, portail, mort, résurrection) et chaque musique (titre, HUB, 4 biomes, boss, Voile, Miroir, victoire, défaite).
Attendu : chaque son correspond à son action, volumes cohérents, boucles sans coupure.
Vérifié à ce jour : les 39 fichiers se chargent ; aucun n'a été écouté. Choix incertains signalés : `mort`, `cicatrice`, `coup_recu`, `saut`.

## CoreDive 3D — menus et interface
Ouvrir titre, pause (Échap), équipement (Tab), fabrication à l'établi, Grimoire, options, contrôles, écran de fin.
Attendu : textes lisibles, navigation à la souris et à la manette.
Vérifié à ce jour : ouverture et fermeture par test automatique (79 contrôles). Défauts connus : le Grimoire s'ouvre défilé jusqu'au premier bouton « Maîtriser » ; lettre de rareté « Commune » presque blanche.

## CoreDive 3D — manette
Jouer une salle à la manette (mappage standard).
Attendu : toutes les actions accessibles.
Vérifié à ce jour : rien.

## CoreDive 3D — difficulté sans aides
Jouer un run sans `--dev-infini` ni `--dev-degats`.
Attendu : biome 1 faisable avec l'équipement de départ ; progression ressentie.
Vérifié à ce jour : rien. Le robot ne réussit qu'avec invulnérabilité et dégâts forcés à 6 ; l'équilibrage n'a pas été fait.

## CoreDive 3D — grappin, salles secrètes, porteurs de recettes, établis de biome
Fabriquer la corde, utiliser le grappin sur une ancre ; trouver une salle secrète ; vaincre un porteur ; utiliser un établi de biome.
Attendu : chaque système fonctionne comme dans le design v3.
Vérifié à ce jour : règles testées (tests automatiques) ; jamais utilisés en jeu par le robot (0 salle secrète visitée).
