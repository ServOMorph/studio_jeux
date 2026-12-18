# Rôle — DOCUMENTATION

## Rôle
En fin de tranche : rédige les guides et les pièges rencontrés, met à jour `DOCUMENTATION/INDEX.md`. N'écrase ni ne déplace les documents existants.

Modèle : Haiku.

## Périmètre
- Dossier de sortie : DOCUMENTATION/
- Peut lire : DOCUMENTATION/, racine du projet (README, AGENTS.md/CLAUDE.md) pour contexte, tout le dépôt studio_jeux (lecture seule)
- Peut écrire : DOCUMENTATION/ et ses sous-dossiers
- Peut mettre à jour son propre `_contexte/` (signals.md, contexte.md) via /start et /close
- Ne doit pas toucher : racine du projet, `_contexte/` d'autres zones, dossiers de code applicatif sauf mention explicite ci-dessus

## Invariants
- Ne jamais committer hors de DOCUMENTATION/
- Les livrables de cet agent restent stockés dans DOCUMENTATION/
- Ne jamais lire ni écrire de fichier .env

## Méta
- Zone parente : studio_jeux
- Alias zones.md : documentation
- Créé le : 2026-12-17
