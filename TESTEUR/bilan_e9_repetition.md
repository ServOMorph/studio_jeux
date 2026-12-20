# E9 : répétition du déroulé (pilote, 2026-12-19 18h25)

Instance d'essai 4199 (TESTEUR/serveur_isole.py, données isolées), jamais le 4100. Fermée en fin d'essai.

## Contrôles faits
- Pré-vol des jeux (prevol_jeux.py) : Nuit Cendrée, Nino 2D, CoreDive 3D, Ponganoid, Jeux_2D_Auto, PixelArt « prêt » ; IA_Life et LoomKeeper « non lançable (voulu) ».
- Parcours automatique, 32 onglets : 1920x1080 et 1280x720, 0 bloquant, 0 gênant, 0 mineur (rapports TESTEUR/parcours/20261219_181558 et 20261219_181714).
- Captures relues : Vidéos, Orchestrateur (monde des agents lisible, 12 agents).
- Lancement réel de Ponganoid depuis l'instance 4199, fenêtre suivie.

## Accrocs
Bloquants pour le déroulé :
1. Étape 1 (clip, « son fort ») : le seul clip est `c-studio_promo_brouillon_muet.mp4`, 25 s, muet, du 17/12. `musique_rock.wav` existe (11,5 Mo) mais n'est pas montée dans le clip. À faire par Studio Jeux (E13).
2. Étape 7 (demande en direct) : le chat affiche « La session Claude Code n'écoute pas » et « Demander à la session » est grisé tant qu'aucune session n'exécute `chat_session.py attendre`. Prévoir une session à l'écoute avant la démonstration.

Gênants :
3. Étape 3 (« Lancer » sur l'écran 3) : la fonction existante `preparation.placer_le_jeu` mettait la fenêtre sur l'écran PRINCIPAL. Corrigé : `ecran_jeux()` vise l'écran dont le coin gauche est à x=1920, sinon le principal ; constaté sur Ponganoid (fenêtre à x=1920). Non commité. Non essayé : Nuit Cendrée, CoreDive, Nino 2D (Godot, plein écran exclusif possible).
4. CoreDive 3D : « Lancer » réserve la carte graphique (commit e384e4c) ; `creation_llm` (VertIA) arrêté depuis 19:25 le 17/12 avec verrou GPU tenu : à régler avant la démonstration.

Mineurs / non contrôlés :
5. Non répétés : manette réelle, voix, son du clip, boutons Valider/Invalider du Titrage, Urgent bout en bout (session à l'écoute), lancement réel de Nuit Cendrée et CoreDive sur l'écran 3.
6. Le serveur 4100 tourne avec l'ancien code : le correctif du point 3 n'y est actif qu'après redémarrage (bandeau obligatoire).

## Note sur E10
Le module `placement.py` livré par opencode ne fonctionnait pas dans l'appli (le crochet existant de `preparation.py` replaçait la fenêtre sur l'écran principal). Il a été retiré, remplacé par le correctif du point 3 (preparation.py + tests/test_ecran_jeux.py, 391 tests passent).
