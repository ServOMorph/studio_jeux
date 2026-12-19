---
type: guide
description: Sous-onglet Manette de C-Studio : détection de manette, apprentissage des boutons, profils et navigation de l'interface à la manette
tags: appli-studio, manette, utilisation
maj: 2026-12-19
---

# Sous-onglet Manette

Décrit `outils/studio/manette.py`, `outils/studio/web/manette.js` et `outils/studio/web/manette_logique.js`.

Le sous-onglet **Manette** (groupe Réglages) montre la manette branchée, l'origine de son réglage et la liste des commandes, et permet d'apprendre les boutons d'une manette non reconnue ou mal mappée. Les profils appris sont enregistrés par identifiant de manette dans `donnees/manette.json`.

## Ce que l'on voit

- Si aucune manette n'est détectée : « Aucune manette détectée. Branchez-la puis appuyez sur un bouton. ». Le bouton **Apprendre les boutons** est alors grisé.
- Si une manette est détectée : son identifiant, les noms de boutons affichés selon la disposition reconnue (Xbox, Nintendo ou PlayStation ; certains identifiants PowerA NSW ont leurs propres noms) et l'origine du réglage :
  - « boutons appris » si un profil existe pour cet identifiant ;
  - « disposition standard » si la manette annonce le mapping standard de l'API Gamepad ;
  - « PowerA NSW (à confirmer par l'apprentissage) » pour un identifiant PowerA NSW connu ;
  - « non reconnue : lancez l'apprentissage » sinon.
- Les boutons **Apprendre les boutons** et **Revenir au réglage par défaut** (ce dernier n'est actif que si un profil existe pour la manette détectée).
- La liste **Commandes** avec les noms de boutons de la manette détectée et la liste **Ce qui reste à la souris ou au clavier** : saisir du texte (ou le dicter), sélectionner une zone de capture, la visionneuse 3D et l'intérieur de la maquette.

## Apprendre les boutons

1. Cliquer **Apprendre les boutons**. La page affiche une étape à la fois : « Étape N sur 18 » et une consigne.
2. Relâcher les boutons entre deux consignes, puis appuyer sur le bouton ou pousser le stick demandé. Les 18 emplacements sont : bas (A), droite (B), gauche (X), haut (Y), épaules gauche et droite, gâchettes gauche et droite, Start, Select, croix haut/bas/gauche/droite, stick gauche droite/bas, stick droit droite/bas.
3. Pour sauter une étape : cliquer **Passer**, appuyer sur Espace, ou maintenir 1,5 seconde un bouton déjà attribué à une autre étape.
4. Pour arrêter sans enregistrer : cliquer **Annuler** ou appuyer sur Échap.
5. À la fin, les contrôles appris sont envoyés au serveur et enregistrés pour l'identifiant de la manette. Le message « Réglage enregistré. » s'affiche. Sans aucun contrôle appris, rien n'est enregistré.

Le mapping appris est prioritaire ; les emplacements manquants reprennent la disposition standard ou PowerA NSW, sauf si leur bouton a déjà été attribué ailleurs. **Revenir au réglage par défaut** supprime le profil de la manette détectée et affiche « Réglage par défaut rétabli. ».

## Navigation à la manette

Une manette non reconnue déclenche automatiquement l'apprentissage au premier appui sur un bouton (« Manette non reconnue : apprentissage des boutons. »). Quand la manette est reconnue et que la fenêtre de C-Studio a le focus, le premier geste active le mode manette (cadre de sélection et bandeau d'aide) sans déplacer la sélection ; un mouvement ou un clic de souris le désactive.

| Commande | Effet |
|---|---|
| croix ou stick gauche | déplacer la sélection |
| bouton bas (A / B selon disposition) | valider : cliquer, ouvrir un champ, régler une liste ou un nombre, lire/pauser un média |
| bouton droite (B / A) | retour : annuler une édition, fermer l'aide ou un détail, revenir au groupe |
| épaules gauche / droite | groupe précédent / suivant (menu de gauche) |
| gâchettes gauche / droite | sous-onglet précédent / suivant (pages du groupe) |
| stick droit | faire défiler le cadre sélectionné, ou tourner ses pages |
| bouton gauche (X / Y) | lancer ou arrêter la dictée du micro |
| bouton haut (Y / X) | ouvrir le chat, rejoindre son champ, ou le replier |
| Start / Menu / + | envoyer le message du chat |
| Select / Vue / - | afficher ou masquer l'aide des commandes |

Quand un bouton est désactivé, appuyer sur valider affiche la raison dans un message bref (par exemple session absente, réponse en cours, commande absente). Les listes et nombres se règlent avec haut/bas puis valider (A) ou annuler (B).

## Limites connues

- La saisie de texte reste au clavier ou à la voix ; la sélection d'une zone pour une capture, la visionneuse 3D et l'intérieur de la maquette restent à la souris ou au clavier.
- La manette n'agit que si la fenêtre de C-Studio a le focus ; sans focus, elle est ignorée. En mode Mise en page, elle ne clique pas sous le calque.
- Le serveur accepte au plus 20 profils dans `donnees/manette.json` ; chaque identifiant de manette est limité à 200 caractères.
- Une déconnexion arrête l'apprentissage et sort du mode manette (« Manette débranchée. ») ; un branchement affiche « Manette branchée : … ».
- Le mapping standard repose sur les indices du Gamepad de Chrome/Edge ; une manette qui n'annonce pas ce mapping doit être apprise.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/manette.py`, `outils/studio/web/manette.js`, `outils/studio/web/manette_logique.js`, `outils/studio/serveur.py`.
