# Tranche 29 — onglet « Mise en page » : déplacer et redimensionner les objets de l'interface

Tu es un agent de code (Claude Opus) lancé en parallèle par la session « Studio Jeux », à la demande de l'utilisateur. Réponds et écris en français, avec les accents.

## Demande de l'utilisateur (2026-12-17)
« Crée un onglet qui me permet de déplacer ou de redimensionner les objets de l'UI, un genre d'interface où je peux tout gérer pour le visuel de l'appli. »

## Cadre
- Application C-Studio : serveur Flask local (`127.0.0.1:4100`), interface web sans build, un fichier JS par onglet, `web/style.css`. Lis d'abord `D:\ServOMorph\studio_jeux\.claude\CLAUDE.md`, puis dans ton atelier `serveur.py`, `web/index.html`, `web/app.js`, `web/style.css`, et un onglet récent complet (`titrages.py`, `web/titrage.js`, `tests/test_titrages.py`) pour reprendre les habitudes de la maison.
- **Tu écris uniquement dans `D:\ServOMorph\studio_jeux\CODEUR\atelier_editeur_ui\studio\`** (copie de `outils/studio` prise à ton lancement). Tu ne touches ni à `outils/studio`, ni à `DESIGN/`, ni à aucun `CLAUDE.md`, réglage ou commande. Le pilote intégrera ton travail par différence.
- Interdits : commit, push, installation, dépendance nouvelle, accès réseau, arrêt ou redémarrage de l'appli qui tourne, lancement d'un navigateur visible sur l'écran principal. Pour tes essais, lance ton atelier sur un autre port (par exemple 4129) et contrôle-le en navigateur sans fenêtre (Playwright Python est installé), puis arrête ce serveur.
- Règles d'interface de l'utilisateur : aucun défilement de page, sections pliables, tout utilisable au clavier et à la manette, messages courts, pas d'emoji dans le code.
- Cap : présentation le 2026-12-23, gel le 21 à 20 h. Une première version utilisable vaut mieux qu'une version complète en retard : livre par étapes.

## Ce qu'il faut concevoir
Un mode d'édition de la mise en page, activé depuis un nouvel onglet « Mise en page » :
1. **Choisir un écran** de l'appli (Jeux, Orchestrateur, …) : il s'affiche tel quel, et ses blocs deviennent des objets sélectionnables (en-tête, logo, titre d'onglet, sélecteur d'écran, barre d'icônes, cadre de contenu, chat, cartes, panneaux, boutons principaux). Les objets éditables sont déclarés (attribut `data-ui="<identifiant stable>"` ajouté dans le HTML ou posé par le JS des onglets), pas devinés.
2. **Déplacer et redimensionner** à la souris (poignées), au clavier (flèches : 1 px, Maj : 10 px, Alt : redimensionner) et à la manette ; magnétisme sur une grille et sur les bords des autres objets ; guides d'alignement ; valeurs chiffrées éditables (x, y, largeur, hauteur) dans un panneau latéral ; masquer ou réafficher un objet ; ordre d'empilement.
3. **Régler le visuel** de l'objet sélectionné quand cela a un sens : taille du texte, marge intérieure, rayon des coins, opacité. Et les variables globales de la charte (couleurs, police) dans une section « Thème ».
4. **Enregistrer** : les réglages sont stockés côté serveur dans `donnees/mise_en_page.json` (par écran, par identifiant d'objet, en unités relatives à la fenêtre pour tenir à 1920×1080 comme ailleurs), puis appliqués à l'ouverture de chaque écran par une feuille de style générée ou des variables CSS. Sans réglage, l'appli est exactement comme aujourd'hui.
5. **Sécurité d'usage** : annuler et refaire, « Réinitialiser cet objet », « Réinitialiser cet écran », « Tout réinitialiser » avec confirmation, profils nommés (enregistrer sous, charger), export et import en JSON. Un réglage qui ferait sortir un objet de l'écran ou créerait un défilement est refusé ou corrigé, avec un message.
6. Routes `GET /api/mise_en_page`, `POST /api/mise_en_page` (validation stricte : identifiants connus, nombres bornés), `POST /api/mise_en_page/reinitialiser`, profils. Aucune valeur n'est injectée dans le CSS sans validation de type et de bornes.

## Méthode
- Commence par un court plan dans `LIVRAISON_tranche29.md` (dans ton atelier) : inventaire des objets éditables par écran, modèle de données, comment les réglages s'appliquent sans casser la mise en page existante, lots.
- Lot 1 (à livrer d'abord, utilisable seul) : onglet, sélection, déplacement et redimensionnement à la souris et au clavier sur l'en-tête et les grands blocs de deux écrans, enregistrement, réinitialisation, application à l'ouverture. Lots suivants : tous les écrans, réglages visuels, thème, profils, manette.
- Tests `tests/test_mise_en_page.py` (routes, validation, bornes, réinitialisation, profils, absence de réglage = aucun effet) ; la suite entière reste verte, sauf `test_version` (attendu hors git). `node --check` sur les JS touchés. Un contrôle en navigateur sans fenêtre : déplacer un objet, recharger, constater sa nouvelle place, réinitialiser, constater le retour ; vérifier qu'aucun défilement n'apparaît.
- À la fin de chaque lot : mets à jour `LIVRAISON_tranche29.md` (fichiers, tests avec les nombres, ce qui a été contrôlé et comment, ce qui ne l'a pas été, points ouverts) et préviens la session « Studio Jeux » par `SendMessage` en trois lignes. Déclare ton activité : `python D:\ServOMorph\studio_jeux\outils\studio\activite.py codeur "en cours" "Tranche 29 : mise en page, lot <n>"`.
- Une question qui te bloque : pose-la à « Studio Jeux » par `SendMessage` et continue sur ce qui n'en dépend pas. Tout écart avec ce brief est signalé, pas comblé par une hypothèse.
