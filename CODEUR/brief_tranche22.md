# Tranche 22 : vitesse réglable par agent et par groupe (demande urgente de l'utilisateur, 2026-12-17)

Application Flask locale, web sans build. Écriture autorisée : `CODEUR/atelier_vitesses/studio/` seulement (copie de l'atelier de la tranche 19, qui contient déjà `quotas.py`, la consigne globale `donnees/rythme.json` et les boutons Stop, Ralentir, Accélérer, Booster de l'onglet Orchestrateur). Tout le reste en lecture seule. Aucune installation, aucun commit.

## Demande (mots de l'utilisateur)
« Code en urgence dans l'appli la possibilité de régler la vitesse et de créer plusieurs vitesses en fonction des agents et faire des grands groupes pour bien tout calibrer de façon hyper intuitive. »

## À produire
1. Données `donnees/vitesses.json` (écriture atomique) : consigne générale (`stop`, `ralenti`, `normal`, `boost`), groupes {id, nom, agents[], consigne ou « hérite »}, consigne propre par agent ou « hérite ». Consigne effective d'un agent : la sienne, sinon celle de son groupe, sinon la générale. `stop` général l'emporte toujours. Groupes par défaut créés au premier lancement, modifiables : « Appli » (codeur, testeur, design, documentation), « Jeux » (agents des jeux en cours), « Recherche » (recherche), « Délégués » (opencode, codex). Les agents proviennent de la liste déjà servie par l'Orchestrateur ; un agent inconnu d'un groupe est ignoré sans erreur. `donnees/rythme.json` reste écrit avec la consigne générale (compatibilité).
2. Module neuf `vitesses.py` et routes : GET `/api/vitesses` (général, groupes, agents avec leur consigne effective et son origine : agent, groupe ou général) ; POST pour régler le général, un groupe, un agent ; POST pour créer, renommer, supprimer un groupe et y déplacer un agent. Mêmes contrôles Host/Origin que les routes POST existantes, valeurs hors liste refusées (400).
3. Lecture par les sessions : `python chat_session.py vitesse <agent>` imprime la consigne effective en un mot (aucun appel réseau si le serveur est arrêté : lecture directe du fichier).
4. Interface, onglet Orchestrateur, panneau pliable « Vitesses » qui remplace les quatre boutons actuels : une ligne « Tout le studio » avec les quatre vitesses ; en dessous une carte par groupe (nom, quatre vitesses, bouton « hérite ») ; carte dépliable qui montre ses agents, chacun avec les quatre vitesses et « hérite ». Vitesse active marquée par une couleur (stop rouge, ralenti orange, normal neutre, boost vert), vitesse héritée affichée en atténué avec son origine. Un clic = réglage immédiat, sans bouton de validation. Création d'un groupe par un bouton « + groupe », déplacement d'un agent par un menu court dans sa ligne. Texte d'aide d'une ligne au plus.
5. Sans défilement de 1280x720 à 1920x1040 (cartes repliées par défaut), utilisable à la manette comme le reste, aucun texte sous 11 px, aucun emoji.
6. Tests `tests/test_vitesses.py` : héritage agent/groupe/général, stop général prioritaire, valeur refusée, Origin refusé, groupe créé/supprimé, fichier absent, commande `vitesse`. `python -m pytest CODEUR/atelier_vitesses/studio/tests -q` réussi (test_version peut échouer hors git). `node --check` sur chaque js touché.

## Rapport
Fichiers neufs, branchements dans les fichiers existants un par un, résultat exact de pytest.
