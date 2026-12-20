# Présentation de C-Studio à Nino — mercredi 23 décembre 2026

Durée visée : 12 minutes de démonstration, puis il prend la manette. Version 1 du 17/12, à répéter le dimanche 20 (E9) et à figer le lundi 21 à 20 h.

## L'idée à faire passer

Un studio de jeux vidéo qui tient dans un PC : une équipe d'agents IA que l'on dirige à la voix, à la manette ou au clavier, et qui fabrique de vrais jeux. C'est son cadeau : le studio, et les jeux qui sont dedans.

Trois moments doivent marquer : le clip, un jeu lancé depuis le studio et joué à la manette, une demande passée en direct à un agent et dont on voit le résultat.

## Avant qu'il arrive (30 minutes avant)

1. Redémarrer le PC, ne lancer que le nécessaire : C-Studio (`python run_studio.py`), le Tableau de bord, la session « Studio Jeux » et le pilote.
2. `python TESTEUR/prevol_jeux.py` : les quatre jeux montrés doivent être « prêts ».
3. `python TESTEUR/parcours_auto.py` : aucun accroc bloquant.
4. Manette branchée et reconnue (onglet Manette), son du PC réglé, clip chargé dans l'onglet Vidéos.
5. Écran principal : C-Studio en plein écran, onglet Jeux. Écran 3 : libre, les jeux s'y ouvrent.
6. Fermer tout ce qui peut afficher une notification personnelle.
7. Demander à la session « Studio Jeux » d'écouter le chat (`python outils/studio/chat_session.py attendre`) : sans elle, le bouton « Demander à la session » reste grisé et l'étape de la demande en direct tombe (bilan E9, accroc 2).
8. Carte graphique libre : aucun détenteur chez VertIA (`creation_llm` arrêté ou verrou rendu), sinon « Lancer » attend à l'étape 1 ou 2 (bilan E9, accroc 4).

## Déroulé

| Temps | Ce que tu montres | Ce que tu dis (une phrase) | Où |
|---|---|---|---|
| 0:00 – 1:00 | Le clip promo, plein écran, son fort | « Regarde ça. » Rien d'autre. | Onglet Vidéos |
| 1:00 – 2:30 | La page des jeux : les cartes, les captures, les boutons Lancer et Tester | « Tout ça, ce sont des jeux fabriqués ici. Et le studio est à toi. » | Onglet Jeux |
| 2:30 – 5:30 | Nuit Cendrée lancé depuis sa carte, une vague jouée à la manette. Il joue, pas toi. | « Zombies, vagues, bonus : dis-moi ce que tu changerais. » Noter sa réponse pour la suite. | Bouton Lancer, écran 3 |
| 5:30 – 7:00 | Le monde des agents : toute l'équipe visible, qui travaille sur quoi, les liens entre agents | « Voilà l'équipe : un pilote, un designer, un codeur, un testeur, un chercheur. Ce sont des IA, et tu les diriges. » | Onglet Orchestrateur |
| 7:00 – 9:30 | La demande en direct : reprendre ce qu'il a dit après Nuit Cendrée, le dicter ou l'écrire dans le chat, bouton Urgent. On voit la demande arriver, l'agent la prendre, l'annonce s'afficher en haut de l'écran. | « Tu viens de donner un ordre à ton studio. » | Chat, à droite |
| 9:30 – 10:30 | Un asset 3D du jeu (un bonus de Nuit Cendrée) et les polices de titre à valider ou refuser | « Les objets et les titres aussi sont fabriqués ici, et c'est toi qui valides. » | Onglets Assets et Titrage |
| 10:30 – 11:30 | CoreDive 3D lancé depuis sa carte, trente secondes | « Celui-là a été fait pour toi. » | Onglet Jeux, écran 3 |
| 11:30 – 12:00 | Retour sur l'Orchestrateur, manette posée devant lui | « À toi. Qu'est-ce qu'on fabrique ? » | — |

Ensuite, temps libre : Ponganoid, Jeu pour Nino (2D), l'onglet Consoles s'il veut parler de la PS3, l'onglet Mise en page pour déplacer les éléments de l'interface, l'onglet Prompts.

## Ce qui parle à un développeur Roblox joueur d'Elden Ring, Valheim et Project Zomboid

- Il sait ce que coûte un jeu : montrer que les agents écrivent du vrai code (Godot, Python), avec des tests, des commits et une revue, pas un générateur magique.
- Nuit Cendrée est le pont évident avec Project Zomboid ; lui demander ce qui manque est la meilleure accroche.
- Ne pas expliquer l'architecture avant qu'il la demande. S'il la demande : une session qui pilote, des agents par métier, des briefs écrits, des ateliers isolés, une intégration contrôlée.

## Secours

| Si ça tombe | Ce que tu fais |
|---|---|
| Le clip ne se lit pas dans l'appli | Ouvrir le fichier MP4 directement (`outils/promo/sortie/`), ou commencer par la page des jeux. |
| Le clip est sans son | Vérifier que le clip lu est `c-studio_promo_v1_musique.mp4` (le plus récent, en haut de la liste) et non le brouillon muet. |
| « Demander à la session » est grisé | La session n'écoute pas : le lui demander à l'écrit dans sa fenêtre, ou passer à la demande préparée. |
| « Lancer » reste bloqué sur la carte graphique | « Lancer sans attendre » dans le panneau de préparation. |
| Un jeu ne se lance pas depuis sa carte | Passer au suivant sans commenter ; ordre de repli : Nuit Cendrée, CoreDive 3D, Ponganoid, Jeu pour Nino (2D). Lancement manuel possible depuis le dossier du jeu. |
| La manette n'est pas reconnue | Clavier et souris ; la manette n'est indispensable pour aucune étape. |
| La voix (dictée ou lecture) ne répond pas | Écrire la demande dans le chat : l'étape garde tout son effet. |
| L'agent ne répond pas à la demande en direct (quota, session fermée) | Montrer la demande enregistrée dans l'Orchestrateur et une demande déjà traitée, préparée la veille. |
| VertIA ou la carte graphique est occupée | Ne lancer aucune génération en direct : montrer des images et des assets déjà produits. |
| L'appli ne répond plus | La relancer (`python run_studio.py`, dix secondes) pendant qu'il joue à un jeu lancé à la main. |
| Plus de quota Claude | La démonstration des jeux, du monde des agents et des assets ne dépend d'aucun quota ; seule la demande en direct tombe : utiliser la demande préparée. |

## À préparer d'ici le 21 (ce que ce déroulé suppose)

- Clip final avec musique (E13) ; depuis le 20/12, `c-studio_promo_v1_musique.mp4` (brouillon de 25 s + `musique_rock.wav`, fondu de fin) est dans l'onglet Vidéos, jamais écouté par un humain.
- Une demande « déjà traitée » à montrer en secours, avec son résultat visible.
- Les quatre jeux lancés une fois depuis l'appli sur l'écran 3 (E7), constaté.
- Un bonus de Nuit Cendrée visible dans l'onglet Assets.
- Répétition complète chronométrée (E9) : ce tableau est une proposition, les durées n'ont pas été mesurées.

## Points à décider par toi

- Qui joue pendant Nuit Cendrée : lui seul, ou à deux en écran partagé si le mode est prêt.
- Dictée à la voix ou demande écrite pour le moment « en direct ».
- Montrer ou non l'onglet Mise en page pendant la démonstration, ou le garder pour le temps libre.
