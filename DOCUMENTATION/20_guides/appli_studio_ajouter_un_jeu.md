---
type: guide
description: Ajouter un jeu à l'application C-Studio : entrée de projets.json, champs, commandes, vérification
tags: appli-studio, registre, procedure
maj: 2026-12-19
---

# Ajouter un jeu au studio

Procédure déduite du code : aucun ajout de jeu n'a été essayé (non constaté).

## 1. Ajouter l'entrée

Dans `outils/studio/projets.json`, ajouter un objet à la liste `projets`. L'ordre de la liste est l'ordre d'affichage.

```json
{
  "id": "mon_jeu",
  "nom": "Mon jeu",
  "dossier": "D:/ServOMorph/MonJeu",
  "moteur": "Godot 4.5",
  "lancer": ["python", "run.py"],
  "tester": [],
  "note": "Aucune commande de tests trouvée.",
  "image": "ruines.png",
  "modes": {"solo": "IA pour les adversaires"},
  "etat": {
    "signals": "_contexte/signals.md",
    "roadmaps": ["roadmap_dynamique.md", "roadmap.md"],
    "tests_manuels": "tests_manuels.md"
  }
}
```

## 2. Champs

| Champ | Rôle |
|---|---|
| `id` | identifiant unique, obligatoire ; sert aussi de nom au fichier des retours |
| `nom` | titre de la carte, obligatoire |
| `dossier` | dossier du projet, obligatoire ; les commandes s'y exécutent et les fichiers d'état y sont lus |
| `moteur` | texte affiché sur la fiche |
| `lancer`, `tester` | commande en liste, un argument par élément ; `[]` rend le bouton inactif |
| `note` | texte sur la fiche, par exemple la raison d'un bouton inactif |
| `image` | nom d'un fichier de `DESIGN/appli_studio/maquette/img/` |
| `en_dev` | facultatif : `true` affiche « En cours de dev » sur la carte ; le filtre « En cours de dev » de la page Jeux ne garde que ces projets |
| `vram` | facultatif : `{"gb": ..., "minutes": ...}` pour la réservation de la carte graphique au lancement (1,0 Go et 30 minutes par défaut) |
| `ram_go` | facultatif : mémoire vive libre exigée au lancement, 2,0 Go par défaut |
| `etat.signals` | fichier dont la section « Actions ouvertes » est lue |
| `etat.roadmaps` | le premier fichier existant et non vide fournit la section « À faire » |
| `etat.tests_manuels` | chaque section `##` compte pour un test |
| `etat.filtre_tests_manuels` | facultatif : ne garder que les sections dont le titre contient ce mot |
| `modes` | facultatif : texte par mode, clés `solo`, `ecran_scinde`, `distance`, `plus` ; une clé absente affiche « à définir » |
| `assets` | facultatif : dossiers à parcourir par la page Assets ; absent, tout le projet |
| `retours` | facultatif : fichier de retours lu par le jeu ; absent, stockage dans `donnees/retours/` |

Tous les chemins sous `etat` sont relatifs à `dossier`.

## 3. Règles sur les commandes

- Écrire seulement une commande lue dans le projet (README, lanceur). Introuvable : laisser `[]` et le dire dans `note`, ne pas deviner.
- Le mot `python` est remplacé par l'interpréteur qui fait tourner le serveur.
- Pas de shell : ni `&&`, ni redirection, ni variable d'environnement dans la commande.
- Avant d'activer un bouton, lire ce que fait la commande : voir [les pièges](appli_studio_pieges.md).
- Avant d'activer « Tester », vérifier ce que les tests écrivent ; s'ils touchent une sauvegarde ou un fichier suivi, laisser `[]` et l'expliquer dans `note`.
- Dès que `lancer` n'est pas vide, le serveur marque le projet `reserve_vram` et l'interface fait passer le bouton **Lancer** par la préparation de lancement (jeton de carte graphique, mémoire vive, vérifications) ; détail dans [Lancer un jeu depuis C-Studio](appli_studio_lancement_jeu.md).

## 4. Retours

- Sans `retours` : la fiche annonce « Conservé dans le studio, non transmis à une session ».
- Avec `retours` : la fiche annonce « Transmis au fichier de retours du jeu », et l'application écrit dans ce fichier (ajout, statut, réponse), après une copie datée.
- Ne l'ajouter que si le jeu a un outil qui lit une liste JSON au format de `outils/studio/retours.py`. Les variables comme `%APPDATA%` sont développées dans ce champ seulement.

## 5. Vérifier

1. Ne pas faire cet ajout pendant un contrôle ni pendant que l'application est ouverte : voir [les pièges](appli_studio_pieges.md).
2. Lancer `python -m pytest outils/studio/tests -q`.
3. Arrêter le serveur puis relancer `python run_studio.py` : le registre n'est lu qu'au démarrage.
4. Contrôler la carte, puis essayer les boutons actifs.

Un JSON invalide empêche le serveur de démarrer. `test_registre` contrôle la forme de chaque entrée (`id`, `nom`, `dossier`, commandes en listes de textes) sans fixer le nombre de projets.

## Sources

`outils/studio/projets.json`, `outils/studio/serveur.py`, `outils/studio/etat.py`, `outils/studio/taches.py`, `outils/studio/phases.py`, `outils/studio/retours.py`, `outils/studio/vram.py`, `outils/studio/preparation.py`, `CODEUR/brief_tranche1.md`.
