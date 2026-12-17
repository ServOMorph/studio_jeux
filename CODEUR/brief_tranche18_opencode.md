Écriture autorisée : `CODEUR/atelier_rd/studio/` seulement (copie de l'atelier de la tranche 15). Tout le reste en lecture seule (la zone `RECHERCHE/` aussi). Aucune installation, aucun commit, aucun serveur à lancer : la ligne « Atelier, port 4198 » et la section « Livraison » ci-dessous ne te concernent pas. Vérifications : `python -m py_compile`, `node --check`, `python -m pytest CODEUR/atelier_rd/studio/tests -q` (test_version peut échouer hors git). Rapport : fichiers neufs, branchements dans les fichiers existants un par un, résultat exact de pytest.

# Tranche 18 : agent R&D dans l'application (demande de l'utilisateur, 2026-12-17)

Atelier, port 4198, sans fenêtre. Base : tranche 15 intégrée.

## Demande (mots de l'utilisateur)
« Ajoute l'agent R et D dans l'appli pour que je puisse communiquer en direct avec lui. Dans tous les chats tu vas analyser ce qui doit être envoyé en R et D avant de développer, R et D aura une file qui sera toujours organisée en fonction des urgences et des contraintes. »

## À produire
1. Chat direct avec la zone RECHERCHE, même mécanisme que `chat_session.py` avec une écoute distincte (`chat_session.py attendre --agent recherche`, `repondre`, sans gêner l'écoute existante). Agent absent : message gardé, annoncé comme tel.
2. File R&D persistante dans `donnees/` (l'application l'écrit ; la zone RECHERCHE la lit et la met à jour par `chat_session.py rd liste|etat <id> <etat>`). Ordre : urgentes d'abord, puis échéance, puis dépendances satisfaites, puis ancienneté. Visible et pliable dans l'application, sans défilement, utilisable à la manette.
3. Tri : toute demande de développement issue d'un chat passe par la question « existe-t-il du réutilisable ? ». Oui ou incertain : entrée dans la file R&D avant la roadmap. Correctif simple : directement à la roadmap. La consigne du Claude rapide porte cette règle (marqueur `[RD]`, traité comme `[RELAIS]`, jamais affiché).
4. Tests pytest : ordre de la file, agent présent ou absent, marqueur, écoutes indépendantes.

## Contraintes
Aucune installation, contrôles Host/Origin existants, aucun texte sous 11 px.

## Livraison
`CODEUR/livraison_tranche18/`.
