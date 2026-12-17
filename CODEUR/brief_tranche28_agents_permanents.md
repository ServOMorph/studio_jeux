# Tranche 28 — voir dans l'appli les agents qui tournent en permanence

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_permanents/studio/` (copie de `outils/studio`). Ne rien écrire ailleurs. `_docs/` est en lecture seule.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle. L'appli ne lance et n'arrête aucun agent : elle montre.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.
- Suivre les habitudes de l'appli (module Python avec `brancher_xxx(app, donnees)`, JS par onglet, sections pliables, aucun défilement de page, clavier et manette, repère rouge des nouveautés dans `donnees/nouveautes.json`).

## Demande de l'utilisateur
« Je veux voir dans l'appli les agents qui tournent en permanence. »

## Source (lecture seule)
`_docs/agents_permanents.json` à la racine du dépôt (`Path(__file__).resolve().parents[2] / "_docs"`) : `{agents: [{id, nom, role, dossier, modele, consigne, actif}]}`. Relu à chaque appel. L'état réel (travaille, attend, inconnu) vient de ce que l'appli sait déjà : lire `activite.py`, `orchestrateur.py` et `monde.py` pour voir comment l'état des agents est obtenu aujourd'hui, et le réutiliser sans le dupliquer. La vitesse vient de `vitesses.py` (consigne effective).

## À livrer
1. `permanents.py` : `GET /api/permanents` → pour chaque agent du registre : `id, nom, role, modele, actif, etat` (`travaille`, `attend`, `inconnu`, ou `en réserve` si `actif` est faux), `depuis` (date de la dernière activité connue, ou `null`), `tache` (dernière tâche déclarée, ou `null`), `vitesse` (consigne effective). Registre absent ou invalide → liste vide et message clair. La `consigne` de lancement n'est pas renvoyée.
2. Dans l'onglet Orchestrateur (`web/orchestrateur.js`), une section pliable « Agents permanents », ouverte par défaut, placée avant le monde des agents : une ligne par agent avec une pastille d'état (vert : travaille ; or : attend ; gris : inconnu ; contour seul : en réserve), le nom, le rôle sur une ligne, le modèle, la vitesse, « depuis … », la tâche en cours. Compteur dans le titre : « 4 actifs sur 6, 2 au travail ». Rafraîchissement toutes les 15 secondes quand l'onglet est affiché. Clic sur une ligne : détail déplié (rôle complet, dossier).
3. Un agent actif dont l'état est « inconnu » depuis plus de 10 minutes est signalé (« ne répond pas ») : c'est l'information utile pour savoir quoi relancer.
4. Tests `tests/test_permanents.py` avec un registre factice (paramètre de `brancher_permanents` pour la racine) : liste, agent en réserve, registre absent, registre invalide, consigne jamais renvoyée, état repris de l'activité, signal « ne répond pas ». La suite entière reste verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers créés et modifiés, résultat de pytest (nombres), `node --check` sur les JS touchés, points ouverts (en particulier : comment l'état d'un agent est réellement connu de l'appli, et ses limites).
