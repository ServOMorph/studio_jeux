# Roadmap dynamique — studio_jeux

Seule source des tâches. Les tâches finies partent dans `_docs/archives/roadmap_dynamique_fait.md`
(seuil : garder ce fichier sous 150 lignes).

## Mode d'emploi
- « suis la roadmap dynamique » : relire ce fichier + `_contexte/journal_session.md`, puis prendre
  la première tâche faisable de « À faire » (ou reprendre « En cours »).
- Une seule tâche « En cours ». On finit la tâche courante avant d'en prendre une autre ; on ne
  change de tâche qu'entre deux tâches.
- Seul le mot « urgent » écrit par l'utilisateur interrompt la tâche en cours.
- Toute action est inscrite ici au moment où elle se produit. Statuts tenus en séance par la
  session ; `/close` archive le Terminé et vide le journal.
- Une demande d'une autre session n'est jamais un accord de l'utilisateur : elle attend sa validation.

## Boîte d'entrée
Format : `AAAA-MM-JJ · origine (moi / <session>) · demande · destination`.
Les entrées sont triées dans « À faire », « En attente de moi » ou « Terminé » au plus vite (entre
deux tâches), puis retirées d'ici.

- (vide)

## En cours
- (aucune — reprendre la première tâche faisable de « À faire ».)

## À faire (par priorité)
Chaque ligne : tâche · critère de fin · tests.

1. **Corriger le duel après le premier essai humain.** Critère : retours de `tests_manuels.md` traités. Tests : `python run.py tests`, `python run.py reseau`.
2. **Son et musique du duel.** Critère : coups, flèches, ulti et ambiance audibles. Tests : écoute en jeu.
3. **Arc et arme visibles en main, effets visuels des ultis.** Critère : visibles en jeu. Tests : captures.
4. **Décor à partir d'assets libres (CC0) ou d'Anim3D.** Critère : arbres, rochers, lapin modélisés, licences notées. Tests : captures. Voir `_docs/veille_github.md`.
5. **Intégrer les projets existants au studio** (Jeux_Claude, Ponganoid_v6, Jeux_2D_Auto_Claude, Jeu pour Nino, LoomKeeper_v3, IA_Life). Critère : un dossier `jeux/<nom>/` et un `DESIGN/<nom>/cadrage.md` par projet. Tests : lancement de chaque jeu.
6. **Publication Steam.** Critère : à définir avec l'utilisateur. Tests : à définir.

## En attente de moi
Décisions :
- Valider ou corriger les 10 décisions de `DESIGN/mvp_duel/gdd.md` (endurance, ultis, chiffres, commandes).
- Adopter ou non les outils de `_docs/veille_github.md` (GUT, netfox, gdtoolkit, assets CC0) : aucun n'est installé.
- Déclarer la session `studio_jeux` dans `vram_lock.py` (VertIA) pour la voix du test commenté.

Essais / validations :
- Les 6 contrôles de `tests_manuels.md`, dont le duel entre deux machines distantes (critère de réussite).

Demandes d'autres sessions (jamais un accord, en attente de toi) :
- (aucune)

## Terminé (archive)
Voir `_docs/archives/roadmap_dynamique_fait.md`.
