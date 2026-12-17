# Tranche 19 : quotas et consigne de rythme dans C-Studio

Application Flask locale. Écriture autorisée : `CODEUR/atelier_quotas/studio/` seulement (copie de `outils/studio/`). Tout le reste en lecture seule. Aucune installation, aucun commit.

## À produire
1. Module neuf `quotas.py`. Source principale : `GET http://127.0.0.1:4000/api/quotas` (sans jeton, délai court) : `services[]` {nom: claude|codex|opencode|agy, niveau, mesures {5h|semaine|fable|mois: {pourcent, remise_a_zero}}}, plus `releve` et `ageSecondes`. Repli sur le fichier `~/.codex/quotas_etat.json` (`services.<nom>`). `remise_a_zero` est un texte libre, à afficher tel quel ; niveau `ECHEC` : pas de mesures, champ `erreur`. URL et chemin injectables pour les tests. Jamais de route non-GET, aucun autre hôte. Donnée absente ou illisible = « inconnu », jamais inventée ; relevé de plus de 20 minutes marqué « périmé ».
2. Consigne de rythme persistante dans `donnees/rythme.json` : `stop`, `ralenti`, `normal`, `boost` (défaut `normal`), écriture atomique. Route GET et route POST (ces quatre valeurs seulement), avec les mêmes contrôles Host/Origin que les routes POST existantes.
3. Onglet Orchestrateur : panneau pliable « Quotas » (Claude, opencode, Codex : niveau, pourcentages, remise à zéro, heure du relevé) et quatre boutons Stop, Ralentir, Accélérer, Booster, consigne courante marquée, retour au normal possible. Sens affiché : stop = finir l'étape en cours et attendre ; ralenti = un seul codeur, pas de contrôle réel coûteux ; boost = parallélisme maximal permis.
4. Sans défilement de 1280x720 à 1920x1040, utilisable à la manette comme le reste, aucun texte sous 11 px, aucun emoji.
5. Tests `tests/test_quotas.py` (sources simulées, fichier absent, valeur refusée, Origin refusé). `python -m pytest CODEUR/atelier_quotas/studio/tests -q` réussi (test_version peut échouer hors git).

## Rapport
Fichiers neufs, branchements dans les fichiers existants un par un, résultat exact de pytest.
