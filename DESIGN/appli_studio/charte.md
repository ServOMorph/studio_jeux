# Charte graphique — application du studio

Statut : proposition, à valider. Référence : `ref_visuelle.png` (1536 x 1024).

## Direction
Carnet d'aventure nocturne : fond bleu nuit peint au pinceau, fiches en parchemin, accents dorés,
illustrations peintes et lumineuses. Bords irréguliers, encrés.

## Palette
Valeurs relevées sur la référence ; les rôles sont proposés.

| Rôle | Couleur |
|------|---------|
| Fond principal | #022247 |
| Fond profond (ombres, contours, texte sur clair) | #011A37 |
| Parchemin (fiches) | #F9DB9F |
| Parchemin ombré | #E5B35C |
| Accent (onglet actif) | #F8B521 |
| Bouton principal | #F7B94A |
| Étapes de progression | #ECA92D |
| Crème (logo, icônes, texte sur fond sombre) | #FADBA4 |

## Typographies
La référence est une image générée : ses polices ne sont pas identifiables. Équivalents libres proposés (licence OFL).

| Usage | Police | Taille à 1536 x 1024 |
|-------|--------|----------------------|
| Logo | Kalam Bold, capitales | 56 px |
| Titres de fiches | Crimson Text Bold | 46 px |
| Menu, boutons | Crimson Text SemiBold | 36 px |
| Libellés de progression | Crimson Text Regular | 24 px |

## Disposition
- En-tête : logo à gauche, menu « Jeux, Design, Tests, Publication », boutons de fenêtre à droite.
- Barre latérale : 4 icônes (manette, crayon, fiole, fusée), dans le même ordre que le menu.
- Zone centrale : une fiche par jeu, deux colonnes. Au-delà de deux jeux : défilement vertical.
- Fiche : titre, illustration, bouton « Lancer » à cheval sur le bas de l'illustration, progression.

## Composants et états
| Composant | États |
|-----------|-------|
| Onglet | actif (aplat de pinceau doré), inactif (texte crème), survol (soulignement doré) |
| Bouton Lancer | normal, survol (éclairci), enfoncé (décalé de 2 px), indisponible (désaturé) |
| Étape de progression | atteinte (pastille dorée pleine), en cours (anneau doré lumineux), à venir (anneau brun vide) |

La référence montre toutes les étapes pleines : l'application doit afficher l'avancement réel de chaque jeu.

## Éléments à produire
- [ ] Fond bleu nuit peint, sans texte (au moins 1920 x 1080)
- [ ] Cadre de fiche en parchemin, découpable en 9 tranches
- [ ] Cadre de barre latérale
- [ ] Bouton doré, sans texte
- [ ] Aplat de pinceau de l'onglet actif
- [ ] Logo (croissant de lune et étoile), fond transparent
- [ ] 4 icônes, crème, fond transparent
- [ ] Pastilles de progression (3 états)
- [ ] Illustration Duel Clairière (arche en forêt), sans interface
- [ ] Illustration CoreDive (ruines et montagnes), sans interface
- [ ] Feuillage décoratif des coins inférieurs, fond transparent

## Points ouverts
- Nom du studio : C-Studio (voir « Logo officiel »).
- Les illustrations sont des ambiances : leur fidélité au contenu réel des jeux n'est pas vérifiée.
- Technologie de l'application : non choisie.

## Logo officiel (provisoire, 2026-12-17)
`maquette/img/logo-officiel.png` : croissant (le C), étoiles et « STUDIO » au pinceau. Nom : C-Studio.
