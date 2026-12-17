# Tranche 31 : menu latéral en 5 groupes, sous-onglets en haut de page

Décision de l'utilisateur (2026-12-17, 20:30) : 15 onglets au premier niveau, c'est trop. Regroupement choisi par lui, à respecter à la lettre :

| Groupe (menu de gauche) | Sous-onglets, dans cet ordre (valeurs `data-page` existantes) |
|---|---|
| Jeux | jeux, tests, consoles |
| Création | assets, design, titrage, videos |
| Agents | orchestrateur, equipe, rd, prompts |
| Pilotage | planning, studio |
| Réglages | miseenpage, manette |

Écriture autorisée : `CODEUR/atelier_sous_onglets/studio/` seulement (copie de `outils/studio/` au commit 08c3988). Aucune installation, aucun commit, aucun navigateur visible, aucun serveur sur le port 4100.

## À faire
1. `web/index.html` : le menu `aside.side` ne contient plus que 5 boutons de groupe (`data-groupe="jeux|creation|agents|pilotage|reglages"`), chacun avec une icône existante de `/img/` (manette.png, icone-assets.png, fusee.png, icone-studio.png ; Réglages : libellé texte si aucune icône ne convient) et son libellé visible sous l'icône (classe `repli` affichée). Garder `data-ui="barre"`.
2. Une barre de sous-onglets (`nav` avec `data-ui="sous-onglets"`, `role="tablist"`) en haut de la zone de contenu, au-dessus de `#content`, qui liste les pages du groupe ouvert. Chaque sous-onglet garde l'attribut `data-page="<valeur>"` : le gestionnaire de clic existant de `web/app.js` (délégation sur `[data-page]`) doit continuer à fonctionner sans changement de comportement des pages.
3. Clic sur un groupe : ouvre la dernière page visitée de ce groupe (mémorisée en mémoire de page, pas de localStorage obligatoire), sinon la première. Le groupe de la page courante est marqué `active`, le sous-onglet courant aussi (`aria-selected="true"`).
4. Le titre d'en-tête `#titre-page` continue d'afficher le nom de la page (pas du groupe).
5. Pastilles de nouveautés (`web/nouveautes.js`, classe `nouveau` et attribut `data-nouveau`) : une pastille sur un sous-onglet se reporte aussi sur son groupe (somme des nouveautés du groupe).
6. Manette (`web/manette.js`, `web/manette_logique.js`) : la navigation existante entre onglets doit parcourir les 5 groupes dans le menu, puis les sous-onglets ; ne casser aucun test de manette.
7. Éditeur de mise en page (`mise_en_page.py`, `web/mise_en_page.js`) : ajouter l'objet commun « sous-onglets » (`data-ui="sous-onglets"`) au catalogue pour qu'il soit déplaçable comme les autres ; les écrans du catalogue (`ECRANS`) ne changent pas.
8. Aucun défilement de page à 1920x1080 ni à 1280x720 : la barre de sous-onglets tient sur une ligne (hauteur 44 px environ, texte 15 px au moins, style cohérent avec `.tab` / les boutons `.action` de `web/style.css`), et la zone de contenu perd cette hauteur sans déborder. La mascotte (`web/mascotte.css`) et le chat ne bougent pas.
9. `TESTEUR/parcours_auto.py` (hors périmètre d'écriture, ne pas le modifier) clique aujourd'hui sur chaque `aside.side [data-page]`. Dire dans le rapport ce qu'il faudra y changer (sélecteur des sous-onglets) ; ne pas le faire.
10. Tests : compléter ou créer `tests/test_sous_onglets.py` (structure du menu servie par `/`, 5 groupes, 15 pages toutes rattachées à un groupe et une seule fois, ordre demandé). Tous les tests existants passent.

## Vérifications
`python -m pytest CODEUR/atelier_sous_onglets/studio/tests -q` (seul `test_version` peut échouer hors git), `node --check` sur chaque js touché, `python -m py_compile` sur chaque py touché.

## Rapport
Fichiers modifiés, résultat exact des tests, ce qui n'est pas constaté (rendu visuel, manette réelle), modification à prévoir dans `TESTEUR/parcours_auto.py`.
