# Brief E10 : placer les fenêtres des jeux sur l'écran 3

## Contexte
C-Studio (outils/studio/, Flask) lance les jeux avec « Lancer » (`taches.py`, `Taches.demarrer`, action `lancer`, objet `Groupe` pour les processus). Les jeux s'ouvrent sur l'écran principal ; la démonstration les veut sur l'écran 3 (coordonnées Windows du bureau virtuel : x de 1920 à 3839 ; un autre écran est à x négatif). Cible : coin haut gauche de cet écran, avec un décalage de 50 px en y. Les commandes sont dans `projets.json` : certaines lancent Godot directement, d'autres passent par `python run.py`, `python ../../run_coredive.py` ou `python main.py` (pygame). On ne modifie pas ces jeux.

## À faire
1. Nouveau module `outils/studio/placement.py` (Windows, ctypes user32 seulement, aucune dépendance) :
   - `ecran_cible()` : renvoie le rectangle (x, y, largeur, hauteur) de l'écran dont le coin gauche vaut x=1920 si le bureau virtuel (GetSystemMetrics 76 à 79) le contient et qu'un moniteur y est (EnumDisplayMonitors), sinon `None`.
   - `deplacer_fenetres(pids, rect)` : pour chaque fenêtre visible de premier niveau (EnumWindows) dont le processus (GetWindowThreadProcessId) est dans `pids`, la déplace avec SetWindowPos vers le coin haut gauche de `rect`, sans changer la taille si elle tient dans l'écran.
   - `placer_apres_lancement(fonction_pids, delai=90, pas=1.0)` : fil daemon qui interroge `fonction_pids()` toutes les `pas` secondes jusqu'à `delai` secondes et déplace chaque fenêtre une seule fois (suivre les handles déjà placés). Ne fait rien si `ecran_cible()` est `None`.
2. Brancher dans `serveur.py` ou `taches.py` par le crochet existant `Taches.apres_lancer(identifiant)` : appeler `placer_apres_lancement(lambda: taches.pids(identifiant))`. Ne rien changer au comportement quand l'écran 3 est absent.
3. Tests `outils/studio/tests/test_placement.py` avec simulations (monkeypatch des appels ctypes, aucune fenêtre réelle) : écran absent donc rien ; fenêtre d'un autre pid non touchée ; fenêtre placée une seule fois ; le crochet est appelé au lancement.

## Interdits
- Ne pas modifier `web/atelier.js`, `web/atelier.css`, `tests/test_atelier.py`, ni les jeux, ni `projets.json`.
- Aucun commit, aucun lancement de jeu ou de serveur, aucun redémarrage de C-Studio, aucune installation.
- Pas d'emoji, pas de commentaire décoratif.

## Critère de fin
`python -m pytest outils/studio/tests -q` : tout passe (388 attendus au moins, plus les nouveaux). `python -m py_compile outils/studio/placement.py`. Rapport : fichiers touchés, limites (une fenêtre Godot en plein écran exclusif peut se rouvrir sur l'écran principal : le dire si connu).
