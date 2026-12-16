# Duel de la Clairière — game design du MVP

Source des règles demandées : `cadrage.md`. Valeurs chiffrées : `jeux/duel_clairiere/scripts/regles.gd`
(seule référence ; ce document les recopie au 2026-12-16).

## Principe
Duel à 2 joueurs distants, vue à la troisième personne, dans une clairière en forêt. Chaque joueur
a 100 points de vie. Le premier à gagner 2 manches remporte le duel.

## Demandé par l'utilisateur et implémenté
| Règle | Implémentation |
|---|---|
| Tuer l'adversaire, points de vie | 100 PV ; manche perdue à 0 |
| 2 manches gagnées | `MANCHES_POUR_GAGNER = 2` |
| Mêlée et attaque à distance | poings (clic gauche), arc (clic droit maintenu puis relâché) |
| Taper un arbre augmente les dégâts des mains | +0,5 par coup, de 8 à 20 |
| Chaque coup sur un arbre baisse l'endurance et la course | -10 d'endurance, -2 % de vitesse de course (plancher 75 %) |
| Lapins tirés à l'arc, ou flèche sur l'adversaire : l'arc fait plus de dégâts | +1 par lapin, +0,5 par flèche au but, de 10 à 25 |
| Plus on court, plus on gagne de l'endurance | +1 d'endurance maximale tous les 12 m courus, de 100 à 200 |
| Sauts, parades, esquives | saut (Espace), parade (Ctrl maintenu), roulade (touche A en AZERTY) |
| Jauge remplie par chaque coup porté, ulti différent par personnage | +12,5 par coup (8 coups), touche E |
| Choix du personnage au démarrage, 5 personnages | salon : un personnage par joueur, pas de doublon |
| Arène : clairière dans la forêt | disque de 26 m de rayon, 9 arbres frappables, lisière, 5 lapins |

## Personnages et ultis
| Personnage | Rôle | Ulti | Effet |
|---|---|---|---|
| Erika | Archère | Pluie de flèches | 7 flèches en éventail, 60 % des dégâts d'arc chacune |
| Paladin | Chevalier | Jugement | coup en arc de 3,6 m, 35 dégâts, repousse |
| Maria | Guerrière | Tourbillon | 3 coups de 12 dégâts autour d'elle (3 m) |
| Warrok | Brute | Rugissement | 15 dégâts à 6 m, repousse et étourdit 1,5 s, imparable |
| Akai | Combattant agile | Coup volant | ruée de 8 m, 30 dégâts au contact |

## Décisions prises par la session, à valider
L'utilisateur était absent : les 5 questions de l'étape 3 n'ont pas été posées.
1. Courir augmente l'endurance **maximale** (et non l'endurance courante). L'endurance courante
   se régénère de 18 par seconde après 1 s sans dépense.
2. La perte de vitesse de course due aux arbres est définitive pour le match.
3. Les progrès (mains, arc, endurance maximale, course, jauge) sont conservés d'une manche à l'autre.
4. Les 5 ultis et tous les chiffres ci-dessus.
5. Deux joueurs ne peuvent pas prendre le même personnage.
6. Parade : 75 % des dégâts absorbés, payés en endurance ; sans endurance, la garde est brisée.
7. Esquive : 0,45 s d'invulnérabilité pour 22 d'endurance.
8. Un coup d'ulti ne remplit pas la jauge.
9. Commandes : ZQSD, Maj courir, Espace sauter, clic gauche poing, clic droit arc, Ctrl parade,
   A esquive, E ulti, Échap libère la souris.
10. Nom de travail « Duel de la Clairière ».

## Réseau
Un joueur héberge, l'autre rejoint par adresse IP (ZeroTier), port UDP 24555. Chaque machine
simule son propre personnage et décide des dégâts qu'il reçoit (parade et esquive toujours justes
pour le défenseur). L'hôte arbitre les manches, le score et les lapins. Ce modèle repose sur la
confiance entre deux amis : il n'offre aucune protection contre la triche.

## Écarts avec la demande
- Godot à la place d'Unreal (validé).
- Décor et lapins en formes simples générées par le code : aucun asset de store ni d'Anim3D.
- Pas de son ni de musique.
- Les personnages frappent à mains nues et tirent sans arc visible en main.
