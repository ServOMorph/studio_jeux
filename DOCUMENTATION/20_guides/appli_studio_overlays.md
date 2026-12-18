---
type: guide
description: Overlays de notification de C-Studio : file partagée, mode « à valider », affichage sur l'écran principal, journal et commandes
tags: appli-studio, overlays, notifications, utilisation
maj: 2026-12-17
---

# Overlays de notification

Décrit `outils/bureau/overlays.py` et `outils/bureau/annonce.py`.

Les overlays sont des bandeaux de notification affichés par-dessus C-Studio ou l'écran, demandés par les sessions de travail. Une file partagée les sérialise : un seul overlay s'affiche à la fois, avec 3 secondes d'écart entre deux affichages. Les demandes et l'historique sont dans `outils/bureau/donnees/`.

## Commandes

```text
python outils/bureau/overlays.py demander "<texte>" [--duree 6] [--origine <session>] [--muet]
   [--priorite normale|urgent] [--auto] [--attente 28800] [--attendre]
python outils/bureau/overlays.py presse_papiers "<texte>" [--origine <session>]
python outils/bureau/overlays.py servir
python outils/bureau/overlays.py etat
python outils/bureau/overlays.py vider
```

- `demander` ajoute une demande à la file, affiche « Demande <id> enregistrée, position <n> dans la file. » et rend la main, sauf avec `--attendre`. Il démarre en arrière-plan le serveur d'overlays s'il ne tourne pas déjà.
- `presse_papiers` est le raccourci pour signaler une copie dans le presse-papiers : il préfixe le texte par « Presse-papiers : » et demande une validation.
- `servir` est la boucle de l'agent des overlays : un seul serveur tourne à la fois (verrou avec PID ; un verrou dont le processus n'existe plus est repris). Sans demande pendant 10 minutes, le serveur s'arrête seul.
- `etat` affiche le nombre de demandes en attente avec leur position, priorité, texte et origine, l'overlay en cours (avec la mention « [à valider] » s'il attend une validation) et les dix derniers affichages du journal, avec pour chacun le résultat de validation et l'heure.
- `vider` retire les demandes en attente et affiche « N demande(s) retirée(s). ». L'overlay en cours et le journal ne sont pas touchés.

## Options de `demander`

| Option | Effet |
|---|---|
| texte | obligatoire ; espaces normalisés, 200 caractères au plus ; vide refuse la commande (code 2) |
| `--duree N` | durée d'affichage en secondes, 6 par défaut, bornée de 2 à 30 |
| `--origine <texte>` | libellé d'origine (80 caractères au plus), affiché dans l'état et le journal |
| `--muet` | ne joue pas le son d'annonce |
| `--priorite normale\|urgent` | `urgent` passe devant les demandes normales ; l'ordre à l'intérieur d'une priorité est celui de la file |
| `--valider` | mode validation, actif par défaut |
| `--auto` | désactive la validation : l'overlay se ferme seul après sa durée (ou au clic / Échap) |
| `--attente N` | en mode validation, délai maximal d'attente en secondes, 28 800 par défaut (8 h), borné de 10 à 28 800 |
| `--attendre` | exige la validation ; la commande attend la fin de l'overlay et sort avec le code 0 s'il a été validé, 1 sinon (délai calculé depuis sa position dans la file) |

`--attendre` sans validation est refusé avec « --attendre exige --valider ».

## Affichage et validation

- En mode validé (par défaut), l'overlay est une pilule avec une coche dans l'en-tête de la fenêtre C-Studio si elle est trouvée (titre de fenêtre « C-Studio » et page visible), sinon en haut de l'écran principal. Le texte est coupé en titre et ligne sur un retour à la ligne, « : » ou « | ».
- Un overlay à valider reste affiché jusqu'à ce que l'utilisateur clique sur la pilule, appuie sur Entrée ou Espace (validé), ou appuie sur Échap ou atteigne `--attente` (non validé). Il ne bloque pas indéfiniment la file.
- En mode `--auto`, l'annonce classique s'affiche sur la fenêtre active, avec le son sauf `--muet`, et se ferme après la durée ou au clic / Échap.
- Le journal `donnees/overlays_journal.json` garde les 200 derniers affichages avec l'identifiant, le texte, l'origine, la priorité, la durée, le début, la fin, et pour les overlays à valider `valider`, `valide` et `valide_a`. Un overlay en cours est inscrit dans `overlays_courant.json`, retiré à la fin.

## Fichiers et verrous

- `donnees/overlays_file.json` : file `prochain_id` et `demandes` ; chaque demande porte `id`, `texte`, `duree`, `muet`, `origine`, `priorite`, `cree`, `valider`, `attente`.
- `donnees/overlays_journal.json` : journal borné à 200 entrées.
- `donnees/overlays_courant.json` : overlay en cours.
- `donnees/.lock` : verrou des écritures concurrentes, repris s'il est périmé (15 s) ; `donnees/overlays_serveur.lock` : verrou du serveur avec son PID. Les écritures sont atomiques (fichier temporaire puis renommage).
- Les sous-commandes `demander` et `presse_papiers` créent le dossier `donnees/` au besoin.

## Limites connues

- L'affichage repose sur Windows : `annonce.py` utilise tkinter, ctypes et `winsound`.
- Un overlay ne porte ni image, ni bouton d'action personnalisé : en mode validé, seule la validation par clic, Entrée ou Espace (ou la fermeture par Échap / délai) est possible.
- La commande ne lance pas `servir` ni `annonce.py` pour de vrai lors d'un contrôle : ces commandes ouvrent des fenêtres sur l'écran de l'utilisateur. Ne lancer `servir`, `demander` ou `annonce.py` que sur demande explicite.
- Un `--duree` n'est pas utilisé comme délai de fermeture en mode validé : c'est `--attente` qui borne l'attente.
- En cas d'erreur d'option (option inconnue, valeur manquante, texte vide), le message est écrit sur la sortie d'erreur et le code de retour vaut 2.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/bureau/overlays.py`, `outils/bureau/annonce.py`.
