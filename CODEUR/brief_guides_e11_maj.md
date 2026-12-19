# Brief : mise à jour des guides en retard de C-Studio (E11)

13 guides de `DOCUMENTATION/20_guides/` datent du 2026-12-17 alors que le code qu'ils décrivent a changé le 18 :
`appli_studio_ajouter_un_jeu.md`, `appli_studio_chat_urgent.md`, `appli_studio_consoles.md`, `appli_studio_editeur_assets.md`, `appli_studio_manette.md`, `appli_studio_orchestrateur.md`, `appli_studio_pieges.md`, `appli_studio_prompts.md`, `appli_studio_rd.md`, `appli_studio_titrage.md`, `appli_studio_utilisation.md`, `appli_studio_videos.md`, `appli_studio_vitesses_repere.md`.

Pour chacun :
1. Lire le guide, puis le code actuel qu'il décrit dans `outils/studio/` (serveur, modules Python, `web/*.js`, `web/index.html`).
2. Corriger seulement ce qui ne correspond plus au code ; ne rien réécrire sans raison ; ne rien affirmer qui ne soit dans le code.
3. Remplacer l'ancien nom « Studio Jeux » par « C-Studio » quand il désigne l'application (pas la session ni le dossier).
4. Mettre `maj: 2026-12-19` dans le frontmatter, même si le guide était déjà exact après relecture.

Menu actuel : 5 groupes (Jeux, Création, Agents, Pilotage, Réglages), les anciens onglets sont des sous-onglets.

Ne modifier aucun fichier hors de `DOCUMENTATION/20_guides/`. Français sobre, sans emoji. Commandes de lecture seulement.

Terminer par `STATUT : terminé` ou `STATUT : bloqué` avec la raison, et pour chaque guide une ligne : modifié (quoi) ou inchangé.
