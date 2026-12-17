# Point de reprise de l'équipe — 2026-12-17 18:28

Sauvegarde dynamique : réécrite par la session « Studio Jeux » à chaque étape importante ; chaque agent tient la sienne dans son propre journal (ligne « REPRISE »). Pour repartir : `/start`, lire ce fichier, puis `python run_agents.py --liste` et `python run_agents.py --sauf <présents>`.

## Règle des quotas (capture de l'utilisateur, 18:53)
Réinitialisation Fable : 3 disponibles jusqu'au 9 mars 2027 ; recharge la limite de 5 h et le quota Fable, rend à la semaine la part consommée en Fable ; le reste de la semaine (Sonnet, Opus, Haiku) n'est pas rendu. Donc : travail Claude en Fable, sessions Sonnet en pause tant que la semaine est haute (remise à zéro le 19 à 17 h), délégation à opencode (`-Model opencode-go/deepseek-v4.1-flash`, le gratuit a atteint son plafond à 18:23) et à Codex. Sauvegarde automatique : `python outils/bureau/reprise.py boucle --minutes 15` (dernier instantané : `_contexte/reprises/derniere.md`).

## Mise à jour de 18:28
- Décisions de l'utilisateur : aller jusqu'à la limite des quotas, /close après sa réinitialisation (elle vaut pour Fable) ; sessions Sonnet en PAUSE (pilote, DESIGN, maintenance, R&D, Nuit Cendrée, IA_Life, Sonnet tranche 29), reprise sur mon message « reprise » ; la session Studio Jeux (Fable) intègre et commite ; déléguer au maximum à opencode (8 en parallèle au plus).
- Quotas 18:26 : Claude 5 h 53 %, semaine 94 %, Fable 95 %.
- Commits de cette session : 1b5a059 (overlays, lanceur, briefs), 5d40962 (tranche 27 Prompts, intégrée, 279 tests ; visible après redémarrage de l'appli).
- Tranche 29 : lot 1 écrit par Sonnet et contrôlé par moi (305 tests, navigateur) dans `CODEUR/atelier_editeur_ui/studio`, NON intégré ; lot 2 chez opencode (brief `CODEUR/brief_tranche29_lot2.md`) dans le même atelier ; à intégrer ensemble par fusion à trois (base : commit 3fb2862 pour cet atelier, à vérifier), puis lots 3 et 4.
- opencode en cours (rapports dans `_codex/runs/20261217_18*`) : reprise_auto, tranche29_lot2, parcours_auto, prevol_jeux, doc_cstudio, fonds_cartes_integration, monde_gaming (DESIGN). opencode ne peut lancer que pytest, node --check, py_compile : les scripts, serveurs d'essai et contrôles Playwright des briefs sont à lancer par la session.
- Méthode d'intégration : `git merge-file -p <appli> <base git show> <atelier>` fichier par fichier, pytest dans `outils/studio`, serveur d'essai sur un port libre (4133), capture, commit.
- Portail VertIA saturé par le lot de DESIGN (réponses intermittentes) ; `studio_jeux` sera déclarée après ce lot (décision de l'utilisateur chez VertIA).

## Quotas au relevé de 18:04
Claude 5 h 45 %, semaine 93 %, Fable 94 % (seuil d'arrêt convenu), niveau RESERVE ; Codex 5 %/43 % ; opencode 0 %.

## Travaux en vol
- Tranche 29 (onglet de mise en page) : plan `CODEUR/atelier_editeur_ui/studio/LIVRAISON_tranche29.md` ; session « SONNET tranche 29 » (Sonnet) code le lot 1 dans l'atelier ; lots 2-4 à suivre ; 5 points ouverts (section 10 du plan). Le pilote intègre.
- Tranche 27 (onglet Prompts) : opencode lancé à 17:31 (brief `CODEUR/brief_tranche27_prompts.md`, atelier `CODEUR/atelier_prompts`), rapport attendu dans `_codex/runs/*_oc_*prompts*`.
- Orchestrateur plus « gaming » : DESIGN + opencode dans `DESIGN/appli_studio/atelier_monde/studio` ; cadrage d'arrivée intouchable ; avant/après à montrer avant intégration.
- Mascotte : DESIGN, tour 3 opencode.
- Assets Codex (Anim3D) : Kaboom et Munitions livrés ; CoupFatal, PointsDoubles, RoncierMures en file dans la même tâche (briefs `_docs/brief_codex_asset_*.md`).
- Correctif Titrage (titrage.js, style.css) : fait, non commité, signalé au pilote ; redémarrage de l'appli demandé au pilote à 18:07.
- Musique du clip : file du portail VertIA, id 87965068caa649a9940041259b82330f ; à monter dans `outils/promo/assets/musique_rock.*`.
- Maintenance : passe suivante vers 19:45 ; lots B, C, D refusés jusqu'au 2026-12-24 ; avis attendu sur `opencode.json`.

## En attente de l'utilisateur
- Arbitrage boost / seuil Fable ; « oui » direct au pilote pour sa tranche 25 ; logo SereniaTech ; partie à la manette pour Nuit Cendrée ; plan d'implémentation des animations ; 5 points ouverts de la tranche 29 ; demandes visuelles rapportées par DESIGN.

## Non commité (créé par cette session)
Briefs `CODEUR/brief_*`, `_docs/brief_codex_asset_*`, `_docs/briefs_ia_cloud.md`, `_docs/agents_permanents.json`, `run_agents.py`, `_contexte/on_start.md`, `.claude/commands/prompt_overlay.md`, `.claude/commands/agent_studio.md`, `outils/bureau/overlays.py`, `outils/bureau/annonce.py`, `_docs/moodboard_animations/`.
