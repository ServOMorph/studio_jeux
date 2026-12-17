# Signals — studio_jeux   (MAJ 2026-12-18)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] C-Studio : suivre « En cours » puis « À faire » de la roadmap (présentation du 23/12, gel le 21 à 20 h, test le 22 à 8 h)
  - fait quand: la tâche « En cours » est close (menu_titres.css et fonds de cartes de DESIGN intégrés, guides doc_cstudio relus, tranche 29 lots 3 et 4, E8 à E12).
  - réf: `roadmap_dynamique.md`, `_docs/presentation_2026-12-23.md`.
- [P1|ouvert] Trier la Boîte d'entrée de la roadmap : robot qui marche sur les cartes (DESIGN), transparence des cartes baissée de 10 % (chat), guidage pas à pas des tests manuels en partie, synthèse animée d'un agent terminé (chat, non inscrite)
  - fait quand: chaque entrée est classée dans « À faire », « En attente de moi » ou « Terminé ».
  - réf: `roadmap_dynamique.md`, `DESIGN/appli_studio/mascotte_marche.js`.
- [P1|ouvert] Transmettre à la session Nuit Cendrée, à sa reprise, les retours vocaux du test du 17/12 (campagne à deux) et faire préciser par l'utilisateur les remarques incertaines
  - fait quand: la session Nuit Cendrée a accusé réception de la liste, les points incertains sont précisés ou écartés.
  - remarques incertaines, hors roadmap : « ne donne pas de bon instant quand on est sur les bosses » (bonus pendant les boss ?) ; amélioration à la machine qui devrait aussi remplir l'arme et le chargeur ; « je ne sais pas ce que j'ai encore » (pièces de la quête) ; terminal d'extraction peu reconnaissable ; monstre apparu à côté des joueurs.
  - réf: `roadmap_dynamique.md` (Boîte d'entrée, entrée « utilisateur à la voix »).
- [P1|attente utilisateur] Sessions Sonnet arrêtées depuis le 17/12 à 19:52 (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life) : reprise sur sa décision seule, au rythme du repère 5 h
  - fait quand: l'utilisateur a demandé la reprise et le message « reprise » est envoyé, ou les sessions sont closes.
  - réf: `_contexte/reprise_equipe.md`, `_docs/agents_permanents.json`.
- [P1|ouvert] Jouer le duel entre deux machines distantes (critère de réussite de la mission, non constaté)
  - fait quand: un duel complet joué via ZeroTier avec l'ami, même score et même vainqueur sur les deux écrans.
  - réf: `tests_manuels.md`, `jeux/duel_clairiere/README.md`.
- [P1|ouvert] Passer les 5 autres contrôles manuels du duel (clavier-souris, animations, équilibrage, machine 16 Go, test commenté au micro)
  - fait quand: chaque section de `tests_manuels.md` est validée et supprimée, ou transformée en tâche.
  - réf: `tests_manuels.md`.
- [P1|attente utilisateur] CoreDive 3D : reprendre les tranches F et G et premier essai humain ; dossier intouchable tant que l'interdit n'est pas levé (Com SV, livraison le 05/01)
  - fait quand: interdit levé ou confirmé ; les 7 sections « CoreDive 3D » de `tests_manuels.md` validées ou transformées en tâches.
  - réf: `_docs/compte_rendu_mission_coredive_3d.md`, `tests_manuels.md`.
- [P2|attente utilisateur] Essais réels de C-Studio : réservation de VRAM au lancement de CoreDive 3D, relance au démarrage de Windows, manette, capture
  - fait quand: les sections correspondantes de `tests_manuels.md` sont validées et supprimées.
  - réf: `tests_manuels.md`, `run_demarrage.py`.
- [P2|ouvert] Redémarrer le serveur de C-Studio (non redémarré depuis la tranche 31 : le catalogue de mise en page ignore l'objet « sous-onglets »)
  - fait quand: bandeau accepté, serveur relancé avec `python.exe` caché (jamais `pythonw`), page servie.
  - réf: `outils/bureau/prevenir_fermeture.py`, `outils/studio/serveur.py`.
- [P2|ouvert] Écoute vocale filtrée sur « Roberto » : essai en conditions réelles (micro, jeu ouvert)
  - fait quand: une partie commentée a été suivie avec le filtre et son journal relu en fin de partie.
  - réf: `outils/bureau/ecoute_roberto.py`.
- [P2|attente utilisateur] Décisions en attente : opencode Go jusqu'au 23/12 puis gratuit, logo SereniaTech, plan des animations, 5 points de la tranche 29, déroulé du 23, `opencode.json`, `musique_rock.wav`, audit de la roadmap
  - fait quand: chaque point de « En attente de moi » de la roadmap est tranché.
  - réf: `roadmap_dynamique.md`, `_docs/audit_roadmap_dynamique.md`.
- [P2|attente utilisateur] Arrêter le suivi de mission du Tableau de bord (encore « en cours » au relevé du 18/12 à 00:22)
  - fait quand: `GET http://127.0.0.1:4000/api/pilotage/mission` répond `enCours: false` (arrêt à lancer par l'utilisateur, jeton requis).
  - réf: `.claude/commands/lancement_fable.md`.
- [P2|attente utilisateur] Décider des outils tiers de la veille (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé
  - fait quand: chaque recommandation de la veille est adoptée ou écartée par l'utilisateur.
  - réf: `_docs/veille_github.md`.
- [P2|ouvert] Voix du test commenté du duel (session `studio_jeux` déclarée chez VertIA le 17/12 ; voix et transcription essayées sur Nuit Cendrée seulement)
  - fait quand: une transcription réelle et une réponse vocale ont été produites pour une partie du duel.
  - réf: `outils/playtest/README.md`.
Backlog : 6 entrées (finding 3, amélioration 2, piste 1) — `_contexte/backlog.md`

## Contexte chaud
- Quotas : fenêtre de 5 h remise à zéro le 18/12 à 00:20 ; semaine 58 % et Fable 21 % au relevé du 17/12 à 23:08, remises à zéro le samedi 19/12 à 17 h ; 2 réinitialisations Fable restantes (décision de l'utilisateur seul).
- Consignes de l'utilisateur : arrêt propre à 95 % de la fenêtre de 5 h ; le prévenir aux moments de `/close` (fin de journée, avant le gel du 21 à 20 h) ; lui écrire dans la session plutôt que par le chat de l'appli.
- Voix : l'utilisateur appelle la session « Roberto » ; annonces en voix seule (`--sans-texte`) ; réponse à voix haute sur appel seulement.
- Lancements d'applis et de jeux par les agents : écran 3 ; C-Studio sur le principal ; jamais de fermeture de l'appli sans le bandeau.
- opencode : modèle `opencode-go/deepseek-v4.1-flash`, 8 agents au plus ; Codex : `gpt-6.3-astra` par le `codex.exe` de l'application, toute retouche supplémentaire sur accord.
- DESIGN a écrit pendant l'arrêt des sessions Sonnet (envois du 17/12 à 23:13 et 23:19, dits demandés par l'utilisateur) ; prié de grouper ses envois.
- Tâches de fond de la session : écoute du chat de l'appli et sauvegarde de reprise toutes les 15 min (s'arrêtent avec la session).
- Résidus hors commit : fichiers des zones DESIGN, TESTEUR, CODEUR, DOCUMENTATION, RECHERCHE (leurs sessions ne sont pas closes), `.claude/zones.md`, `.claude/memory.md`, `.claude/commands/maintenance.md`.

## Dernière session (2026-12-18)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-18

## Décisions prises
- Application « C-Studio » (`python run_studio.py`, Flask 127.0.0.1:4100) construite par tranches : brief, atelier, opencode, contrôle, intégration, commit local.
- Cap : gel le 21/12 à 20 h, test complet le 22 à 8 h, présentation le 23 à Nino (cadeau surprise).
- Mission Com SV avec VibeObs (planning commun, livraisons du 05/01, jeu surprise du 11/01).
- Sessions Sonnet arrêtées le 17/12 à 19:52, Fable seule ; délégation à opencode Go et Codex.
- Lancements sur l'écran 3, bandeau avant toute fermeture de l'appli, overlays validés par un clic.

## Livrables produits ou modifiés
- `outils/studio/` : tranches 1 à 31 (dont menu en 5 groupes, VRAM, Monde avec VibeObs) ; 353 tests réussis le 18/12 à 00:33.
- `outils/bureau/` : overlays, reprise, intégrateur d'atelier, écoute filtrée « Roberto » (4 tests réussis).
- `run_studio.py`, `run_agents.py`, `run_demarrage.py`, `run_bureau.py`, `TESTEUR/parcours_auto.py`, lanceurs `_codex/`.
- `_docs/presentation_2026-12-23.md` (version 1), commandes `/agent_studio`, `/prompt_overlay`.
- Correctif de la pastille des sous-onglets (`9998bea`).

## Hypothèses validées / invalidées
- VALIDE : test de Nuit Cendrée à la voix (campagne à deux, 17/12) ; parcours automatique 30 passages sans accroc.
- INVALIDE : serveur lancé avec `pythonw` (terminaux qui clignotent) -> `python.exe` caché.
- EN ATTENTE : filtre vocal en conditions réelles ; robot qui marche (DESIGN) non relu ; essais de l'utilisateur.

## Prochaine étape exacte
Trier la Boîte d'entrée (robot qui marche de DESIGN à relire puis intégrer, transparence des cartes), puis reprendre « En cours » de la roadmap : `menu_titres.css` et fonds de cartes.

## Question bloquante pour la session suivante
Les sessions Sonnet (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life) reprennent-elles, et quand ?
