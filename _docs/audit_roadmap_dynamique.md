# Audit de la roadmap dynamique — 2026-12-17, 18:51

Lecture seule. Sources : `roadmap_dynamique.md` (141 lignes, « l. » = numéro de ligne), `_contexte/journal_session.md` (« j. », lignes 60 à 201), `_contexte/reprise_equipe.md` (18:28), l'archive, deux bilans du TESTEUR, `git log -25`.
« Constaté » = lu dans un fichier ou dans git. « Supposé » = déduction de ma part.

## Points de friction (du plus grave au moins grave)

1. **La roadmap ne dit plus où en est le projet.** Constaté : « En cours » (l. 77-84) contient 8 lignes, la plus récente datée de 16:25 ; elles décrivent les tranches 15, 16, 17, 19 et 22 comme en cours alors qu'elles sont commitées (3485f9c, 292af0a, c287a46, d36629f, 7402bb1). Le vrai travail en vol (tranche 29, 5 agents opencode relancés à 18:46, j. 197) n'y figure pas. La règle « une seule tâche En cours » (l. 9) n'est pas tenue.

2. **Le plan du 23 (E1 à E14) n'a pas bougé depuis 15:16.** Constaté : E1, E2, E3 (l. 90-92) sont encore « à faire » alors que les tranches 15 à 18 sont commitées et contrôlées (`TESTEUR/bilan_tranche16.md`, `bilan_tranche15_17_18_19_20_22.md`) ; E2 dit encore « brief à écrire ». E6 et la section « Secours » de E12 sont écrits en version 1 (j. 199) sans que le plan le dise. E11 parle des « tranches 8 à 18 » alors qu'on en est à 29. « Terminé » (l. 141) s'arrête aux tranches 9 à 14 ; l'archive s'arrête au 2026-12-16.

3. **Sept tranches décidées aujourd'hui n'existent que dans la Boîte d'entrée.** Constaté : les tranches 23 à 29 n'ont aucune ligne dans « À faire ». La tranche 25 (correctifs) n'apparaît nulle part dans la roadmap. Le défaut classé « Majeur » par le TESTEUR (bas du panneau Vitesses inaccessible, bilan 15-22) n'y est pas non plus. La tranche 29 (4 lots, lot 1 non intégré, j. 187-188) n'a ni critère de fin ni tests écrits dans la roadmap.

4. **Tu es attendu sur au moins 9 points que « En attente de moi » ne liste pas.** Constaté : cette section (l. 120-136) ne contient ni le logo SereniaTech (l. 50), ni les 5 points ouverts de la tranche 29 (l. 25), ni le plan des animations (l. 36), ni les 4 demandes de DESIGN (l. 27, 31, 46, 51) alors que la l. 136 dit « (aucune) », ni le redémarrage de l'appli à valider (j. 198), ni la partie à la manette de Nuit Cendrée (j. 141), ni la validation du déroulé et ses 3 « points à décider » (`_docs/presentation_2026-12-23.md`). À l'inverse elle mélange des sujets hors présentation (Duel, CoreDive 3D, veille GitHub).

5. **Le « oui » pour la tranche 25 tourne en rond.** Constaté : j. 138 note ton accord à 17:03 et une consigne déposée au pilote ; à 17:06, 18:07 et 18:12 le pilote dit encore attendre ton « oui » (j. 140, 177, 184). Supposé : l'accord relayé par une autre session ne lui suffit pas (règle l. 14), donc les correctifs sont bloqués depuis 1 h 45 sans que tu le saches.

6. **Le responsable de 9 tâches sur 14 est à l'arrêt.** Constaté : E1-E3 et E7-E12 sont attribuées à « P » (pilote) ; le pilote et toutes les sessions Sonnet sont en pause depuis 18:12 (j. 183-184), quotas à 18:26 : semaine 94 %, Fable 95 % (`reprise_equipe.md`). Aucune ligne ne dit qui reprend ces tâches ni quand.

7. **La Boîte d'entrée sert de journal et gonfle.** Constaté : 44 entrées sur 49 lignes (l. 17-65), soit un tiers du fichier, toutes du 17 ; la règle demande de les retirer « au plus vite » (l. 56-57). Au moins 12 portent déjà « fait », « appliqué » ou une tranche commitée (ex. l. 26, 29, 30, 32, 35, 44, 53). Le plafond de 150 lignes est respecté en apparence seulement : 12 lignes dépassent 300 caractères, le fichier pèse 20 Ko.

8. **Doublons et entrées périmées.** Constaté : « Messager » et « déclaration de Studio Jeux » figurent deux fois (l. 49 et l. 61-62) et sont faits (commit 740925b) mais restent « à trier » ; l'accélération jusqu'à 18:30 figure deux fois (l. 42, 63) alors qu'elle a été annulée à 17:05 (j. 139) ; l'arbitrage « boost » de la l. 22 a été rendu (l. 20) ; la l. 51 attend un accord pour 5 assets déjà produits (j. 196). La maintenance avait repéré ces doublons à 17:42 (j. 158), sa passe a été annulée par la pause.

9. **Trois rédacteurs, deux formats, aucun trieur.** Constaté : la session Studio Jeux écrit (l. 18-54, format avec heure), l'application écrit seule depuis le chat (l. 59-65, format « moi (chat…) · à trier »), le pilote devait trier (`_docs/brief_pilote_roadmap.md`, boucle 1) ; la ligne de format (l. 55) est au milieu de la liste. La règle « le pilote seul écrit la roadmap » (j. 150) n'est pas appliquée. Le TESTEUR a vu le fichier changer « sans auteur identifié » (`bilan_tranche16.md`).

10. **Heures peu fiables.** Constaté : le journal corrige deux fois ses propres heures (j. 123, 136) ; la demande de la tranche 28 est datée 17:55 (l. 32), son commit 17:42 ; la l. 26 dit 18:10 pour une commande créée à 17:57 (j. 167).

11. **Le « Cap » contient des faits dépassés.** Constaté : l. 74 annonce un quota à 84 % et une remise à zéro le 19, alors que la l. 41 dit que c'est toi qui déclenches 3 réinitialisations ; l. 84 dit « Codex réservé, aucune délégation sans son accord », contredit par les assets produits ensuite.

12. **Le périmètre grossit à l'inverse de la règle.** Constaté : la l. 73 dit « ce qui se voit en démonstration passe d'abord » ; le 17, six fonctions nouvelles ont été demandées, dont quatre onglets (Consoles, Titrage, Prompts, Mise en page, plus agents permanents et repère 5 h) et aucune n'a été rangée dans « Après l'événement ». Pendant ce temps E4 (clip muet), E5 (voix) et E7 (aucun lancement de jeu constaté) n'ont pas avancé dans la roadmap. Supposé : vendredi 18 doit absorber E4, E5, les tranches 25 et 29 et un redémarrage, avec un pilote en pause ; c'est trop pour un jour.

13. **Deux textes de règles se contredisent.** Constaté : `_docs/regles_roadmap_dynamique.md` dit que ces règles « ne sont appliquées nulle part » alors que `.claude/CLAUDE.md` contient la section « Roadmap dynamique ». Sans effet immédiat.

## Améliorations à faire (par priorité)

| # | Quoi changer | Où | Qui | Effort | Ton accord ? |
|---|---|---|---|---|---|
| 1 | Vider « En cours » et n'y laisser qu'une tâche réelle (aujourd'hui : intégrer la tranche 29) | `roadmap_dynamique.md`, l. 76-84 | Studio Jeux | 5 min | Non |
| 2 | Réécrire « En attente de moi » : les seuls points utiles au 23, en liste numérotée, un mot de réponse attendu par point (oui tranche 25, redémarrage, logo, 5 points tranche 29, demandes DESIGN, déroulé, manette) ; le reste descend dans « Après l'événement » | l. 120-136 | Studio Jeux, puis toi (5 min de lecture) | 10 min | Non pour l'écrire, oui pour répondre |
| 3 | Donner ton « oui » pour la tranche 25 directement dans la fenêtre du pilote | session du pilote | Toi | 1 min | — |
| 4 | Trier la Boîte d'entrée : une ligne « tranches 15 à 28 commitées » dans « Terminé », suppression des doublons et des entrées faites, le reste réparti ; cible : moins de 10 entrées | l. 17-65 et 138-141 | Studio Jeux (pilote en pause) | 20 min | Non |
| 5 | Remettre E1-E14 à jour : E1-E3 terminées ; ajouter correctifs (tranche 25 + défaut Vitesses), tranche 29, redémarrage de l'appli ; E11 étendue à 29 ; critère et tests sur chaque ligne ajoutée | l. 86-112 | Studio Jeux | 15 min | Non |
| 6 | Désigner qui tient les tâches « P » tant que le pilote est en pause, et quand il reprend | l. 87 | Toi décides, Studio Jeux écrit | 2 min | Oui |
| 7 | Geler le périmètre dès maintenant : choisir quels onglets nouveaux sont montrés le 23 ; toute nouvelle idée va dans « Après l'événement » sans tranche | « Cap », l. 73 | Toi décides | 5 min | Oui |
| 8 | Un seul rédacteur de la roadmap (celui qui est actif), les autres passent par lui ; tri à chaque commit et pas « entre deux tâches » ; une entrée faite est retirée, pas annotée | « Mode d'emploi », l. 6-15 | Studio Jeux | 5 min | Oui (texte de règle) |
| 9 | Faire écrire le chat de l'appli dans le même format que le reste, ou dans un fichier à part relu par le rédacteur | code de l'appli | opencode, intégré par Studio Jeux | 30 à 45 min | Oui ; à faire après le 23 si le temps manque |
| 10 | Corriger le « Cap » : quotas réels, règle des 3 réinitialisations, retrait de la l. 84 | l. 74, 84 | Studio Jeux | 3 min | Non |
| 11 | Ajouter une limite de longueur par ligne (par exemple 200 caractères) à côté du plafond de 150 lignes | « Mode d'emploi » | Studio Jeux | 2 min | Oui |
| 12 | Lire l'horloge avant chaque ligne datée (déjà décidé, j. 150) : l'appliquer aussi à la Boîte d'entrée | pratique | tous les rédacteurs | 0 min | Non |
| 13 | Mettre à jour ou archiver `_docs/regles_roadmap_dynamique.md` | `_docs/` | Studio Jeux | 5 min | Oui ; après le 23 |

Les lignes 1 à 6 tiennent en une heure environ et suffisent à rendre la roadmap de nouveau fiable ce soir.

## Ce que je n'ai pas pu vérifier

- L'état réel de l'appli, des agents et des quotas : je n'ai lancé aucun programme ; tout vient des fichiers et de git.
- Les lignes 1 à 59 du journal (seules les 9 premières vues) et les journaux des autres sessions (pilote, DESIGN, maintenance).
- Si la tranche 25 corrige bien le défaut « Majeur » du panneau Vitesses : `CODEUR/brief_tranche25.md` non lu.
- Si tu as déjà donné certains accords en direct (tranche 25, demandes de DESIGN) : seul le journal de Studio Jeux en parle.
- Si la musique du clip est montée : `outils/promo/assets/musique_rock.wav` existe (non suivi par git), aucun rendu avec son n'est noté.
- Si les jeux de E7 se lancent depuis l'appli : aucun lancement n'est noté dans ce que j'ai lu.
- La charge par jour : le jugement « trop pour vendredi » est une estimation, aucune durée n'est écrite dans la roadmap.
- La roadmap a été modifiée à 18:51 pendant l'audit ; les numéros de ligne valent pour la version de 141 lignes lue à ce moment.
