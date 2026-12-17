# Tranche 23 — mode « coller à la barre blanche du quota 5 h »

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_repere5h/studio/` (copie de `outils/studio`). Ne rien écrire ailleurs.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.
- Fichiers à toucher, pas d'autres : `vitesses.py`, `chat_session.py`, `web/orchestrateur.js`, `web/style.css`, `tests/test_vitesses.py` (ou un nouveau `tests/test_repere5h.py`). `quotas.py` en lecture ; n'y ajouter une fonction que si elle manque.

## Demande de l'utilisateur
« Pour les quotas de Claude maintenant : coller à la barre blanche des quotas 5 h » puis « il faudra ajouter cette fonction dans l'appli ».

La barre blanche est le repère de rythme idéal : la part écoulée de la fenêtre de 5 heures. Si la fenêtre se remet à zéro à 21 h 00, elle a commencé à 16 h 00 ; à 17 h 30 le repère vaut 30 %. La jauge est le pourcentage réellement consommé (mesure `5h` du service `claude`, déjà lue par `quotas.py`).

## À livrer
1. Nouvelle consigne `repere` (libellé « Suivre le repère 5 h »), réglable au niveau « Tout le studio », d'un groupe ou d'un agent, comme `stop`, `ralenti`, `normal`, `boost`. `stop` général reste prioritaire.
2. Calcul dans `vitesses.py`, fonction pure et testable `rythme_repere(jauge, repere, marge=2)` :
   - jauge inconnue ou relevé périmé → `ralenti` ;
   - jauge > repère + marge → `stop` ;
   - jauge entre repère - marge et repère + marge → `ralenti` ;
   - jauge entre repère - 10 et repère - marge → `normal` ;
   - jauge < repère - 10 → `boost`.
   Et `repere_5h(remise_a_zero, maintenant)` qui rend le pourcentage écoulé (0 à 100) ou `None` si l'heure de remise à zéro est illisible. Formats à accepter : `"Dec 17, 9pm (Europe/Paris)"`, `"17/12 21:15"`, ISO. Lire ce que `quotas.py` normalise déjà avant d'écrire un nouveau lecteur.
3. `consigne_effective` et `lire_vitesse` rendent le rythme calculé (`stop`, `ralenti`, `normal`, `boost`) quand la consigne retenue est `repere`, pour que `python chat_session.py vitesse <agent>` reste compatible ; la vue (`GET /api/vitesses`) ajoute `repere5h: {jauge, repere, ecart, rythme, frais}`.
4. Interface, panneau « Vitesses » de l'Orchestrateur : un cinquième bouton « Repère 5 h » à côté des quatre autres (couleur blanche), et, sur la ligne « Tout le studio », une barre fine avec la jauge verte et le trait blanc du repère, suivie d'une phrase courte : « Jauge 3 %, repère 6 % : on peut accélérer » / « au rythme » / « au-dessus du repère : attendre ». Aucun défilement ajouté, panneau toujours pliable, utilisable au clavier et à la manette comme les boutons existants.
5. Tests : `rythme_repere` (les cinq cas), `repere_5h` (trois formats + illisible), consigne `repere` héritée par groupe et agent, `stop` général prioritaire, route GET avec `repere5h`. La suite entière doit rester verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers modifiés, résultat de pytest (nombres), `node --check` sur `web/orchestrateur.js`, points ouverts.
