# Tranche 20 : repère rouge des nouveautés dans C-Studio

Application Flask locale, web sans build. Écriture autorisée : `CODEUR/atelier_reperes/studio/` seulement (copie de `outils/studio/`). Tout le reste en lecture seule. Aucune installation, aucun commit.

## Demande (mots de l'utilisateur)
« Ajoute un visuel rouge partout où il y a des nouveautés, tu le places là où je dois cliquer pour arriver jusqu'à elle dans l'appli. »

## À produire
1. Registre des nouveautés : fichier `donnees/nouveautes.json`, liste d'entrées {id, titre, date, chemin}. `chemin` = suite ordonnée des éléments à cliquer pour atteindre la nouveauté (entrée du menu de gauche, onglet, section pliée, élément final), chacun désigné par un sélecteur ou un identifiant stable déjà présent dans le HTML (en ajouter un `data-repere="..."` si besoin). Remplir le registre avec les nouveautés réelles de cette copie : monde des agents de l'onglet Orchestrateur, liste des agents de l'Orchestrateur (dont RECHERCHE), sélecteur d'écran en haut à droite, onglet Vidéos (clip promo).
2. Module neuf `nouveautes.py` : lecture du registre, état « vu » persistant dans `donnees/nouveautes_vues.json` (écriture atomique, conservé entre deux lancements). Routes : GET `/api/nouveautes` (entrées non vues avec leur chemin), POST `/api/nouveautes/vu` {id} avec les mêmes contrôles Host/Origin que les routes POST existantes. Registre absent ou illisible : liste vide, aucune erreur à l'écran.
3. Web : fichier neuf `web/nouveautes.js` + règles dans `style.css`. Pastille rouge (point plein, 10 px, couleur d'alerte du thème ou `#e5484d`, contour sombre) posée sur CHAQUE élément du chemin d'une nouveauté non vue : menu de gauche, puis onglet, puis en-tête de section pliée, puis l'élément final. Quand l'élément final est affiché à l'écran (section dépliée et visible) pendant 2 secondes, ou cliqué, la nouveauté est marquée vue (POST) et ses pastilles disparaissent ; une pastille d'un élément parent reste tant qu'une autre nouveauté non vue passe par lui. Les pastilles se remettent en place après chaque changement d'onglet ou re-rendu.
4. Aucun défilement ajouté de 1280x720 à 1920x1040, aucun texte sous 11 px, aucun emoji, la navigation à la manette existante n'est pas modifiée.
5. Tests `tests/test_nouveautes.py` : registre absent, marquage vu persistant, id inconnu refusé, Origin refusé, GET ne renvoie que le non vu. `python -m pytest CODEUR/atelier_reperes/studio/tests -q` réussi (test_version peut échouer hors git). `node --check` sur chaque fichier js touché.

## Rapport
Fichiers neufs, branchements dans les fichiers existants un par un (fichier, endroit, lignes ajoutées), résultat exact de pytest.
