# Tranche 26 b — onglet « Titrage » : valider ou invalider chaque police

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_titrage/studio/`, qui contient déjà la tranche 26 (onglet « Titrage » : `titrages.py`, `web/titrage.js`, `tests/test_titrages.py`). Lire ce code d'abord et le prolonger, sans le réécrire. `DESIGN/` reste en lecture seule : l'appli n'y supprime et n'y écrit rien.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle, aucune génération d'image depuis l'appli.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.

## Demande de l'utilisateur
« À chaque fois que l'agent DESIGN génère une police, on doit la voir dans cet onglet et pouvoir la valider ou l'invalider. Si c'est invalidé, on la supprime et on lance la génération de la nouvelle en file. »

## À livrer
1. État par police dans `donnees/titrages_etats.json` (écriture atomique) : `a_valider` (défaut de toute police jamais jugée, donc de toute police nouvelle dans la source), `validee`, `invalidee`. `GET /api/titrages` ajoute `etat` à chaque police et un compteur `a_valider`.
2. `POST /api/titrages/police/etat` `{police, etat: "validee" | "invalidee", motif}` (motif facultatif, ≤ 300 caractères, conseillé à l'invalidation).
   - `validee` : la police rejoint le répertoire.
   - `invalidee` : la police disparaît aussitôt de l'onglet (elle n'est plus listée, ses images ne sont plus servies : 404), et une demande `{type: "regenerer_police", police, nom, direction, motif}` est ajoutée à la file `donnees/titrages_demandes.json`, état `a_faire`. Une seule demande de régénération ouverte par police.
   - La suppression réelle des fichiers et la nouvelle génération sont faites par la session DESIGN quand elle traite la file ; quand elle passe la demande à `fait`, l'état de la police revient à `a_valider` et la nouvelle version réapparaît.
3. Une police nouvelle est repérée sans redémarrage : la source est relue à chaque appel ; l'onglet se rafraîchit seul toutes les 30 secondes quand il est affiché.
4. Interface :
   - en tête de l'onglet, section « À valider » (pliable, ouverte s'il y en a) avec les polices `a_valider` : carte, exemples en image, deux gros boutons « Valider » et « Invalider » (l'invalidation demande confirmation et propose le champ motif) ;
   - section « Répertoire » : les polices validées seulement ;
   - section « Demandes » : les régénérations y apparaissent avec leur état ;
   - pastille avec le nombre « à valider » sur l'entrée de menu « Titrage », et repère rouge des nouveautés si le registre existe.
5. Tests ajoutés à `tests/test_titrages.py` : police nouvelle en `a_valider`, validation, invalidation (police masquée, image en 404, demande créée, pas de doublon), retour à `a_valider` quand la demande passe à `fait`, motif trop long refusé, police inconnue en 404. La suite entière reste verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers modifiés, résultat de pytest (nombres), `node --check` sur `web/titrage.js`, points ouverts.
