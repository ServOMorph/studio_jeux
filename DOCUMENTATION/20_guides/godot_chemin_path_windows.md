---
type: guide
description: Piège Godot sous Windows : passer à --path un chemin à barres obliques quand on lance Godot depuis Python
tags: godot, windows, python, test, piege
maj: 2026-12-16
---

# Godot lancé depuis Python : chemin de `--path` sous Windows

## Symptôme

Un script Python lance Godot sans interface (`--headless --path <projet>`) et ne rend jamais la main : aucun résultat, aucun message d'erreur exploitable.

## Constat

Observé le 2026-12-16 sur `jeux/duel_clairiere/tools/test_reseau.py`, avec Godot 4.5 :

- avec `--path` reçu de `str(RACINE)` (chemin Windows à barres inverses), le test réseau restait bloqué ; trois essais, environ 20 minutes perdues ;
- avec `RACINE.as_posix()` (barres obliques), le même test aboutit en une quinzaine de secondes.

La sortie des deux exemplaires a été redirigée vers des fichiers dans la même correction. Le chemin est la cause retenue ; l'effet isolé de chaque changement n'a pas été mesuré.

## Règle

Dans tout script Python qui lance Godot :

- passer les chemins avec `Path.as_posix()`, pour `--path` comme pour `cwd` ;
- écrire la sortie de chaque exemplaire dans un fichier journal plutôt que dans un tube, et fermer l'entrée standard (`stdin=subprocess.DEVNULL`) ;
- fixer un délai maximal à l'attente, pour qu'un blocage produise un échec lisible.

## Exemple

Extrait de `jeux/duel_clairiere/tools/test_reseau.py` :

```python
processus = subprocess.Popen(
    [GODOT, "--headless", "--path", RACINE.as_posix(), "--"] + arguments,
    stdout=fichier, stderr=subprocess.STDOUT,
    stdin=subprocess.DEVNULL, cwd=RACINE.as_posix())
```

## Source

`jeux/duel_clairiere/tools/test_reseau.py`, lancé par `python run.py reseau` depuis la racine du projet.
