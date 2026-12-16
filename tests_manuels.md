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
