# Brief : parcours automatique de C-Studio (répétition, E9)

Règles communes : aucun commit, aucune installation, aucun accès web, aucun secret, aucune suppression de fichier existant, ne touche pas au port 4100 ni à `outils\studio` sauf mention contraire, n'arrête aucun programme que tu n'as pas lancé. Racine : `D:\ServOMorph\studio_jeux`.

## But
Créer `TESTEUR/parcours_auto.py` : script Python (Playwright Python déjà installé, navigateur sans fenêtre) qui visite l'application C-Studio en lecture seule et écrit la liste des accrocs.

## Périmètre d'écriture
`TESTEUR/parcours_auto.py` et le dossier `TESTEUR/parcours/` (rapports et captures). Rien d'autre.

## Fonctionnement
- `python TESTEUR/parcours_auto.py [--url http://127.0.0.1:4100/] [--largeur 1920 --hauteur 1080]`.
- Ouvre la page, attend le chargement, puis clique tour à tour chaque bouton `.side button[data-page]` (les découvrir dans la page, ne pas les coder en dur).
- Pour chaque onglet : capture d'écran `TESTEUR/parcours/<horodatage>/<page>.png` ; relève les erreurs de console et `pageerror`, les requêtes en échec (code >= 400, avec l'URL), la présence d'un défilement de page (`scrollWidth > innerWidth` ou `scrollHeight > innerHeight`), un contenu vide (`#content` sans texte visible), des éléments visibles qui débordent de la fenêtre, des images cassées (`naturalWidth == 0`), et s'il existe une pagination `.pager`, parcourt chaque page par le bouton « Suivant » en vérifiant qu'au moins un élément est visible sur chacune.
- **Lecture seule** : ne clique sur aucun bouton d'action (Lancer, Tester, Valider, Invalider, Envoyer, Urgent, Enregistrer, Réinitialiser, Micro, Capture, sélecteur d'écran 1-4), n'envoie aucune requête autre que GET, ne remplit aucun champ.
- Écrit `TESTEUR/parcours/<horodatage>/rapport.md` : un tableau par onglet (contrôle, résultat) puis la liste des accrocs classés « bloquant / gênant / mineur », et recopie ce rapport dans `TESTEUR/parcours/dernier.md`. Code de sortie 1 s'il y a un accroc bloquant (erreur JS, onglet vide, requête 5xx).
- Deuxième passe à 1280x800 (mêmes contrôles, captures suffixées `_1280`).

## Contrôles
Lance le script une fois sur l'appli réelle (elle tourne sur 4100 ; si elle ne répond pas, dis-le et arrête-toi). Rapport final : nombre d'onglets visités, nombre d'accrocs par classe, chemin du rapport, ce qui n'est pas contrôlé.
