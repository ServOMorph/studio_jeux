# E7 : « Lancer » depuis C-Studio (2026-12-17)

Instance 4199 à part (pas le 4100), registre copié, `APPDATA` isolé, CoreDive 3D lancé sur une copie. Bouton « Lancer » cliqué dans la page.

| Jeu | Lancement | Écran 3 |
|---|---|---|
| Nuit Cendrée | lancé, fenêtre « Nuit Cendrée » plein écran | non : ouvert sur le principal ; placement corrigé non rejoué |
| Jeu pour Nino (2D) | lancé | oui (x=1992), avec `--position 3920,50` ajouté dans ma copie |
| CoreDive 3D (copie) | lancé, plein écran | non : ouvert sur le principal ; placement corrigé non rejoué |
| Ponganoid v6 | lancé | oui (x=1992), avec `SDL_VIDEO_WINDOW_POS` |

Aucune erreur de lancement. Tous les processus que j'ai lancés sont fermés.

## Constats
1. **C-Studio ne place pas les fenêtres des jeux** (`taches.py` : lancement direct). Godot compte les positions depuis le bord gauche du bureau : un écran est à x=-1920, donc viser l'écran 3 demande `--position 3920,50`. Mon premier essai à 2000 a ouvert Nino, CoreDive et Nuit Cendrée sur l'écran principal (Nuit Cendrée environ 2 min).
2. **CoreDive 3D : « Lancer » réserve désormais la carte graphique** (commit e384e4c, arrivé pendant le contrôle). La carte étant détenue par `creation_llm`, la page affiche l'attente et le verrou demande la pause de l'entraînement. Un clic en démonstration fait donc les deux.

## Effet de mon essai sur le verrou de VertIA
- 19:29:14 : mon clic a mis `studio_jeux` dans la file et créé `pause_creation_llm.flag`. Demande annulée à 19:30 (file vide). Le drapeau reste : `cancel` ne le retire pas.
- `creation_llm/checkpoints_369m/log.csv` s'arrête à 19:25:07 (pas 110620), avant mon premier lancement (19:26:55). Aucun processus `run_369m.py` à 19:33, alors que le verrou reste à `creation_llm` jusqu'au 18/12 19:05. Cause de l'arrêt non établie. Rien modifié côté VertIA.

## Sauvegardes et dépôts
- Sauvegardes Godot écrites dans le dossier temporaire isolé.
- `git status` : Ponganoid propre, Jeu pour Nino inchangé (32 entrées), Jeux_Claude passé de 46 à 48 pendant que des tests d'une autre session y tournaient (non attribué).

Non contrôlé : le bouton « Lancer » de l'application sur 4100, la réservation GPU menée jusqu'au lancement.
