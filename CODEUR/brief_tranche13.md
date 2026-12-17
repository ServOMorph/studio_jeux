# Tranche 13 : toute l'application contrôlable à la manette

Demande de l'utilisateur du 2026-12-17 : « je veux que tout soit contrôlable à la manette, regarde dans Jeux Claude on a toute la config ».

Travail dans `CODEUR/atelier/studio/`, port 4198, sans fenêtre ou écran 3. Base : commit 4f2fb39.

## Référence (lecture seule, ne rien y modifier)
- `D:\ServOMorph\Jeux_Claude\scripts\gamepad.gd` : emplacements (`SLOTS`), dispositions Xbox / Nintendo / PlayStation (`LAYOUTS`), manette PowerA NSW (`NSW_*`, vendeur d620, produit 19a7, A et B inversés), zone morte 0,2.
- `D:\ServOMorph\Jeux_Claude\DOCUMENTATION\20_guides\commandes.md` : conventions (A valider, B retour, Start pause, croix dans les menus).
- `D:\ServOMorph\Jeux_Claude\scripts\pad_setup.gd` et `pad_pairing.gd` : apprentissage des boutons, une consigne à la fois.
- Constat : les profils enregistrés par le jeu (`%APPDATA%\Godot\app_userdata\Nuit Cendrée\manette_profil*.json`) portent des numéros de boutons propres à Godot ; ils ne valent pas pour le navigateur. On reprend les rôles, les noms et les dispositions, pas les numéros. Manette vue dans le profil du joueur 2 : « XInput Controller », disposition Xbox.

## Technique
API Gamepad du navigateur (`navigator.getGamepads`), lecture à chaque image. Aucune bibliothèque. La manette n'agit que si la fenêtre de l'application a le focus (`document.hasFocus()`), pour ne pas agir pendant un jeu lancé.

## Commandes (mêmes conventions que Nuit Cendrée)
| Manette | Action |
|---|---|
| Croix ou stick gauche | Déplacer la sélection vers l'élément le plus proche dans cette direction (répétition si maintenu) |
| A (face bas) | Valider : clic sur l'élément sélectionné |
| B (face droite) | Retour : fermer le détail, la fiche, le lecteur ; sinon revenir à la barre de gauche |
| LB / RB | Onglet précédent / suivant de la barre de gauche |
| LT / RT | Sous-onglet précédent / suivant (fiche d'un jeu, assets) |
| Stick droit | Faire défiler le cadre sous la sélection |
| X (face gauche) | Micro : démarrer ou arrêter la dictée |
| Y (face haut) | Ouvrir ou replier le chat ; sélection sur le champ de message |
| Start | Envoyer le message en cours |
| Select | Afficher ou masquer l'aide des commandes |

## Sélection
- Tous les éléments actionnables sont atteignables : barre de gauche, cartes, boutons Lancer / Tester, fiches, retours, assets, documents, équipe, phases, orchestrateur, chat (Envoyer, Demander à la session, Capture, Micro, Nouvelle conversation, cases à cocher, listes).
- Cadre de sélection bien visible, dans la charte (doré, épais), élément amené dans la zone visible.
- Navigation spatiale : parmi les éléments visibles et actifs, le plus proche dans la direction demandée ; ne jamais rester bloqué.
- Un élément désactivé reste sélectionnable et A affiche pourquoi il est désactivé (texte déjà présent).
- Sélection mémorisée par écran.
- La souris et le clavier restent utilisables ; le cadre apparaît au premier geste de manette et disparaît au premier mouvement de souris.

## Reconnaissance de la manette
- `mapping === "standard"` : indices standard.
- PowerA NSW (identifiant contenant `d620` et `19a7`) : table dérivée de `NSW_MAPPING`, à confirmer par l'apprentissage.
- Autre manette, ou sur demande : écran d'apprentissage dans l'onglet de réglage, une consigne à la fois comme dans le jeu (A, B, X, Y, LB, RB, LT, RT, Start, Select, croix, deux sticks), « Passer » possible. Profil enregistré par identifiant de manette dans `donnees/manette.json` (routes locales, mêmes contrôles Host/Origin).
- Noms affichés selon la disposition (Xbox, Nintendo, PlayStation), reprise de `LAYOUTS`.
- Branchement et débranchement à chaud ; première manette active seulement.

## Aide
- Bandeau discret en bas de page, visible quand la manette est active : les commandes utiles sur l'écran courant, avec les noms de la disposition.
- Select affiche l'aide complète.

## Limites à écrire dans la livraison
- Saisie de texte : par la dictée (bloquée tant que VertIA n'a pas déclaré `studio_jeux`) ; pas de clavier à l'écran dans cette tranche.
- La sélection de zone de Windows (Capture) reste à la souris.
- Visionneuse d'assets (Godot) : hors périmètre, à signaler.

## Contraintes
- Pas de défilement de page de 1280x720 à 1920x1040, aucun texte sous 11 px.
- Tests : la logique (navigation spatiale, tables de boutons, apprentissage, zone morte, répétition) est isolée dans des fonctions testables sans manette, avec une fausse manette injectée dans le navigateur sans fenêtre pour le parcours complet.

## Livraison
Fichiers modifiés, résultat de pytest, parcours joué à la fausse manette (chaque onglet atteint, Lancer simulé, message envoyé), ce qui n'a pas été constaté : aucune manette réelle n'est disponible pour les agents, l'essai réel revient à l'utilisateur.
