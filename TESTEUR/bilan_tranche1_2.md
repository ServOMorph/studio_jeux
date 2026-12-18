# Bilan de test — application Studio Jeux, tranches 1 et 2 (2026-12-17, 12:18-12:24)

Version contrôlée : tranche 2 livrée à 12:21 (serveur relancé après). pytest : 20 réussis.
Aucun défaut bloquant. Critères de mission 1, 2 et 3 constatés.

## Gênant
- **G1. Lancer annonce « terminé sans erreur (code 0) » alors que le jeu tourne.** `run.py` démarre le jeu puis rend la main ; le bouton reste actif, donc plusieurs exemplaires sont possibles (déduit, non cliqué deux fois), et un plantage du jeu passerait pour un succès. Capture `05_lancer.png`, jeu : `05b_jeu.png`.
- **G2. Fenêtre de 1920x1080 non maximisée : les 48 px du bas passent sous la barre des tâches** (zone de travail 1920x1032). `--start-maximized` sans effet (`run_studio.py`, ligne 53). Captures `06_fenetre.png`, `20_fenetre_tranche2.png`.
- **G3. Titres coupés sur les cartes** depuis l'ajout du panneau Chat : « PixelArt_Jeux_Progressif » est tronqué, « Jeux_2D_Auto_Claude » déborde. Captures `11_liste.png`, `20_fenetre_tranche2.png`.
- **G4. Page Équipe sans aucune activité déclarée** (`donnees/activite.json` absent) : le critère 6 ne montre rien tant que le chef de projet n'écrit pas les tâches avec `activite.py`. Capture `13_equipe.png`.

## Mineur
- M1. Markdown affiché brut : accents graves, `[ ]`, `[P1|ouvert]`, tests manuels en police à chasse fixe.
- M2. Fiche, Tests et Équipe limités à 1100 px : bande vide avant le Chat.
- M3. L'encart Résultat disparaît au rechargement de la page.

## Réussi
- Huit entrées dans l'ordre ; dates de commit, nombres d'actions, de tâches et de tests manuels conformes aux fichiers.
- Refus : Host et Origin externes (403), identifiant inconnu (404), commande absente (409), accès hors dossier (404).
- Tester Nuit Cendrée (tranche 1, `taches.py` inchangé depuis) : 103 s, 477 tests, 0 échec ; bouton désactivé et second appel refusé (409).
- Lancer Nuit Cendrée : le menu du jeu s'affiche.
- `run_studio.py` : ouverture sur l'écran principal ; fermeture de la fenêtre libère le port ; second lancement sans effet sur le premier.
- Retours : Nuit Cendrée et PixelArt enregistrés, champ vide refusé, brouillon conservé, HTML non interprété, visible par `retours.py list`.
- Chat : réponse « reçu » en 4 s, bouton désactivé pendant l'attente, historique conservé après rechargement.
- Nuit Cendrée : `git status` inchangé après les essais.

## Non contrôlé
Lancer et Tester des autres projets ; `check.py` lancé à la main pour comparaison ; second message du chat (reprise de conversation), erreurs et délai du chat, étendue réelle de lecture de ses outils ; lancement avec un serveur démarré à part ; retour vu dans le jeu.

## Traces laissées par le test (non supprimées)
- `%APPDATA%\Godot\app_userdata\Nuit Cendrée\retours.json` : le fichier n'existait pas, il contient le seul retour d'essai.
- `outils/studio/donnees/retours/pixelart.json` : un retour d'essai.
- `outils/studio/donnees/chat.json` : l'échange d'essai ; le prochain message reprendra cette conversation.

## À savoir avant 14h
`run_studio.py` réutilise un serveur déjà présent sur 4100 : un ancien serveur laissé ouvert servirait l'ancien code. À 12:24, le port était libre.

## Tranche 3 (12:30-12:34)
pytest : 23 réussis. Aucun défaut bloquant ni gênant.

Constaté :
- Fenêtre maximisée sur l'écran principal (-8,-8,1928,1040) : G2 corrigé.
- Lancer Nuit Cendrée : « en cours d'exécution », bouton désactivé, second appel 409, un seul exemplaire, état conservé après rechargement ; jeu fermé : « lancé, puis fermé (résultat non vérifié) » en 1,2 s, bouton réactivé.
- Tester Nuit Cendrée : 104 s, 477 tests, 0 échec ; encart conservé après rechargement, pendant et après.
- Retours (Nuit Cendrée, PixelArt) : destination affichée, markdown rendu, HTML non interprété, statut et réponse conservés.
- Chat : un message, liste, gras et code rendus ; « Nouvelle conversation » vide le panneau et archive l'ancienne.
- Titres entiers, Équipe avec les quatre activités déclarées, rien de coupé en 1920.

Mineur :
- Trois cartes par ligne : huit jeux sur trois rangées, PixelArt et LoomKeeper demandent de défiler.
- « Enregistrer le retour » touche les bords de son bouton peint.
- « termine » affiché sans accent.
- `[ ]` et `[P1|ouvert]` toujours bruts.

Traces de la tranche 3 supprimées (retours.json de Nuit, retour PixelArt, chat et son archive). Reste `donnees/activite.json`, qui indique encore testeur « en cours ».

## Tranche 4 (12:35-12:36)
pytest : 30 réussis. Aucun défaut bloquant ni gênant.

Constaté :
- Page Studio : mention « à valider », 7 phases, métiers (6 « à créer »), modes des 8 jeux.
- Fiche : les quatre modes, « à définir ».
- Micro : message « Voix indisponible : Session « studio_jeux » non déclarée… », aucun appel au portail depuis le bouton ; chat écrit ensuite fonctionnel.
- Appel unique au portail : 503, réponse `session_inconnue` / « Session inconnue. ».
- Non-régression : 8 cartes, API et refus, onglet Retours, Tests, Équipe, fenêtre maximisée. Tester et Lancer non rejoués.

Mineur :
- Une erreur venant du portail s'affiche en JSON brut (vue par appel direct, pas depuis le bouton).
- Case « Lire les réponses » décochée affichée en carré sombre, peu lisible.

La section « retour vu depuis le jeu » de `tests_manuels.md` cite un retour d'essai supprimé depuis : saisir un nouveau retour avant de la jouer.
Trace supprimée : l'échange de chat d'essai.
