# Duel de la Clairière

Duel PvP 3D à 2 joueurs distants (Godot 4.5). Design : `DESIGN/mvp_duel/`.

## Lancer (depuis la racine du studio)
```
python run.py                 jeu (exécutable si présent, sinon Godot)
python run.py dev             jeu depuis Godot
python run.py tests           tests des règles
python run.py reseau          duel automatique hôte + client sur cette machine
python run.py export          reconstruit build/DuelClairiere.exe
```

## Jouer à deux à distance
1. Les deux machines rejoignent le même réseau ZeroTier.
2. L'hôte lance le jeu, clique « Héberger » : le salon affiche les adresses de sa machine.
   Windows peut demander d'autoriser le jeu dans le pare-feu (UDP 24555) : accepter.
3. L'invité saisit l'adresse ZeroTier de l'hôte et clique « Rejoindre ».
4. Chacun choisit un personnage puis « Prêt ». Le duel démarre quand les deux sont prêts.

L'invité n'a besoin que de `build/DuelClairiere.exe` (fichier unique).

## Commandes
ZQSD bouger, Maj courir, Espace sauter, clic gauche poing, clic droit maintenu puis relâché tir à
l'arc, Ctrl parade, A esquive, E ulti (jauge pleine), Échap libère la souris.

## Test commenté au micro
`python run.py -- --playtest` enregistre le micro et le journal des événements. Chaîne complète :
`outils/playtest/README.md`.

## Assets
`assets/mixamo/` (5 personnages, 19 animations, FBX) vient de Mixamo et n'est pas versionné : les
assets Mixamo sont utilisables dans un jeu mais pas redistribuables bruts. Sans ces fichiers, les
personnages s'affichent en capsules.

## Options de test
`--heberger`, `--rejoindre=IP`, `--perso=<id>`, `--bot`, `--quitter-fin`, `--vitesse=N`,
`--jauge-pleine`, `--capture=<préfixe>`.
