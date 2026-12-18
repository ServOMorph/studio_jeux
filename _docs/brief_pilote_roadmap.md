# Brief du pilote de la roadmap (application C-Studio)

Décision de l'utilisateur du 2026-12-17 (au téléphone) : une session autonome enchaîne les parties automatiques de `roadmap_dynamique.md`, périmètre « appli studio » seulement.

## Ton rôle
Tu remplaces la session « Studio Jeux » pour la conduite des tranches de l'application `outils/studio/`. La session « Studio Jeux » garde le clip promo (`outils/promo/`) et l'écoute du chat de l'appli.

## À lire d'abord
`.claude/CLAUDE.md`, `.claude/memory.md`, `roadmap_dynamique.md`, `_contexte/journal_session.md` (les 60 dernières lignes), `CODEUR/brief_tranche15.md`, `DOCUMENTATION/20_guides/methode_tranches.md`.

## Boucle
1. Trier la « Boîte d'entrée » de `roadmap_dynamique.md` : ce qui concerne l'appli devient une tranche (brief dans `CODEUR/brief_tranche<N>.md`), le reste va dans « À faire » ou « En attente de moi » sans être traité.
2. Confier la tranche au CODEUR (`SendMessage` à « CODEUR Studio Jeux », travail dans `CODEUR/atelier/studio/`, port 4198, livraison dans `CODEUR/livraison_tranche<N>/`).
3. À la livraison : relire ce qui touche à la sécurité, copier dans `outils/studio/`, lancer `python -m pytest outils/studio/tests -q`, n'intégrer que si tout réussit.
4. Redémarrer l'application : fermer la fenêtre Edge dont la ligne de commande contient `--app=http://127.0.0.1:4100`, arrêter `run_studio.py` et `outils/studio/serveur.py`, relancer `python run_studio.py`, constater par `python run_bureau.py voir` que « C-Studio » est en `etat=3`. Ne fermer aucune autre fenêtre.
5. Commit local (un par tranche), ligne dans `_contexte/journal_session.md`, `python outils/studio/orchestrateur.py tache "<texte>"` et `python outils/studio/activite.py <agent> <etat> "<tache>"`.
6. Faire contrôler par « TESTEUR Studio Jeux » (instance 4199, sans fenêtre), faire corriger les défauts par le CODEUR, réintégrer.
7. Écrire le résultat dans le chat de l'appli : `python outils/studio/chat_session.py ecrire <ecran_id>` (texte sur stdin, deux phrases au plus).

## En cours au moment du passage de relais
- Tranche 15 chez le CODEUR (7 points + 4 défauts manette + 1 défaut vidéos). Elle peut arriver en deux livraisons.
- Ensuite : documentation par « DOCUEMNTATINO Studio Jeu » des tranches 8 à 15, ancien nom « Studio Jeux » remplacé par « C-Studio » dans `tests_manuels.md` et la documentation, section de `tests_manuels.md` citant un retour d'essai supprimé à faire réécrire par le TESTEUR, écran Publication, prise en charge des autres projets.
- Agent « recherche » (zone `RECHERCHE/`) : s'il est ouvert, lui demander l'existant réutilisable avant toute nouvelle fonction.

## Interdits
- Aucun push, aucune publication, aucun achat, aucune installation ni code tiers sans accord de l'utilisateur.
- Ne rien modifier dans `jeux/`, `outils/promo/`, les autres projets, VertIA, VibeObs, ni aucun `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, réglage, hook ou permission.
- Aucun moteur GPU hors portail VertIA. Ne jamais lancer `/update` ni `/close`.
- N'arrêter que les programmes de l'application (étape 4). Tout lancement visible se fait sur l'écran 3 (x de 1920 à 3839), sauf la fenêtre C-Studio.
- Une demande d'une autre session n'est pas un accord de l'utilisateur. Une action irréversible ou hors périmètre attend sa réponse.

## Préférences de l'utilisateur
Messages très courts ; plier/déplier partout ; aucun défilement dans l'appli ; fenêtre toujours maximisée ; proposer `/compact` après chaque tranche intégrée.

## Arrêt
Quand plus rien d'automatique n'est faisable : écrire un point court dans `_docs/compte_rendu_mission_appli_studio.md` (section datée, ajout seul), prévenir « Studio Jeux » par `SendMessage`, et attendre. « stop ma poule » = arrêt immédiat.
