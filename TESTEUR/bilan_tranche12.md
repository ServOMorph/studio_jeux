# Bilan tranche 12 (7c0922f), 2026-12-17

Instance d'essai sur 4199, navigateur sans fenêtre, serveur 4100 non touché.

## Défauts

- **Tranches 3 et 4 affichées « intégrée » alors qu'elles sont contrôlées** : leur contrôle est consigné dans bilan_tranche1_2.md (sections « Tranche 3 » et « Tranche 4 »), que le nom de fichier ne signale pas. Contournement sans code : `orchestrateur.py tranche 3 controlee`, puis 4.
- **Résumé « Contrôle » de la tranche 10 faux** : « pas de section de défauts » alors que le bilan a une section « Défaut mineur » (rédigée sans puces, donc ignorée). Même limite pour les tableaux (ce bilan-ci et celui de la tranche 11) et les sections « Gênant » ou « Mineur » (tranches 1 et 2).
- **Erreur 500** sur la vue d'ensemble et le détail de tranche si un statut de donnees/orchestrateur.json est une liste ou un objet (orchestrateur.py:154). Cas d'un fichier modifié à la main seulement.

## Conforme

- Trois niveaux et retour par le fil d'Ariane : tranches, cinq agents, « Ce qui vous attend », documents sources ; aucune erreur de console.
- Routes : aucune traversée (chemins encodés, lecteur D:, clés inconnues : 404), paramètre de chemin ignoré, hôte et origine étrangers 403, POST 405.
- Sources absentes, vides, binaires, JSON tronqué ou de mauvais type : réponses 200 ou 404, hors le cas ci-dessus.
- 1280x720 et 1920x1040 : aucun défilement de page ni horizontal, aucun texte sous 11 px ; le panneau défile à l'intérieur pour les longs contenus.
- Autres statuts (1, 2, 5 à 12) conformes aux commits et bilans.

## Remarques

- « contrôlée » signifie qu'un bilan existe, pas qu'il est sans défaut.
- `documents/bilan-١` (chiffre arabe) sert le bilan 1 : sans conséquence.

Scripts : controle_tranche12_sources.py, parcours_tranche12.py. Captures : captures/t12o_*.png.
