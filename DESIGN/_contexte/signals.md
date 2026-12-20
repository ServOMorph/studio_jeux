# Signals — design   (MAJ 2026-12-20)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|attente Studio Jeux|source=design] Décider l'intégration de la mascotte qui marche (2 fichiers, 2 lignes dans index.html)
  - fait quand: Studio Jeux a intégré ou refusé `mascotte_marche.js/.css` ; captures de contrôle après intégration.
  - réf: `appli_studio/integration_mascotte_marche.md`.

- [P2|attente Studio Jeux|source=design] Emplacement pour les icônes Manette, Vidéos, Orchestrateur (seul Réglages intégré)
  - fait quand: les sous-onglets ont un emplacement d'icône et les 3 icônes sont copiées, ou abandon décidé.
  - réf: `appli_studio/icones/`, `appli_studio/capture_icones_avant_apres.png`.

- [P2|à contrôler|source=design] Voir à l'écran l'onglet Versions adapté par opencode (non commité, non vu par DESIGN)
  - fait quand: capture réelle de l'onglet comparée à `atelier_versions/capture_multi.png`, sans défilement.
  - réf: `appli_studio/atelier_versions/maquette_versions.html`, `outils/studio/web/atelier.js`.

- [P2|ouvert] Héros CoreDive V2 (anthracite et or, GLB animé) : verdict de l'utilisateur puis message à Studio Jeux pour intégration ; régénérer `assets_versions.json` (`python DESIGN/appli_studio/versions_assets.py`)
  - fait quand: héros accepté ou retouché, `assets_versions.json` à jour avec armes, héros et V2.
  - réf: `D:\ServOMorph\Anim3D\productions\20261218-145221-HerosCoreDiveV2`, `appli_studio/versions_assets.py`.

- [P1|attente utilisateur|source=studio_jeux] Valider ou corriger les 10 décisions de game design du duel prises en l'absence de l'utilisateur
  - fait quand: chaque décision de la section « Décisions prises par la session, à valider » est confirmée ou corrigée dans le document.
  - réf: `mvp_duel/gdd.md`, `mvp_duel/cadrage.md`.

- [P1|attente utilisateur|source=studio_jeux] Valider ou corriger les 13 choix de design de CoreDive 3D pris par la session
  - fait quand: chaque point de la section « À valider » est confirmé ou corrigé dans le document.
  - réf: `coredive_3d/gdd.md`, `coredive_3d/cadrage.md`.

## Dernière session (2026-12-20)
# Session du 2026-12-17 au 2026-12-20

## Décisions prises
- Pilotage par Studio Jeux (orchestrateur) ; rien d'intégré dans l'appli par DESIGN ; génération Codex uniquement via lancer-codex.js (niveau NORMAL contrôlé avant).
- Seule l'icône Réglages intégrée (par Studio Jeux) ; maquette Versions validée par l'utilisateur, adaptée par opencode.

## Livrables produits ou modifiés
- `appli_studio/` : sous_onglets.css, entete_uniforme.*, mascotte_marche.*, integration_mascotte_marche.md, icones/ (4 icônes), atelier_versions/ (maquette sans défilement), assets_versions.json, captures.
- `coredive_3d/` : ref/ (charte HUB, biomes, planche héros), atelier_spawn/ (copie d'atelier, gabarits.gd à jour, tests 1243 OK, non commitée : 170 Mo).
- Anim3D/productions (hors zone) : 7 armes, héros V1 et V2, retouche établi.

## Hypothèses validées / invalidées
- VALIDE : mascotte marche sur Jeux, Tests, Consoles (injection, sans erreur).
- EN ATTENTE : héros V2 non testé en jeu ; armes GLB non testées en jeu.

## Prochaine étape exacte
Attendre les décisions de Studio Jeux (mascotte, icônes) et le verdict héros V2, puis `versions_assets.py`.

## Question bloquante pour la session suivante
Aucune
