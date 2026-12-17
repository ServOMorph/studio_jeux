# Agent des overlays : file d'attente sans chevauchement

## Contraintes opencode
- Écrire uniquement dans `outils/bureau/` : `overlays.py` (nouveau), `tests/test_overlays.py` (nouveau, dossier à créer), et `annonce.py` seulement pour lui ajouter l'option décrite au point 3. Ne toucher à rien d'autre.
- Python standard seulement (tkinter, ctypes, json, pathlib, subprocess). Aucune dépendance nouvelle, aucun accès web, aucun secret.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `git status`, `git diff`. Ne lance jamais `overlays.py servir` ni `annonce.py` pour de vrai : ils ouvrent des fenêtres sur l'écran de l'utilisateur. Les tests remplacent l'affichage par une fonction factice.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes en français avec accents.

## Demande de l'utilisateur
« Crée un agent qui va gérer les overlays, il va devoir réceptionner les demandes des autres sessions, les accepter sans validation de l'utilisateur et les planifier de façon que plusieurs overlays ne se chevauchent pas et laisser 3 s entre chaque overlay ; ils s'afficheront tous sur l'écran principal, intégrés parfaitement au design de l'appli. »

L'existant : `outils/bureau/annonce.py "<texte>" <durée s> [--muet]` affiche un overlay tkinter avec un son, sur l'écran de la fenêtre active. Lis-le d'abord. Aujourd'hui chaque session l'appelle directement, donc deux overlays peuvent se superposer.

## À livrer
1. `overlays.py demander "<texte>" [--duree 6] [--origine <nom de session>] [--muet] [--priorite normale|urgent]` : ajoute une demande à la file `outils/bureau/donnees/overlays_file.json` (dossier créé au besoin, écriture atomique, verrou par fichier `.lock` pour les écritures concurrentes de plusieurs sessions), rend aussitôt la main et affiche l'identifiant et la position dans la file. Texte limité à 200 caractères, durée bornée de 2 à 30 secondes. Aucune validation de l'utilisateur.
2. `overlays.py servir` : boucle de l'agent. Prend la demande la plus ancienne (les `urgent` d'abord), l'affiche, attend sa fin, attend 3 secondes, passe à la suivante. Un seul serveur à la fois (verrou avec le pid ; un verrou dont le processus n'existe plus est repris). `demander` démarre le serveur en arrière-plan s'il ne tourne pas (processus détaché, sans console), pour qu'aucune session n'ait à s'en soucier. Le serveur s'arrête seul après 10 minutes sans demande.
3. Affichage sur l'écran principal, toujours : ajoute à `annonce.py` une option `--principal` (rectangle de travail du moniteur principal, pas celui de la fenêtre active) et un mode importable `afficher(texte, duree, muet, principal)` que `overlays.py` appelle dans un sous-processus. Le comportement actuel d'`annonce.py` sans option ne change pas.
4. Aspect : reprendre la charte de l'appli plutôt que les couleurs actuelles quand `--principal` est utilisé : fond `#011a37`, texte crème `#fadba4`, filet et accent or `#f8b521`, police Georgia. Bandeau en haut de l'écran, coins arrondis si tkinter le permet simplement, apparition et disparition en fondu (attribut `-alpha`). Les valeurs de style sont regroupées dans un dictionnaire `STYLE` en tête de fichier : elles seront ajustées plus tard d'après des images de référence.
5. `overlays.py etat` : file en attente, overlay en cours, dix derniers affichés (journal `overlays_journal.json`, borné à 200 entrées). `overlays.py vider` : retire les demandes en attente.
6. Tests `outils/bureau/tests/test_overlays.py` (affichage factice, horloge et attente injectées) : ordre d'arrivée, `urgent` d'abord, jamais deux affichages en même temps, 3 secondes entre deux, bornes de texte et de durée, deux écritures concurrentes sans perte, verrou d'un serveur mort repris, `vider`.

## Rapport attendu
Fichiers créés et modifiés, résultat de pytest (nombres), points ouverts, et la ligne de commande exacte que les autres sessions doivent utiliser.
