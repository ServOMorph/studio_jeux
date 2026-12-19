---
type: guide
description: Animations de C-Studio : moteur Fx, interrupteur Complètes, Discrètes, Aucune, états fixes, boucles, moments spectaculaires et limites du plan
tags: appli-studio, animations, interface
maj: 2026-12-19
---

# Animations de C-Studio

Décrit le moteur `outils/studio/web/animations.js`, la section `/* ===== ANIMATIONS C-STUDIO ===== */` de `outils/studio/web/style.css`, son chargement dans `outils/studio/web/index.html` et le plan `_docs/plan_animations_cstudio.md`.

Le moteur public est `window.Fx`. Le script est chargé de façon synchrone dans `<head>`, après la feuille de style et avant les autres scripts, sans bibliothèque ni étape de build. Le plan répartit le travail en lots 0 à 6 ; le fichier présent couvre les lots 0 à 5 et laisse le lot 6 vide.

## Interrupteur et modes

Trois modes sont portés par l'attribut `data-anim` de `<html>` :

| Mode | Valeur | Ce qui reste |
|---|---|---|
| Complètes | `full` | Tout, y compris les boucles et les moments spectaculaires. |
| Discrètes | `subtle` | Transitions courtes et états fixes ; boucles et moments spectaculaires retirés. |
| Aucune | `none` | Aucune animation ni transition ; les états fixes restent lisibles. |

- Le choix est enregistré dans `localStorage`, clé `cstudio.animations`.
- Sans valeur enregistrée, le mode suit `prefers-reduced-motion: reduce` : `none` si le système demande moins de mouvement, `full` sinon. Un changement système est suivi tant qu'aucun choix n'est enregistré ; un événement `storage` applique le choix dans les autres onglets.
- L'interrupteur « Animations : Complètes / Discrètes / Aucune » est placé par `Fx.mountSwitch` dans `.top` (en bas à droite de l'en-tête). Ce sont trois vrais boutons avec `aria-pressed` ; le focus ne quitte pas le bouton cliqué.
- Changer de mode s'applique tout de suite. Passer hors de `full` appelle `Fx.skipSpec`, ce qui vide la file et interrompt le moment en cours.
- En CSS, `html[data-anim="none"] *` coupe `animation` et `transition` sur tous les éléments et pseudo-éléments. Un filet de sécurité coupe aussi ces propriétés sous `prefers-reduced-motion: reduce` si le JS n'a pas posé `data-anim`.
- Les transitions courtes et les états fixes sont autorisés hors `none` ; les boucles et les effets spectaculaires sont réservés à `html[data-anim="full"]`.

## États fixes et effets ponctuels

- Un état durable (actif, travaille, attend, nouveau, erreur) est porté par un attribut `data-*` ou une classe, jamais par une animation. Les animations ponctuelles ajoutent une classe `fx-…-go` pendant une durée donnée via `Fx.play`.
- Le calque décoratif `.fx-layer` (`aria-hidden`, `pointer-events: none`) contient halo, éclat, anneau et point. Il est créé par `Fx.layer` ; le code d'animation n'ajoute ni `.focus()`, ni `tabindex`, ni `preventDefault`.
- `Fx.scan` ajoute les classes de rôle définies dans `ROLES` et pose les calques. Un `MutationObserver` sur `body` scanne les nœuds ajoutés, sauf `data-fx-ignore` et descendants de `.fx-layer`.
- Sélecteurs actuels de `ROLES` : `app` `.app`, `logo` `[data-ui="logo"]`, `panel` `.side, #content, #chat`, `navIcon` `.side button[data-groupe]`, `btn` `.action, .launch`, `sendBtn` `#chat-envoyer`, `card` `.cards > .card`, `details` `.arbre details`, `statusDot` `.monde-point`, `stepSeg` `.consoles-pas`. `foldArrow`, `badge` et `agentCard` valent `null` et sont ignorés par le scan.
- Le triangle des sections pliables est stylé par `.pli:not(.pli-suite)::before` (voir `plier.js`), pas par le rôle `foldArrow`.
- Fonctions ponctuelles : `Fx.tab` (fondu glissé 160 ms et icône active), `Fx.fold` et `Fx.foldAll` (dépliage seul ; repli immédiat ; sections `<details>` après action utilisateur, 12 sections au plus), `Fx.check`, `Fx.ok`, `Fx.error` / `Fx.clearError`, `Fx.message`, `Fx.pop` / `Fx.badge`, `Fx.attention`, `Fx.step`, `Fx.pill`, `Fx.busy` (spinner coupé après 30 s), `Fx.seen` / `Fx.newItem`, `Fx.agentState`, `Fx.emberOut`, `Fx.trace`, `Fx.intro`.
- `Fx.agentState` enregistre les changements d'état et déclenche les hooks : éclat au démarrage du travail, extinction de la braise à la fin ou au passage en attente, coche à la fin, jalons importants via `Fx.milestone`.

## Boucles et moments spectaculaires

- Une boucle ne tourne que sur un élément portant `fx-live`, posé par `Fx.watchLoop` grâce à `IntersectionObserver` quand l'élément est visible. Seize boucles tournent au plus. Quand l'onglet du navigateur est masqué, `visibilitychange` pose `data-fx-hidden` et le CSS met `animation-play-state: paused`.
- Boucles présentes dans le CSS : point de statut et point d'icône d'agent en travail (pulsation 2 s), braise d'une carte `.fx-agent-card` en travail (3,5 s ; rôle `agentCard` sans sélecteur actuellement).
- `Fx.spec(id, run, opts)` sérialise les moments spectaculaires dans une file. Un moment est bloqué hors mode `full` sauf `anyMode`, et pendant le délai de rejeu `opts.cooldown` (60 s par défaut, par identifiant). Un garde-fou `opts.max` (12 s par défaut) annule le moment ; `opts.fallback` applique l'état fixe si le moment n'est pas joué.
- Une touche ou un clic survenu plus de 300 ms après le début, ou un appui de manette, annule le moment spectaculaire (`Fx.skipSpec`), sans bloquer l'entrée.
- Seul moment spectaculaire défini ici : `Fx.intro` (lot 5), une fois par session (`sessionStorage`, clé `cstudio.intro.done`). En mode `full`, il pose un rideau avant affichage, anime le logo, trace les cadres et fait monter les panneaux pendant 2,5 s ; en mode `subtle`, il ne joue qu'un fondu de l'application de 160 ms. Il est consommé dans tous les modes.
- `Fx.badge(el, { discover: true, id })` ajoute `data-discover` et un éclat ; `Fx.badgeSeen` retire la marque. `Fx.milestone(card)` produit halo et 14 étincelles pendant 2 s, avec repli sur extinction et coche.
- Contrôle en console : `Fx.debug.watch(ms)` relève débordement, changements de focus et images lentes ; `Fx.debug.running()` compte les animations en cours. `Fx.debug.running()` doit rendre 0 en mode `aucune`.

## Limites et écarts avec le plan

- Le lot 6 est vide dans `animations.js` : les éléments prévus par le plan (bandeau de titre tracé T3, liseré rouge brique du message urgent M5, liens A3, lancement de jeu D1, démo de l'Orchestrateur D2) ne sont pas codés. `Fx.message` pose seulement `data-urgent` et garde le glissement, avec une durée de 400 ms si le message est urgent.
- `Fx.tab` appelle `Fx.brush(banner)` seulement si cette fonction existe ; elle n'est pas définie ici.
- Les rôles sans sélecteur (`foldArrow`, `badge`, `agentCard`) sont ignorés silencieusement ; les pastilles du chat animent directement `fx-badge-go`.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/web/animations.js`, `outils/studio/web/style.css`, `outils/studio/web/index.html`, `outils/studio/web/app.js`, `outils/studio/web/plier.js`, `outils/studio/web/chat.js`, `outils/studio/web/monde.js`, `outils/studio/web/ecrans.js`, `outils/studio/web/consoles.js`, `_docs/plan_animations_cstudio.md`, `tests_manuels.md`.
