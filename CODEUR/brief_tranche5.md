# Brief CODEUR — tranche 5 (finitions avant l'ouverture de 14h), à livrer vite

Dossier d'écriture : `outils/studio/`. Tranches 1 à 4 commitées (aucun commit de ton côté). Essais sur le port 4199.
Personne ne contrôle en ce moment : tu peux modifier les fichiers existants. Les 30 tests restent verts.

1. Liste des jeux : quatre cartes par ligne en 1920 de large, cartes moins hautes, pour que les huit jeux tiennent
   sans défilement en 1920x1040 (chat replié), et sans titre coupé chat ouvert.
2. Libellés : états affichés avec accents (« terminé », « en cours », « en attente ») quelle que soit la valeur stockée.
3. Actions ouvertes et « À faire » : ne plus afficher les marqueurs bruts. `[P1|ouvert]` devient une pastille de
   priorité et un statut ; `[ ]` / `[x]` deviennent une case décochée ou cochée (non modifiable).
4. Erreur du portail de voix : afficher le message lisible (« Session inconnue. » et quoi faire : déclarer
   `studio_jeux` dans `vram_lock.py` de VertIA et lever la pause), jamais le JSON brut.
5. Case « Lire les réponses » : visible et lisible quand elle est décochée.
6. Bouton « Enregistrer le retour » : texte centré dans le bouton.
7. En bas de la barre latérale ou de l'en-tête : la version (date et identifiant court du dernier commit de
   `outils/studio`, lus par git ; absent si git échoue).

Bilan : fichiers modifiés, résultat des tests, captures 1920x1040 de la liste et du chat dans `CODEUR/captures_tranche5/`.
