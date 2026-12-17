# Tranche 27 — onglet « Prompts » (écrire facilement des prompts de délégation)

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_prompts/studio/` (copie de `outils/studio`). Ne rien écrire ailleurs.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle. L'onglet n'envoie rien à aucun service : il compose du texte, le copie et l'enregistre.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.
- Suivre les habitudes de l'appli : lire d'abord un onglet récent (`titrages.py` + `web/titrage.js`) et faire pareil (module Python avec `brancher_xxx(app, donnees)`, fichier JS séparé, sections pliables, aucun défilement de page, tout atteignable au clavier et à la manette, repère rouge des nouveautés dans `donnees/nouveautes.json`).

## Demande de l'utilisateur
« Ajoute un onglet pour pouvoir écrire des prompts de délégation facilement, comme on vient de faire pour Claude et les animations visuelles. »

Contexte : l'utilisateur fait souvent travailler un autre outil (une conversation Claude, un générateur d'images, un agent de code) à partir d'un prompt autonome que le studio lui prépare, puis rapporte le résultat. Il veut composer ces prompts lui-même, vite, à partir de modèles.

## À livrer
1. `prompts.py` + `donnees/prompts.json` : des modèles `{id, nom, destinataire, description, champs: [{cle, libelle, aide, defaut, long}], gabarit}` où le gabarit contient des emplacements `{{cle}}` ; et un historique des prompts composés `{id, modele, valeurs, texte, date}` (borné à 100).
   Routes : `GET /api/prompts` (modèles et historique) ; `POST /api/prompts/composer` `{modele, valeurs}` → rend le texte final (emplacements remplacés, emplacement vide = défaut du champ, emplacement inconnu laissé visible et signalé) et l'ajoute à l'historique ; `POST /api/prompts/modele` (créer ou modifier un modèle, identifiant dérivé du nom, gabarit ≤ 8 000 caractères) ; `POST /api/prompts/modele/supprimer`. Écriture atomique, entrées validées, 400 et 404 propres.
2. Onglet « Prompts » (`web/prompts.js`, entrée dans `web/index.html` et `web/app.js`) :
   - à gauche, les modèles en cartes (nom, destinataire, une ligne de description) ;
   - au centre, le formulaire du modèle choisi : un champ par emplacement (court ou long), l'aperçu du prompt qui se met à jour à la frappe, le nombre de caractères ;
   - un gros bouton « Copier le prompt » (`navigator.clipboard.writeText`, avec repli par zone de texte sélectionnée) qui confirme « Copié » ;
   - « Enregistrer comme nouveau modèle », « Modifier ce modèle », section pliable « Historique » (clic = recharge les valeurs).
   Aucun HTML venu des données n'est injecté tel quel (`textContent`, `value`).
3. Modèles de départ, complets et utilisables, écrits en français :
   - « Concevoir avec Claude, puis plan d'implémentation » (destinataire : une conversation Claude) : champs sujet, description de l'application, règles à respecter, déroulé de travail, contenu du livrable final ; il produit un prompt qui demande des questions une à une, une liste de propositions à valider, puis un plan d'implémentation autonome en Markdown avec des emplacements « À RENSEIGNER ».
   - « Images de référence : 4 propositions numérotées » (destinataire : générateur d'images) : champs élément, textes à faire figurer ; grille 2 × 2 sur la capture d'écran jointe, chiffres 1 à 4, style de l'application respecté.
   - « Images de référence : décliner la proposition choisie » : champ numéro choisi, aspects à faire varier.
   - « Brief pour un agent de code » : champs objectif, dossier de travail, fichiers à toucher, à livrer, tests attendus, interdits, rapport attendu.
   - « Recherche documentaire » : champs question, périmètre, format du livrable, exigence de sources citées et de faits distingués des hypothèses.
4. Tests `tests/test_prompts.py` : composition (remplacement, défaut, emplacement inconnu signalé), historique borné, création, modification et suppression d'un modèle, gabarit trop long refusé, modèle inconnu en 404, modèles de départ présents et composables. La suite entière reste verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers créés et modifiés, résultat de pytest (nombres), `node --check` sur les JS touchés, points ouverts.
