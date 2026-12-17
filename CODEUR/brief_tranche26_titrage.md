# Tranche 26 — onglet « Titrage » (répertoire de polices générées)

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_titrage/studio/` (copie de `outils/studio`). Ne rien écrire ailleurs. `DESIGN/` est en lecture seule.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle. Aucune génération d'image depuis l'appli : l'onglet montre, copie et enregistre des demandes ; la génération reste faite par la session DESIGN.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.
- Suivre les habitudes de l'appli : lire d'abord un onglet récent (`consoles.py` + `web/consoles.js`) et faire pareil (module Python avec `brancher_xxx(app, donnees)`, fichier JS séparé, sections pliables, aucun défilement de page, tout atteignable au clavier et à la manette, repère rouge des nouveautés si le registre `donnees/nouveautes.json` existe).

## Demande de l'utilisateur
« Crée un onglet Titrage où je peux voir tous les titrages générés par Qwen des jeux, pouvoir les modifier ou les réutiliser. Je veux juste voir les modèles et cliquer pour les voir tous par type de police. Comme ça on va se faire un répertoire de polices qu'on va pouvoir réutiliser facilement ou modifier facilement. »

## Source des données (lecture seule)
`DESIGN/appli_studio/titrages.json` (à la racine du dépôt, soit `Path(__file__).resolve().parents[2] / "DESIGN" / "appli_studio"`) :
`{moteur, sortie, traitement, versions: [{numero, nom, direction, titres: [{cle, texte, usage, fichier, prompt}]}]}`.
Une « version » est un type de police (exemple : 1 = « Enluminure »). Les images sont des PNG transparents dans `DESIGN/appli_studio/maquette/img/titrage/<numero>/<cle>.png`. Le fichier peut grossir (nouvelles versions, nouveaux titres) et une image peut manquer : ne rien figer, relire à chaque appel.

## À livrer
1. `titrages.py` : lecture tolérante de la source (fichier absent ou invalide → liste vide et message clair), `GET /api/titrages` qui rend les polices `{numero, nom, direction, nombre, manquants, exemple}` et leurs titres `{cle, texte, usage, prompt, image, present}` ; `GET /api/titrages/image/<numero>/<cle>.png` qui sert l'image, limité strictement au dossier des titrages (numéro en chiffres, clé `[a-z0-9-]+`, chemin résolu vérifié, sinon 404).
2. Demandes de réutilisation et de modification, enregistrées dans `donnees/titrages_demandes.json` (écriture atomique) :
   - `POST /api/titrages/demande` `{type: "nouveau_titre", police, texte}` : réutiliser une police pour un nouveau texte (≤ 60 caractères) ;
   - `{type: "modifier_police", police, direction}` : nouvelle direction artistique pour une police (≤ 600 caractères) ;
   - `{type: "nouvelle_police", nom, direction}` : créer une police à partir d'une existante modifiée ;
   - `GET /api/titrages/demandes`, et `POST /api/titrages/demande/etat` `{id, etat: "a_faire" | "fait" | "abandonne"}`.
   Commande pour la session DESIGN : `python chat_session.py titrages demandes` (rend le JSON) et `python chat_session.py titrages etat <id> <etat>`.
3. Onglet « Titrage » (`web/titrage.js`, entrée dans `web/index.html` et `web/app.js`) :
   - vue d'entrée : une carte par police (nom, direction en une ligne, un titre d'exemple en image, nombre de titres) ; rien d'autre ;
   - clic sur une carte : tous les titres de cette police en grille, sur fond sombre et sur fond clair (bascule), image manquante signalée par son texte ;
   - clic sur un titre : panneau avec l'image en grand, le texte, le prompt complet et un bouton « Copier le prompt » ;
   - sur la police : boutons « Écrire un nouveau titre avec cette police » (champ texte), « Modifier cette police » (direction éditable), « Créer une police à partir de celle-ci » ; chacun enregistre une demande et affiche « Demande envoyée à DESIGN » ;
   - section pliable « Demandes » avec leur état.
   Aucun HTML venu des données n'est injecté tel quel (`textContent`, attributs).
4. Tests `tests/test_titrages.py` avec une source factice dans un dossier temporaire (paramètre de `brancher_titrages` pour la racine DESIGN) : liste par police, image servie, image manquante en 404, tentative de sortie de dossier refusée, source absente, les trois types de demande, textes trop longs refusés, changement d'état. La suite entière reste verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers créés et modifiés, résultat de pytest (nombres), `node --check` sur les JS touchés, points ouverts.
