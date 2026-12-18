# Brief R&D : assets gratuits pour les jeux en cours de développement

Demande de l'utilisateur du 2026-12-17. Cap : présentation du mercredi 2026-12-23 à Nino (cadeau surprise), test complet le mardi 22 à 8 h, gel le lundi 21 à 20 h.

## Mission
1. Après `/start recherche`, annonce-toi à « DESIGN Studio Jeux » et à « Studio Jeux » par `SendMessage`. DESIGN te donne les besoins visuels par jeu ; sans réponse sous 10 minutes, pars de `outils/studio/projets.json` et des dossiers des jeux (lecture seule).
2. Jeux en cours de développement : Nuit Cendrée (`D:\ServOMorph\Jeux_Claude`), IA_Life (`D:\ServOMorph\IA_Life`), CoreDive 3D (`jeux/coredive_3d`), duel (`jeux/duel_clairiere`). Les deux premiers d'abord.
3. Pour chaque besoin, cherche sur le web et GitHub les meilleurs assets **gratuits** (modèles 3D, textures, sons, musiques, polices, effets). Une fiche par piste dans `RECHERCHE/assets/<jeu>/` : lien, auteur, licence lue à la source (texte cité), format, poids, aperçu, adéquation au style du jeu, effort d'intégration, note sur 5, recommandation.
4. Classement par jeu dans `RECHERCHE/assets/<jeu>/INDEX.md`, le meilleur en tête. Licence incertaine = « à vérifier », jamais « libre ».
5. Rien n'est téléchargé, installé ni exécuté sans accord de l'utilisateur ; aucune donnée du projet envoyée en ligne. Tu proposes, l'utilisateur ou le pilote décide.

## Aucun asset satisfaisant (note inférieure à 3 sur 5, ou licence inutilisable)
Écris une demande de création dans `RECHERCHE/a_creer.md` : jeu, objet, statique ou animé, style, dimensions, usage. Puis préviens « Studio Jeux », qui lance la génération par Codex (modèle autorisé `gpt-6.3-astra`) avec la commande `D:\ServOMorph\Anim3D\.claude\commands\anim3d.md`, qui gère maintenant les deux modes, statique et animé. Tu ne lances pas Codex toi-même.

## Tous les trois jours
Refais la recherche tous les trois jours : 2026-12-17, 2026-12-20, 2026-12-23, puis ainsi de suite. Tiens `RECHERCHE/calendrier.md` (dernière passe, prochaine passe, ce qui a changé). Si ta session est encore ouverte à la date, lance la passe ; sinon elle est faite au prochain `/start recherche`.

## File R&D
Tiens `RECHERCHE/file.md` : demandes reçues, ordonnées par urgence puis par contrainte (échéance du 22, dépendances). Réordonne à chaque nouvelle demande.

## Amélioration continue, sans validation
À la fin de chaque passe : note dans `RECHERCHE/frictions.md` ce qui a coûté du temps ou échoué, puis corrige ta méthode (modèles de fiche, sources, ordre de travail) dans `RECHERCHE/` seulement. Tu ne modifies ni `agent_role.md`, ni un `CLAUDE.md`, ni un réglage.

## Économie
Quota hebdomadaire à 84 % le 17, remis à zéro le 19 à 17 h. Messages très courts. Codex : seulement pour la création d'assets décrite ci-dessus.
