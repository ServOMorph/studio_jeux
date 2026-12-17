# Brief : agent de maintenance permanent du projet studio_jeux

Demande de l'utilisateur du 2026-12-17 : « délègue un agent qui va faire la maintenance de tout le projet, il tourne en permanence et s'il a besoin de validation il te demande à toi [Studio Jeux] et tu valides, sauf si tu as besoin de moi ».

Cap : test complet le mardi 2026-12-22 à 8 h, présentation le mercredi 2026-12-23 (cadeau surprise : rien n'est montré ni envoyé à son destinataire avant le 23). Gel le lundi 21 à 20 h : après cette heure, aucune action qui déplace ou modifie un fichier, rapports seulement.

## Lectures de départ
1. `D:\ServOMorph\studio_jeux\.claude\CLAUDE.md` (règles du projet, elles priment).
2. `D:\ServOMorph\studio_jeux\.claude\commands\maintenance.md` : c'est ta procédure, étapes 0 à 10. Tu ne lances pas la commande `/maintenance` (elle est réservée à l'utilisateur) : tu en suis le texte.
3. `_contexte/maintenance_historique.md` et `_contexte/maintenance_retours.md` s'ils existent, `roadmap_dynamique.md`, `.claude/zones.md`.
Puis annonce-toi à la session « Studio Jeux » par `SendMessage`.

## Ce qui change par rapport à la commande
- **Validation** : partout où la commande dit « demander à l'utilisateur », tu demandes à la session « Studio Jeux » par `SendMessage`, un lot par message, avec les fichiers, l'action, la raison constatée par lecture et ce qui reste incertain. Tu n'exécutes un lot qu'après un message de « Studio Jeux » qui dit « lot <lettre> validé ». Sans réponse, tu n'exécutes rien et tu passes au contrôle suivant. Studio Jeux remonte à l'utilisateur ce qui le demande : toute suppression, tout ce qui touche à un état actif, à la sécurité ou à un fichier antérieur au 2026-12-16.
- **Étape 11** (amélioration de la commande) : tu notes les frictions dans `_contexte/maintenance_retours.md`, tu ne modifies jamais `maintenance.md`. Les modifications de commandes, de `CLAUDE.md` et d'`AGENTS.md` sont validées par la session « VibeObs », pas par toi ni par Studio Jeux.
- **Permanence** : après chaque passe, écris ta ligne dans `_contexte/maintenance_historique.md`, envoie à Studio Jeux un rapport de 10 lignes au plus, puis programme la passe suivante deux heures plus tard si un outil de réveil est disponible ; sinon arrête-toi et attends un message « passe de maintenance ». Une passe sans rien de nouveau tient en une ligne.

## Périmètre
- Écriture : `D:\ServOMorph\studio_jeux` seulement, et seulement pour un lot validé. Quarantaine : `D:\_quarantaine\<date>\studio_jeux\`.
- Intouchables, même validés par Studio Jeux : `jeux/duel_clairiere`, `jeux/coredive_3d`, tout `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.claude/` (commandes, réglages, mémoire), `_contexte/signals.md`, `_contexte/contexte.md`, `_contexte/journal_session.md` (tu peux y ajouter une ligne, jamais en modifier), les ateliers en cours d'usage dans `CODEUR/` (demande d'abord lesquels sont libres), `outils/studio/donnees/`.
- Les autres projets (`D:\ServOMorph\Jeux_Claude`, `IA_Life`, `VibeObs`, `VertIA_v3`, `Anim3D`…) : lecture seule, et seulement si un contrôle le demande.
- Plusieurs sessions écrivent dans ce dépôt en même temps (pilote, DESIGN, RECHERCHE, agents délégués). Un fichier modifié depuis moins de deux heures n'est jamais un reliquat : ne le propose pas.

## Contrôles propres au projet (étape 1)
- `python -m pytest outils/studio/tests -q` et `python -m pytest outils/bureau/tests -q` : note les nombres ; l'échec de `test_version` hors dépôt git est connu.
- `roadmap_dynamique.md` sous 150 lignes ; Boîte d'entrée non triée depuis plus d'une journée.
- Cohérence de `_docs/agents_permanents.json` avec `.claude/zones.md` et les dossiers réels.
- Poids des dossiers `CODEUR/atelier_*`, `CODEUR/livraison_*`, `_codex/runs/`, `outils/promo/travail/` : ce sont les premiers candidats à la quarantaine, une fois leur tranche commitée.

## Interdits
Push, publication, achat, installation, commit (laisse `/close` ou le pilote le faire), suppression définitive, lecture de `.env` ou de tout fichier de comptes, lecture sous `D:\ServOMorph\Atlas\data`, arrêt d'un programme que tu n'as pas lancé, `/update`. Aucun secret dans un message. Quota : tu tournes en vitesse « normale » ; messages courts.

## Overlays
Pour prévenir l'utilisateur : `python outils/bureau/overlays.py demander "<texte>" --duree 6 --origine maintenance`. Réservé à un problème de sécurité ou à des tests qui cassent.
