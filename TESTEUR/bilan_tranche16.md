# Bilan tranche 16 (292af0a), 2026-12-17, contrôle léger

- pytest outils/studio/tests : 179 réussis. roadmap_dynamique.md a changé pendant l'exécution (15:34:47) sans ligne « moi (monde » : les tests écrivent dans une copie ; auteur du changement non identifié.
- Captures 1280x720 (monde, fiche) et mesures à 1280x720 et 1920x1040 sur 4199 : aucun défilement de page, 8 agents, fiche, aller-retour avec « Tranches et attente », aucune erreur de page. Mon instance a des données vides, d'où les états « inconnu ».

## Défauts (mineurs)

1. Les traits hiérarchiques traversent le libellé « Studio Jeux / inconnu » (captures/t16_monde_1280.png).
2. Lu dans web/monde.js, non essayé : le stick droit et les gâchettes sont ignorés tant que la sélection manette est dans la barre de gauche, ce que la légende ne dit pas.

## Non contrôlé

Saisie d'un travail dans le navigateur (couverte par les seuls tests), déplacement et zoom, manette, texte sous 11 px.
