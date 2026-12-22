# Signals — codeur   (MAJ 2026-12-22)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Démarrer la première session de travail avec /start codeur
  - fait quand: `/start codeur` exécuté depuis une session ouverte sur la racine du projet.
  - réf: `_contexte/contexte.md`.
- [P1|ouvert] [à transférer vers studio_jeux] Après la démo du 23/12 (17 h) : installer les 300 accessoires et les 12 FX au clic (achat avec des points)
  - fait quand: accessoires portables et FX achetables dans Réglages > Robot, tests du robot verts.
  - réf: `CODEUR/atelier_accessoires2/`, `CODEUR/atelier_fx/` (ateliers ignorés par git : seule copie sur le disque).
- [P1|ouvert] [à transférer vers studio_jeux] Commiter le travail du robot avec le reste de `outils/studio` (mascotte.js/css fusionnés avec d'autres agents)
  - fait quand: les fichiers cités sont dans un commit, suite complète passée.
  - réf: `outils/studio/web/` (mascotte.js, mascotte.css, robot.js, mascottes.js, mascottes.css, accessoires.js), `outils/studio/tests/test_robot_*.py`.
- [P2|ouvert] [à transférer vers studio_jeux] Demander à l'utilisateur s'il garde les points des tâches déjà faites (89 au 22/12, soit 890 points)
  - fait quand: réponse de l'utilisateur, solde corrigé si besoin.
  - réf: Réglages > Robot > Points et prix.
- [P2|ouvert] [à transférer vers studio_jeux] Contrôles manuels du robot à inscrire dans `tests_manuels.md`
  - fait quand: marche sur les cartes, menu (Chat, Pause, Masquer), achat et port dans la boutique, animations des 5 skins validés à l'écran.
  - réf: `outils/studio/web/robot.js`, `outils/studio/web/mascotte.js`.

## Dernière session (2026-12-22)
# Session du 2026-12-22
## Décisions prises
- Gains par points : tâche terminée 10, skin 100, accessoire 30, animation 20 (« points à dépenser » choisi par l'utilisateur).
- 5 skins actifs (robot, chat roux, grenouille, méduse, dragon), 50 en réserve.
- Accessoires (300) et FX installés seulement après la démo du 23/12.
## Livrables
- outils/studio/web : marche, bulles en symboles, menu, 54 skins animés, 30 accessoires, boutique : en place, non commités.
- CODEUR/atelier_accessoires2 (300 accessoires) et atelier_fx (12 FX) : prêts, non installés.
## Hypothèses
- VALIDE : 20 tests du robot verts à la clôture.
- EN ATTENTE : essai par l'utilisateur de la boutique, de la réserve et des accessoires portés.
## Prochaine étape exacte
Après la démo : intégrer accessoires et FX ; prévenir Studio Jeux avant de toucher mascotte.js ou mascotte.css.
## Question bloquante
L'utilisateur garde-t-il les 890 points ?
