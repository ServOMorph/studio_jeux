# Tranche 12 : onglet « Orchestrateur »

Demande de l'utilisateur du 2026-12-17 : « un onglet orchestrateur qui me permet de voir exactement où tu en es, que je puisse avoir accès aux infos de façon progressive par mes clics ».

Travail dans `CODEUR/atelier/studio/`, port 4198, sans fenêtre ou écran 3. Base : commit e1b2891.

## Principe : trois niveaux, chacun ouvert par un clic
1. **Vue d'ensemble** (visible sans clic, tient à l'écran) :
   - la tâche en cours de l'orchestrateur (une phrase) et depuis quand ;
   - une ligne par agent (Orchestrateur, DESIGN, CODEUR, TESTEUR, DOCUMENTATION) : état et tâche, d'après l'activité déclarée (`equipe.py`) ;
   - « Ce qui vous attend » : nombre de décisions et d'essais en attente de l'utilisateur ;
   - la liste des tranches (numéro, titre, statut : à faire, en cours, livrée, intégrée, contrôlée), la plus récente en haut.
2. **Détail d'un élément** (clic sur une ligne) : résumé de la tranche (titre et premières lignes du brief, commit, date, résultat du contrôle en une ligne), ou liste des points en attente, ou dernières lignes du journal pour un agent.
3. **Document source** (clic sur « Voir le document ») : brief, bilan du TESTEUR, entrée complète de la roadmap ou du journal, affichés par le lecteur de documents existant (rendu Markdown), sans quitter l'onglet.

Un fil d'Ariane ou un bouton Retour permet de remonter. Rien n'est chargé avant le clic qui le demande.

## Sources (lecture seule, aucune nouvelle saisie obligatoire)
- `roadmap_dynamique.md` : sections « Boîte d'entrée », « En cours », « À faire », « En attente de moi ».
- `_contexte/journal_session.md` : lignes `date | type | texte` (les 30 dernières au niveau 2, tout au niveau 3).
- `CODEUR/brief_tranche<N>.md` (titre = première ligne) et `TESTEUR/bilan_tranche<N>*.md`.
- `git log` du dépôt : commits dont le message contient « tranche N ».
- `tests_manuels.md` : titres des sections.
- Activité déclarée des agents (existant).
- Statut d'une tranche : déduit (brief seul = à faire ou en cours ; commit = intégrée ; bilan = contrôlée), et surchargé par `donnees/orchestrateur.json` si présent.

## Ce que l'orchestrateur déclare
- `python orchestrateur.py tache "<texte>"` : tâche en cours (horodatée).
- `python orchestrateur.py tranche <N> <statut>` : statut explicite.
- Écrit `donnees/orchestrateur.json` par `ecrire_json`. L'onglet marche aussi sans ce fichier.

## Interface
- Entrée « Orchestrateur » dans la barre de gauche, même habillage que les autres onglets, titre centré.
- Rafraîchissement automatique de la vue d'ensemble toutes les 5 secondes, sans refermer ce que l'utilisateur a ouvert.
- Écran de chat propre à l'onglet (`orchestrateur`, ou `orchestrateur/tranche-<N>` quand une tranche est ouverte), pour que les questions portent sur l'élément affiché ; le bloc de contexte du chat (tranche 11) décrit l'élément ouvert.
- Pas de défilement de page de 1280x720 à 1920x1040 ; les listes longues défilent dans leur cadre. Aucun texte sous 11 px.

## Contraintes
- Routes GET seulement, mêmes contrôles Host/Origin. Seuls les fichiers listés ci-dessus sont servis (pas de chemin libre fourni par le client).
- Un fichier absent ou mal formé ne casse pas l'onglet : la partie concernée affiche « non disponible ».
- Aucune installation. Tests pytest sur l'analyse de la roadmap, du journal, des tranches et sur les routes.

## Livraison
Fichiers modifiés, résultat de pytest, captures à 1280x720 et 1920x1040 des trois niveaux, ce qui n'a pas été constaté.
