# File d'overlays : overlay « à valider »

## Contraintes opencode
- Écrire uniquement dans `outils/bureau/` : `overlays.py`, `annonce.py`, `tests/test_overlays.py`. Lire ces fichiers d'abord et les prolonger sans les réécrire.
- Python standard seulement. Aucune dépendance nouvelle, aucun accès web, aucun secret.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `git status`, `git diff`. Ne lance jamais `overlays.py servir`, `overlays.py demander` ni `annonce.py` pour de vrai : ils ouvrent des fenêtres sur l'écran de l'utilisateur. Les tests remplacent l'affichage par une fonction factice.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes en français avec accents.

## Demande de l'utilisateur
« À chaque copie dans le presse-papiers : overlay à valider. » L'overlay doit donc pouvoir rester affiché jusqu'à ce que l'utilisateur le valide d'un clic, au lieu de disparaître seul.

## À livrer
1. `overlays.py demander "<texte>" --valider [--attente 120]` : l'overlay affiche le texte et un bouton « Vu » bien visible (et se valide aussi d'un clic n'importe où sur le bandeau, ou par Entrée / Espace). Il reste affiché jusqu'à la validation, ou au plus `--attente` secondes (bornée de 10 à 600, défaut 120), puis se ferme et la file continue : un overlay non validé ne bloque jamais la file indéfiniment.
2. Le journal `overlays_journal.json` note pour ces overlays `valide: true | false` et l'heure de validation. `overlays.py etat` l'affiche.
3. `overlays.py demander ... --valider --attendre` : variante bloquante pour la session appelante, qui attend la fin de son overlay et sort avec le code 0 si validé, 1 sinon (lecture du journal par identifiant, délai maximal = position dans la file comprise).
4. Raccourci `overlays.py presse_papiers "<ce qui vient d'être copié>" [--origine <session>]` : équivalent à `demander "Presse-papiers : <texte>" --valider`.
5. Même style que les autres overlays (dictionnaire `STYLE`), écran principal, fondu d'apparition ; la règle des 3 secondes entre deux overlays est conservée.
6. Tests ajoutés : validation avant le délai, délai dépassé (`valide: false`, file non bloquée), bornes de `--attente`, `--attendre` avec codes de sortie 0 et 1 (affichage factice), raccourci `presse_papiers`. Les 8 tests existants restent verts.

## Rapport attendu
Fichiers modifiés, résultat de pytest (nombres), points ouverts, lignes de commande exactes.
