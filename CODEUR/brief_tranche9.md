# Brief CODEUR — tranche 9 (captures réelles, adaptation à l'écran), dans l'atelier

Demandes de l'utilisateur relayées par DESIGN. Atelier réaligné sur `outils/studio/` (commit 2c06f0a), port 4198,
aucune installation, aucun commit, j'intègre.

1. Images des jeux : captures réelles fournies par DESIGN dans `DESIGN/appli_studio/maquette/img/`
   (`capture-nuit_cendree.jpg`, `capture-nino_2d.jpg`, `capture-coredive_3d.jpg`, `capture-ponganoid_v6.jpg`,
   `capture-jeux_2d_auto.jpg`, `capture-pixelart.jpg`). Champ `image` de `projets.json` pointé dessus (fais la
   modification dans l'atelier à partir du `projets.json` actuel de `outils/studio/`, sans toucher aux autres champs).
   IA_Life et LoomKeeper_v3 : pas d'image, cartouche « Pas encore de capture ». Image manquante sur le disque : même
   cartouche, pas d'icône cassée.
2. Adaptation à l'écran, sans défilement de page : reprendre le principe de la maquette (`ajuster()` en fin de
   `DESIGN/appli_studio/maquette/index.html` : échelle = min(largeur/1920, hauteur/1080)) pour le cadre général.
   La page elle-même ne défile jamais, à aucune taille de fenêtre de 1280x720 à 2560x1440 ; les contenus longs
   (actions ouvertes, documents, listes d'assets, chat, résultats) défilent dans leur propre panneau. Liste des jeux :
   les huit cartes restent visibles sans défilement, chat replié comme ouvert. Texte toujours lisible : si l'échelle
   descend sous 0,7, préférer réorganiser plutôt que rétrécir davantage.
3. Vérifier que la visionneuse, le lecteur de documents et la maquette en cadre isolé restent utilisables à l'échelle
   réduite (clics alignés, pas de zone inatteignable).

Critère de fin : pytest vert ; mesures de `scrollHeight` du document égales à la hauteur de la fenêtre sur toutes les
pages à 1280x720, 1366x768, 1600x900, 1920x1040, 2560x1400 ; captures dans `CODEUR/captures_tranche9/`.
Bilan : liste exacte des fichiers à intégrer, résultat des tests et des mesures, choix à valider.
