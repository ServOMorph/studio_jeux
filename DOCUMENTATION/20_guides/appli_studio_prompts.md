---
type: guide
description: Sous-onglet Prompts de C-Studio : modèles de prompts, composition avec aperçu, copie, historique, création, modification et suppression
tags: appli-studio, prompts, utilisation
maj: 2026-12-19
---

# Sous-onglet Prompts

Décrit `outils/studio/prompts.py` et `outils/studio/web/prompts.js`.

Le sous-onglet **Prompts** (groupe Agents) sert à composer des prompts à partir de modèles réutilisables : on remplit quelques champs, l'aperçu montre le texte final, un clic le copie. Les modèles et l'historique des compositions sont dans `donnees/prompts.json`. Si ce fichier est absent, cinq modèles sont fournis par défaut : « Concevoir avec Claude, puis plan d'implémentation », « Images de référence : 4 propositions numérotées », « Images de référence : décliner la proposition choisie », « Brief pour un agent de code » et « Recherche documentaire ».

## Ce que l'on voit

- À gauche, **Modèles** : une carte par modèle avec son nom, son destinataire (ou « Destinataire non précisé ») et sa description. La carte choisie est marquée. Une page sans modèle affiche « Aucun modèle. ».
- À droite, le **composeur** du modèle choisi : nom, destinataire, description, puis un champ par emplacement du gabarit (zone simple ou zone de texte selon le modèle) avec son libellé et son aide éventuelle.
- Sous les champs : l'**Aperçu** en bloc de code, le nombre de caractères et, s'il existe, un avertissement listant les emplacements `{{...}}` inconnus du modèle.
- Les actions **Copier le prompt**, **Enregistrer comme nouveau modèle**, **Modifier ce modèle** et **Supprimer ce modèle**.
- Un bloc repliable **Historique (N)**, du plus récent au plus ancien : nom du modèle (ou son identifiant), date et extrait du texte produit. Un clic sur une entrée recharge dans le composeur les valeurs qui avaient servi, avec le message « Valeurs rechargées depuis l’historique. ». Si le modèle d'origine n'existe plus, un message le signale.

## Composer et copier

1. Cliquer un modèle à gauche : ses champs reprennent les valeurs par défaut du modèle.
2. Modifier les champs : l'aperçu et le compteur de caractères se mettent à jour immédiatement. Un champ laissé vide utilise la valeur par défaut du modèle.
3. Cliquer **Copier le prompt** : le serveur compose le texte, l'ajoute à l'historique (100 entrées au plus), le renvoie et l'interface le copie dans le presse-papiers. Le message « Copié » s'affiche ; en cas d'échec, « Copie impossible : sélectionnez l'aperçu à la main. » et un message d'erreur.
4. Les emplacements inconnus du gabarit restent tels quels dans le texte composé et sont signalés sous le compteur.

La page est relue toutes les 30 secondes quand elle est affichée et qu'aucune édition n'est ouverte ; elle n'a pas de bouton Actualiser.

## Créer, modifier, supprimer un modèle

- **Enregistrer comme nouveau modèle** ouvre l'éditeur prérempli avec le modèle courant, sous le nom « <nom> — copie ». Un nouveau modèle est enregistré avec un identifiant dérivé du nom.
- **Modifier ce modèle** ouvre le même éditeur, avec l'identifiant du modèle courant : l'enregistrement remplace ce modèle.
- L'éditeur contient nom (120 caractères), destinataire (200), description (600) et gabarit (8 000, avec compteur). Les champs du formulaire sont déduits des emplacements `{{cle}}` présents dans le gabarit ; les réglages des emplacements déjà connus sont conservés. **Enregistrer le modèle** enregistre et laisse le sous-onglet afficher le modèle ; **Annuler** ferme l'éditeur sans rien écrire.
- **Supprimer ce modèle** demande une confirmation (« Cette action est définitive. ») avant de supprimer le modèle. Le message « Modèle supprimé. » confirme.

## Limites connues

- Sans modèle existant, la liste est vide et le composeur demande d'en choisir un à gauche : aucun bouton de création n'apparaît dans ce cas. La création passe par la copie d'un modèle existant.
- À l'enregistrement d'un nouveau modèle, l'identifiant est un slug du nom ; si un modèle porte déjà ce slug, il est remplacé au lieu d'être dupliqué.
- L'historique n'est alimenté qu'au moment de **Copier le prompt**, pas lors d'une simple prévisualisation.
- Les champs du composeur ont des limites côté serveur (20 000 caractères par valeur) ; les valeurs prises en compte sont celles du modèle au moment de la composition.
- En cas de serveur injoignable, la page affiche « Le serveur du studio ne répond pas. » ou « Modèles indisponibles. ».

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/prompts.py`, `outils/studio/web/prompts.js`, `outils/studio/serveur.py`.
