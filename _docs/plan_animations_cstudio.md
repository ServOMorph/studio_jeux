# C-Studio — Plan d'implémentation des animations

> Document autonome destiné à un agent de code. Il dit **quoi** construire, **dans quel ordre** et **comment vérifier**. Il ne suppose aucune connaissance de la conversation qui l'a produit ni des captures d'écran : tout ce qu'il faut savoir de l'application est dans la section 1.

---

## 0. Consignes à l'agent de code (à lire en premier)

### 0.1 Contraintes absolues (valables pour chaque ligne écrite)

1. **Aucun défilement de page.** Une animation ne crée jamais de débordement de la fenêtre. Tout tient à l'écran ; les sections se plient et se déplient.
2. **Clavier et manette intacts.** Dans tout le code d'animation : jamais de `.focus()` ni `.blur()`, jamais d'ajout ou de retrait de `tabindex`, jamais de `preventDefault()` ni `stopPropagation()`, jamais de délai ajouté à une action pour « laisser jouer » une animation. Tout élément purement décoratif est `aria-hidden="true"` et `pointer-events: none`.
3. **CSS d'abord**, et `transform` / `opacity` en priorité. Les rares exceptions (`clip-path`, `stroke-dashoffset`, ombre portée de survol) sont listées en section 6 et à mesurer.
4. **Aucune bibliothèque, aucun accès réseau, aucune étape de build.** HTML, CSS et JavaScript simples (ES5 / ES2015 ; ni module ni `import`).
5. **Rien ne tourne en boucle sans raison.** Toute boucle s'arrête quand l'onglet du navigateur est masqué ou quand l'élément est hors de l'écran, et 16 boucles au plus tournent en même temps.
6. **Trois modes** (« complètes », « discrètes », « aucune ») + respect de `prefers-reduced-motion`. Voir 3.3.
7. **Une animation porte une information** (ce qui change, ce qui est nouveau, ce qui travaille, ce qui attend) ou donne du caractère à un moment fort. Pas d'effet gratuit : n'ajoute rien qui ne soit pas dans le tableau de la section 2.
8. **Additif uniquement.** Ne modifie pas le comportement fonctionnel existant. Si un rôle n'a pas de sélecteur renseigné, il est ignoré silencieusement (aucune erreur dans la console).

### 0.2 Convention « À RENSEIGNER »

Tout ce que le propriétaire doit fournir est écrit `⟦À RENSEIGNER : description⟧`. **N'invente ni nom de fichier ni sélecteur.** Les éléments de l'interface sont désignés par un **rôle** (ex. `navIcon` = « chaque icône de la barre latérale gauche ») ; le propriétaire associe chaque rôle à un vrai sélecteur CSS à un seul endroit (3.7). Les classes ajoutées par le code d'animation sont toutes préfixées `fx-`.

### 0.3 Règles d'écriture du code d'animation

- **L'état final est l'état normal de l'élément.** Les `@keyframes` décrivent surtout le *départ* (`from`) ; l'élément revient ensuite à son CSS normal. Raison : en mode « aucune », on supprime l'animation et l'élément doit déjà être dans son état correct. (Exceptions où `from` et `to` sont nécessaires : `clip-path`, `stroke-dashoffset`, `transform` avec plusieurs étapes.)
- **Les états durables** (travaille, nouveau, erreur, actif) sont portés par des attributs `data-*` ou des classes, **jamais** par une animation.
- **Les animations ponctuelles** sont lancées en ajoutant une classe `fx-…-go` pendant la durée voulue, via `Fx.play(el, classe, durée)`.
- Les `@keyframes` et variables sont définis une seule fois (3.2 et 3.4). Ne pas dupliquer de durées ou de courbes en dur.

### 0.4 Méthode

Réalise les lots dans l'ordre (section 4). **Un lot = coller son CSS et son JS dans les sections prévues, renseigner les rôles concernés, brancher ses points d'intégration, exécuter ses contrôles.** Ne commence le lot suivant que si tous les contrôles du lot courant passent. Chaque lot est livrable seul (il ne dépend que des lots précédents).

---

## 1. Contexte de l'application

**C-Studio** est le tableau de bord d'un studio de création de jeux vidéo piloté par des agents IA. Il tourne en plein écran sur un PC, se pilote à la souris, au clavier et à la manette. Il sera présenté à un étudiant ingénieur en informatique, joueur (Elden Ring, Valheim, Project Zomboid, Roblox) : il doit faire forte impression sans devenir fatigant à l'usage quotidien.

### 1.1 Technique

Serveur Flask local ; interface web **sans étape de build** : HTML, CSS et JavaScript simples, **un fichier JS par onglet** et une feuille `style.css`. Aucune bibliothèque externe.

### 1.2 Identité visuelle

- Fond bleu nuit `#011a37`, texte crème `#fadba4`, accents or `#f8b521`, police Georgia.
- Esprit **grimoire / forge** : parchemin, cadres et ornements dorés, titres en « coup de pinceau » doré, lune en croissant en logo.
- Les panneaux de contenu sont en **parchemin clair** (texte sombre). ⟦À RENSEIGNER : couleur exacte du parchemin et des cadres, relevée dans `style.css`⟧.

### 1.3 Structure commune à tous les écrans

- **En-tête** : logo (lune en croissant + mot « STUDIO »), bandeau de titre de l'écran en coup de pinceau, et en haut à droite un **sélecteur « Écran 1 2 3 4 »** (pastilles).
- **Barre d'icônes verticale à gauche** : une icône par écran, l'onglet actif surligné en or. Des **pastilles rouges** de notification s'y affichent (icône fusée, « Titrage »).
- **Zone centrale** : le contenu de l'écran. Elle contient souvent des sections pliables (« ▸ / ▾ ») et des liens « **Tout replier / Tout déplier** ».
- **Panneau de chat à droite** : « Écran : … », « Nouvelle conversation », liste de messages (« Vous : », « Claude (session) : »), zone « Votre message », boutons **Envoyer, Urgent, Demander à la session, Capture, Micro**, case « Lire les réponses ».

### 1.4 Les douze écrans et ce qui y bouge

| Écran | Contenu | Animations concernées |
|---|---|---|
| Studio | Sections pliables (« Phases d'un jeu », « Métiers et agents », « Modes de chaque jeu ») | P1–P3, H1 |
| Jeux | Grille de cartes de jeux (capture, badge « En cours de dev », boutons Lancer / Tester), pagination | H3, N2, N3, D1, H1 |
| Design | Arbre de documents pliable à gauche, lecteur à droite, recherche, « Actualiser » | P1–P3, V4 |
| Assets | Onglets 3D / 2D / Sons, sélecteur de jeu, filtre, pagination | H1, V4, N2 |
| Vidéos | Liste de clips + lecteur vidéo, « Actualiser » | N2, V4 |
| Orchestrateur | « Monde des agents » : cartes d'agents reliées par des traits (plein = parenté, pointillé = tâche confiée par le pilote), liste d'agents à droite avec statut « travaille / attend », boutons Recentrer et « Tranches et attente » | A1–A7, D2 |
| Équipe | Blocs d'agents pliables (tâches déclarées, statuts) | A2, A5, P1–P3 |
| Tests | Liste de jeux pliables | P1–P3, V1, V2 |
| R&D | Liste paginée de demandes, « Actualiser » | N2, V1, V4 |
| Consoles | Liste de consoles, jeu choisi, **barre de progression en 5 étapes**, boutons « Ça marche / Ça bloque » | V1–V3 |
| Titrage | Page presque vide (pagination), pastille rouge dans la barre | M2, N1 |
| Manette | Aide aux commandes, bouton « Apprendre les boutons » | H1, H2 |

Écrans très différents en densité (cartes illustrées, graphe d'agents, longs textes, pages vides) : chaque animation doit fonctionner aussi bien sur du dense que sur du vide.

### 1.5 Décisions de conception déjà prises

- **Ambiance : grimoire / forge.** Lueurs d'or qui respirent comme de la braise, filets d'ornement qui se tracent à l'encre, étincelles pour les réussites. Rythme solennel pour les rares moments forts, **court et sobre** au quotidien.
- **Cinq moments « spectaculaires »** (ouverture, jalon d'un agent, nouveauté sur une pastille, premier lancement d'un jeu, démo de l'Orchestrateur), soumis à des règles anti-lassitude (3.6, `Fx.spec`).
- **Agent qui travaille** : « braise vivante » sur les cartes du monde des agents ; « pouls discret » (seul le petit point pulse) partout ailleurs.
- **Changement d'onglet** : fondu glissé de 160 ms. **Plier / déplier** : parchemin qui se déroule avec un liseré doré.
- **Focus clavier et manette** : anneau doré net, toujours visible, qui ne déplace rien. **Validation et erreur** : retours courts, sans effet voyant.

---

## 2. Tableau des animations retenues

Légende — Intensité : **Disc.** discrète, **Marq.** marquée, **Spec.** spectaculaire. Priorité : **Ind.** indispensable, **Souh.** souhaitable, **Bonus**.

| ID | Animation | Moment | Durée | Intensité | Priorité | Lot |
|---|---|---|---|---|---|---|
| T1 | Fondu glissé du nouveau contenu | Changement d'onglet | 160 ms | Disc. | Ind. | 1 |
| T2 | Icône active qui s'allume en or | Changement d'onglet | 200 ms | Disc. | Ind. | 1 |
| P1 | Section qui se déroule + liseré doré | Plier / déplier | 220 ms | Disc. | Ind. | 1 |
| P2 | Triangle ▸ qui tourne de 90° | Plier / déplier | 150 ms | Disc. | Ind. | 1 |
| H1 | Bouton doré : lueur, montée 1 px, enfoncement | Survol / focus | 120 / 80 ms | Disc. | Ind. | 1 |
| H2 | Anneau de focus doré net + halo | Survol / focus | 120 ms | Marq. | Ind. | 1 |
| V1 | Validation : coche tracée + lueur | Validation / erreur | 400 ms | Disc. | Ind. | 2 |
| V2 | Erreur : secousse 3 px + liseré rouge brique fixe | Validation / erreur | 300 ms | Marq. | Ind. | 2 |
| M1 | Nouveau message : glisse + fond or qui s'estompe | Messages | 1,2 s | Disc. | Ind. | 2 |
| M2 | Pastille rouge qui apparaît avec rebond | Messages | 300 ms | Marq. | Ind. | 2 |
| A2 | Pouls discret du point de statut | Agent qui travaille | boucle 2 s | Disc. | Ind. | 2 |
| H3 | Carte de jeu : élévation + lueur | Survol / focus | 150 ms | Disc. | Souh. | 3 |
| H4 | Icône de barre latérale : lueur douce | Survol / focus | 120 ms | Disc. | Souh. | 3 |
| T4 | Pastille « Écran 1–4 » active qui glisse | Changement d'onglet | 150 ms | Disc. | Souh. | 3 |
| P3 | « Tout replier / déplier » : décalage de 30 ms (6 max) | Plier / déplier | 300 ms | Disc. | Souh. | 3 |
| M3 | Agent attend une réponse : icône bat 3 fois, anneau fixe | Messages | 2,4 s | Marq. | Souh. | 3 |
| M4 | Bouton « Envoyer » : éclat bref | Messages | 200 ms | Disc. | Souh. | 3 |
| V3 | Barre d'étapes Consoles qui se remplit d'or | Validation / erreur | 350 ms | Disc. | Souh. | 3 |
| V4 | « Actualiser » : icône qui tourne pendant la requête | Validation / erreur | durée de la requête | Disc. | Souh. | 3 |
| N2 | Nouvel élément : liseré or qui s'estompe | Nouveauté | 4 s | Disc. | Souh. | 3 |
| N3 | La marque « nouveau » se retire une fois vue | Nouveauté | 250 ms | Disc. | Souh. | 3 |
| A1 | **Braise vivante** : la carte de l'agent respire en or | Agent qui travaille | boucle 3,5 s | Marq. | Souh. | 4 |
| A4 | Démarrage : la carte s'allume d'un coup | Agent qui travaille | 400 ms | Marq. | Souh. | 4 |
| A5 | Fin normale : lueur éteinte + petite coche | Agent qui termine | 600 ms | Disc. | Souh. | 4 |
| A7 | Passage à « attend » : la braise s'éteint | Agent qui travaille | 300 ms | Disc. | Souh. | 4 |
| O1 | Ouverture : lune qui s'éveille, logo, lueur dorée | Ouverture | 2,5 s | Spec. | Souh. | 5 |
| O2 | Ouverture : cadres et filets qui se tracent à l'encre | Ouverture | 1,2 s | Marq. | Souh. | 5 |
| O3 | Ouverture : panneaux en cascade (80 ms de décalage) | Ouverture | 0,5 s | Disc. | Souh. | 5 |
| N1 | Pastille « nouveauté » qui s'embrase puis se calme | Nouveauté | 1,5 s | Spec. | Souh. | 5 |
| A6 | **Fin importante** : étincelles montantes + halo | Agent qui termine | 2 s | Spec. | Souh. | 5 |
| T3 | Bandeau de titre révélé de gauche à droite | Changement d'onglet | 300 ms | Marq. | Bonus | 6 |
| M5 | Message « Urgent » : liseré rouge brique | Messages | 400 ms | Marq. | Bonus | 6 |
| A3 | Liens en pointillés qui défilent vers le receveur | Agent qui travaille | boucle 1,5 s | Marq. | Bonus | 6 |
| D1 | Premier lancement d'un jeu : bouton rayonnant, cadre tracé | Démonstration | 2 s | Spec. | Bonus | 6 |
| D2 | Mode démo de l'Orchestrateur | Démonstration | 8 à 10 s, à la demande | Spec. | Bonus | 6 |

---

## 3. Fondations (Lot 0)

Le lot 0 ne rend **aucune animation visible** : il pose les variables, les modes, le moteur JS, l'interrupteur et les règles de sécurité. Tous les lots suivants en dépendent.

### 3.1 Fichiers et emplacements

| Quoi | Où |
|---|---|
| Tout le CSS d'animation | À la **fin** de `style.css` (pour l'emporter à spécificité égale), sous un commentaire `/* ===== ANIMATIONS C-STUDIO ===== */`, avec un sous-commentaire par lot |
| Tout le JS d'animation | Un **nouveau fichier JS commun** : ⟦À RENSEIGNER : nom et emplacement du nouveau fichier JS commun⟧, structuré en **une seule fonction auto-appelée** (IIFE, voir 3.6) avec un marqueur `/* ===== LOT n : début / fin ===== */` par lot |
| Page qui charge les scripts | ⟦À RENSEIGNER : page HTML principale⟧ : ajouter dans `<head>`, **après** la feuille de style, **avant** tous les autres scripts, **sans `defer` ni `async`** : `<script src="⟦À RENSEIGNER : chemin du fichier JS commun⟧"></script>` |

Le chargement synchrone en `<head>` est volontaire : le mode d'animation doit être posé avant le premier affichage (pas de clignotement).

### 3.2 Variables CSS communes

```css
:root {
  /* Couleurs */
  --fx-nuit: #011a37;
  --fx-creme: #fadba4;
  --fx-or: #f8b521;
  --fx-or-clair: #ffe08a;                       /* éclats brefs — À VALIDER visuellement */
  --fx-braise: rgba(248, 181, 33, .55);          /* lueur courante */
  --fx-braise-forte: rgba(248, 181, 33, .85);    /* lueur d'élément actif */
  --fx-brique: #b5432a;                          /* erreur, urgent — À VALIDER sur parchemin */
  --fx-brique-lueur: rgba(214, 86, 52, .8);

  /* Durées */
  --fx-d-instant: 80ms;
  --fx-d-fast: 120ms;
  --fx-d-base: 160ms;
  --fx-d-med: 220ms;
  --fx-d-slow: 400ms;
  --fx-d-long: 1200ms;
  --fx-d-epic: 2500ms;

  /* Courbes d'accélération */
  --fx-ease-out: cubic-bezier(.22, .61, .36, 1);       /* arrivée douce : défaut */
  --fx-ease-in-out: cubic-bezier(.65, 0, .35, 1);      /* boucles, déplacements */
  --fx-ease-spring: cubic-bezier(.34, 1.56, .64, 1);   /* rebond léger (M2, V1) */
}
```

### 3.3 Modes d'animation : règles de gabarit

L'attribut `data-anim` sur `<html>` vaut `full` (complètes), `subtle` (discrètes) ou `none` (aucune). Il est posé par le JS avant le premier affichage (3.6). **Tout le CSS d'animation suit l'un de ces trois gabarits :**

```css
/* A. Complètes seulement (boucles, effets marqués, spectaculaires) */
html[data-anim="full"] .x { animation: … }

/* B. Complètes + discrètes (transitions courtes) */
html:not([data-anim="none"]) .x { animation: … }

/* C. Toujours : l'état fixe (anneau, pastille, liseré, point de statut) */
.x { … }
```

Définition des trois modes :

| Mode | Ce qui reste | Ce qui disparaît |
|---|---|---|
| **Complètes** | Tout. | — |
| **Discrètes** | Les transitions courtes (≤ 400 ms) : T1, T2, T4, P1 (sans liseré), P2, H1–H4, M1, M2, M4, V1–V4, N2, N3, A4, A5, A7. Tous les **états fixes**. | Les boucles (A1, A2, A3, battements de M3), les moments Spec. (O1–O3, N1, A6, D1), T3, P3, M5 (entrée), le liseré de P1. Chaque effet supprimé est **remplacé par son état fixe** (halo stable, anneau, point coloré). |
| **Aucune** | Uniquement les **états fixes** (anneau de focus, pastille, liseré, point de statut, texte « travaille / attend »). | Toute animation et toute transition : changements instantanés. |

**`prefers-reduced-motion: reduce`** :

- Tant que l'utilisateur n'a rien choisi dans l'interrupteur, le mode par défaut est **« aucune »** (3.6). Un choix explicite de l'utilisateur dans l'interrupteur prime ensuite sur la préférence du système.
- Filet de sécurité CSS si le JS n'a pas posé `data-anim` : voir 3.5, bloc 2.
- **Dans chaque fiche de la section 4, « Aucune / reduced-motion » désigne donc le même comportement.**

**Boucles** : une boucle ne s'active que sur un élément portant la classe `fx-live` (posée par `Fx.watchLoop` : élément visible à l'écran, onglet du navigateur visible, 16 boucles au plus).

### 3.4 @keyframes complets

À coller en un seul bloc (les keyframes inutilisés tant que leur lot n'est pas livré sont sans effet).

```css
@keyframes fx-fade-in     { from { opacity: 0; } to { opacity: 1; } }
@keyframes fx-tab-in      { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
@keyframes fx-rise        { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

/* P1 : révélation de haut en bas (clip-path) et liseré qui descend */
@keyframes fx-unfold      { from { clip-path: inset(0 0 calc(100% - var(--fx-top, 0px)) 0); } to { clip-path: inset(0 0 0 0); } }
@keyframes fx-unfold-line { from { transform: translateY(var(--fx-top, 0px)); opacity: 1; }
                            85%  { opacity: 1; }
                            to   { transform: translateY(var(--fx-h, 0px)); opacity: 0; } }

@keyframes fx-pop         { 0% { transform: scale(.3); opacity: 0; } 60% { transform: scale(1.2); opacity: 1; } 100% { transform: scale(1); opacity: 1; } }
@keyframes fx-msg-in      { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes fx-msg-urgent-in { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: none; } }

@keyframes fx-flash-pulse { 0% { opacity: 0; } 25% { opacity: .8; } 100% { opacity: 0; } }
@keyframes fx-flash-out   { from { opacity: .6; } to { opacity: 0; } }

@keyframes fx-breathe     { 0%, 100% { opacity: .35; } 50% { opacity: .9; } }                 /* A1 */
@keyframes fx-pulse       { 0%, 100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.35); opacity: .65; } }  /* A2 */
@keyframes fx-ember-out   { from { opacity: .7; } to { opacity: 0; } }                        /* A5, A7 */
@keyframes fx-beat        { 0%, 100% { transform: scale(1); } 40% { transform: scale(1.18); } }                /* M3 */
@keyframes fx-shake       { 0%, 100% { transform: translateX(0); } 20% { transform: translateX(-3px); } 40% { transform: translateX(3px); } 60% { transform: translateX(-2px); } 80% { transform: translateX(2px); } }   /* V2 */
@keyframes fx-draw        { from { stroke-dashoffset: 18; } to { stroke-dashoffset: 0; } }    /* coche */
@keyframes fx-spin        { to { transform: rotate(360deg); } }                               /* V4 */
@keyframes fx-new-settle  { from { opacity: 1; } to { opacity: .55; } }                       /* N2 */
@keyframes fx-brush-in    { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }       /* T3 */
@keyframes fx-flow        { from { stroke-dashoffset: 0; } to { stroke-dashoffset: calc(-1 * var(--fx-dash-period, 12px)); } }  /* A3 */
@keyframes fx-spark       { from { opacity: 1; transform: translate3d(0, 0, 0) scale(1); } to { opacity: 0; transform: translate3d(var(--sx, 0px), -80px, 0) scale(.3); } }  /* A6 */
@keyframes fx-burst       { 0% { opacity: 0; transform: scale(.98); } 20% { opacity: 1; transform: scale(1.04); } 100% { opacity: 0; transform: scale(1); } }  /* A6, N1, D1 */
@keyframes fx-radiate     { from { opacity: .8; transform: scale(1); } to { opacity: 0; transform: scale(1.35); } }  /* D1 */
@keyframes fx-trace-draw  { from { stroke-dashoffset: var(--fx-len, 0px); } to { stroke-dashoffset: 0; } }  /* O2, D1 */
@keyframes fx-trace-fade  { to { opacity: 0; } }
@keyframes fx-curtain-out { from { opacity: 1; } to { opacity: 0; } }                         /* O1 */
@keyframes fx-intro-halo  { 0% { opacity: 0; transform: scale(.6); } 40% { opacity: .65; transform: scale(1); } 100% { opacity: 0; transform: scale(1.25); } }  /* O1 */
```

### 3.5 CSS de base du lot 0

```css
/* --- 1. Mode « aucune » : coupe tout, y compris d'éventuelles animations préexistantes --- */
html[data-anim="none"] *,
html[data-anim="none"] *::before,
html[data-anim="none"] *::after {
  animation: none !important;
  transition: none !important;
}

/* --- 2. Filet de sécurité : le JS n'a pas posé data-anim et le système demande moins de mouvement --- */
@media (prefers-reduced-motion: reduce) {
  html:not([data-anim]) *, html:not([data-anim]) *::before, html:not([data-anim]) *::after {
    animation: none !important;
    transition: none !important;
  }
}

/* --- 3. Pause de toutes les animations quand l'onglet du navigateur est masqué --- */
html[data-fx-hidden] *, html[data-fx-hidden] *::before, html[data-fx-hidden] *::after {
  animation-play-state: paused !important;
}

/* --- 4. Couche d'effets : un calque décoratif ajouté dans un élément (voir Fx.layer) --- */
.fx-rel { position: relative; }
.fx-layer { position: absolute; inset: 0; pointer-events: none; border-radius: inherit; z-index: 2; }
.fx-layer > i { position: absolute; display: block; opacity: 0; }
.fx-layer > .fx-halo,
.fx-layer > .fx-flash,
.fx-layer > .fx-ring { inset: 0; border-radius: inherit; }
.fx-layer > .fx-halo  { box-shadow: 0 0 16px 4px var(--fx-glow, var(--fx-braise)); }
.fx-layer > .fx-flash { background: var(--fx-flash-bg, radial-gradient(closest-side, var(--fx-or-clair), transparent 80%)); }
.fx-layer > .fx-ring  { box-shadow: 0 0 0 2px var(--fx-ring-color, var(--fx-or)); }
.fx-layer > .fx-dot   { right: 3px; bottom: 3px; width: 7px; height: 7px; border-radius: 50%; background: var(--fx-or); box-shadow: 0 0 0 1px var(--fx-nuit); }
html:not([data-anim="none"]) .fx-layer > i { transition: opacity var(--fx-d-fast) var(--fx-ease-out); }

/* --- 5. Utilitaires --- */
html:not([data-anim="none"]) .fx-fade-go { animation: fx-fade-in var(--fx-d-base) linear backwards; }
html:not([data-anim="none"]) .fx-flash.fx-go-pulse { animation: fx-flash-pulse var(--fx-flash-ms, 400ms) var(--fx-ease-out) backwards; }
html:not([data-anim="none"]) .fx-flash.fx-go-out   { animation: fx-flash-out var(--fx-flash-ms, 1200ms) var(--fx-ease-out) backwards; }

### 3.6 Moteur JavaScript (fichier commun)

Tout le code vit dans **une seule IIFE** ; les lots 1 à 6 ajoutent leurs blocs **à l'intérieur**, avant la ligne `/* ===== FIN DES LOTS ===== */`. L'objet public est `window.Fx`.

```js
(function () {
  'use strict';

  var root = document.documentElement;
  var SVGNS = 'http://www.w3.org/2000/svg';
  var KEY_MODE = 'cstudio.animations';
  var MODES = ['full', 'subtle', 'none'];
  var MAX_LOOPS = 16;
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var Fx = window.Fx = { hooks: { agentState: [] }, t0: performance.now() };

  /* ---------- Rôles : le SEUL endroit où renseigner les vrais sélecteurs (voir 3.7) ---------- */
  var ROLES = Fx.ROLES = {
    app:       { sel: null },                 // ⟦À RENSEIGNER⟧
    logo:      { sel: null },                 // ⟦À RENSEIGNER⟧
    panel:     { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    navIcon:   { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    btn:       { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    sendBtn:   { sel: null },                 // ⟦À RENSEIGNER⟧
    card:      { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    details:   { sel: null },                 // ⟦À RENSEIGNER⟧
    foldArrow: { sel: null },                 // ⟦À RENSEIGNER⟧
    badge:     { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    agentCard: { sel: null, layer: true },    // ⟦À RENSEIGNER⟧
    statusDot: { sel: null },                 // ⟦À RENSEIGNER⟧
    stepSeg:   { sel: null, layer: true }     // ⟦À RENSEIGNER⟧
  };
  Fx.SWITCH_HOST = null;        // ⟦À RENSEIGNER : sélecteur du conteneur où poser l'interrupteur⟧
  Fx.SWITCH_BTN_CLASS = '';     // ⟦À RENSEIGNER : classe CSS des boutons dorés existants, pour que l'interrupteur leur ressemble⟧

  Fx.q = function (role) { var r = ROLES[role]; return r && r.sel ? document.querySelector(r.sel) : null; };
  Fx.qa = function (role) { var r = ROLES[role]; return r && r.sel ? Array.prototype.slice.call(document.querySelectorAll(r.sel)) : []; };
  function dashed(n) { return n.replace(/[A-Z]/g, function (c) { return '-' + c.toLowerCase(); }); }

  /* ---------- Mode d'animation ---------- */
  function stored() { try { var v = localStorage.getItem(KEY_MODE); return MODES.indexOf(v) >= 0 ? v : null; } catch (e) { return null; } }
  function systemMode() { return (mq && mq.matches) ? 'none' : 'full'; }
  function apply(m) {
    if (root.getAttribute('data-anim') === m) return;
    root.setAttribute('data-anim', m);
    document.dispatchEvent(new CustomEvent('fx:mode', { detail: { mode: m } }));
  }
  Fx.mode = function () { return root.getAttribute('data-anim') || 'full'; };
  Fx.setMode = function (m) {
    if (MODES.indexOf(m) < 0) return;
    try { localStorage.setItem(KEY_MODE, m); } catch (e) {}
    apply(m);
    if (m !== 'full') Fx.skipSpec();
  };
  apply(stored() || systemMode());   // exécuté dès le chargement : pas de clignotement
  if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (!stored()) apply(systemMode()); });
  window.addEventListener('storage', function (e) { if (e.key === KEY_MODE) apply(stored() || systemMode()); });

  /* ---------- Type d'entrée courant (souris / clavier / manette) ---------- */
  Fx.setInput = function (kind) { if (root.getAttribute('data-input') !== kind) root.setAttribute('data-input', kind); };
  document.addEventListener('pointerdown', function () { Fx.setInput('mouse'); }, true);
  document.addEventListener('keydown', function () { Fx.setInput('kbd'); }, true);

  /* ---------- Onglet du navigateur masqué : pause des boucles ---------- */
  document.addEventListener('visibilitychange', function () { root.toggleAttribute('data-fx-hidden', document.hidden); });

  /* ---------- Lancer une animation ponctuelle par classe ---------- */
  var tm = new WeakMap();
  Fx.play = function (el, cls, ms, after) {
    if (!el || Fx.mode() === 'none') return;
    var m = tm.get(el) || {};
    clearTimeout(m[cls]);
    el.classList.remove(cls);
    void el.offsetWidth;                       // relance l'animation (un seul élément à la fois)
    el.classList.add(cls);
    m[cls] = setTimeout(function () { el.classList.remove(cls); if (after) after(); }, ms);
    tm.set(el, m);
  };

  /* ---------- Couche d'effets décorative ---------- */
  Fx.layer = function (el) {
    var l = el.querySelector(':scope > .fx-layer');
    if (l) return l;
    if (getComputedStyle(el).position === 'static') el.classList.add('fx-rel');
    l = document.createElement('span');
    l.className = 'fx-layer';
    l.setAttribute('aria-hidden', 'true');
    l.innerHTML = '<i class="fx-halo"></i><i class="fx-flash"></i><i class="fx-ring"></i><i class="fx-dot"></i>';
    el.appendChild(l);
    return l;
  };

  /* Éclat bref : o.ms durée, o.flat fond uni (messages), o.out fondu seul (sans pic) */
  Fx.flash = function (el, o) {
    if (!el || Fx.mode() === 'none') return;
    o = o || {};
    var f = Fx.layer(el).querySelector('.fx-flash');
    f.style.setProperty('--fx-flash-ms', (o.ms || 400) + 'ms');
    if (o.flat) f.style.setProperty('--fx-flash-bg', 'rgba(248, 181, 33, .35)'); else f.style.removeProperty('--fx-flash-bg');
    Fx.play(f, o.out ? 'fx-go-out' : 'fx-go-pulse', o.ms || 400);
  };

  /* ---------- Boucles : seulement à l'écran, 16 au plus ---------- */
  var live = new Set();
  function refreshLive() { var n = 0; live.forEach(function (el) { el.classList.toggle('fx-live', n < MAX_LOOPS); n++; }); }
  var io = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (e.isIntersecting) live.add(e.target);
      else { live.delete(e.target); e.target.classList.remove('fx-live'); }
    });
    refreshLive();
  }) : null;
  Fx.watchLoop = function (el, on) {
    if (!el) return;
    if (!io) { el.classList.toggle('fx-live', !!on); return; }
    if (on) io.observe(el);
    else { io.unobserve(el); live.delete(el); el.classList.remove('fx-live'); refreshLive(); }
  };

  /* ---------- Moments spectaculaires : file d'attente, délai de rejeu, interruption ---------- */
  var queue = [], running = null, last = {}, startedAt = 0, padRaf = 0, padPrev = {};
  function snapshot() {
    var m = {}, pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (var i = 0; i < pads.length; i++) { var p = pads[i]; if (!p) continue; for (var b = 0; b < p.buttons.length; b++) if (p.buttons[b].pressed) m[i + ':' + b] = 1; }
    return m;
  }
  function padTick() {            // tourne uniquement pendant un moment spectaculaire
    var now = snapshot(), k;
    for (k in now) if (!padPrev[k]) { padPrev = now; Fx.skipSpec(); return; }
    padPrev = now; padRaf = requestAnimationFrame(padTick);
  }
  function onInput() { if (performance.now() - startedAt > 300) Fx.skipSpec(); }   // ne bloque rien : aucun preventDefault
  function watchStart() {
    startedAt = performance.now(); padPrev = snapshot();
    document.addEventListener('keydown', onInput, true);
    document.addEventListener('pointerdown', onInput, true);
    if (navigator.getGamepads) padRaf = requestAnimationFrame(padTick);
  }
  function watchStop() {
    document.removeEventListener('keydown', onInput, true);
    document.removeEventListener('pointerdown', onInput, true);
    cancelAnimationFrame(padRaf);
  }
  function next() {
    if (running || !queue.length) return;
    var item = queue.shift(), finished = false, guard;
    running = item; last[item.id] = Date.now();
    watchStart();
    item.done = function () {
      if (finished) return; finished = true; clearTimeout(guard);
      running = null; watchStop(); next();
    };
    guard = setTimeout(function () { Fx.skipSpec(); }, item.opts.max || 12000);
    try { item.cancel = item.run(item.done); } catch (e) { item.done(); }
  }
  /* run(done) lance le moment et renvoie une fonction d'annulation.
     opts : cooldown (ms, 60000 par défaut), fallback (état fixe si non joué), anyMode (jouer aussi hors « complètes »), max (garde-fou). */
  Fx.spec = function (id, run, opts) {
    opts = opts || {};
    var cd = opts.cooldown == null ? 60000 : opts.cooldown;
    var blocked = (Fx.mode() !== 'full' && !opts.anyMode) || (last[id] && Date.now() - last[id] < cd);
    if (blocked) { if (opts.fallback) opts.fallback(); return false; }
    queue.push({ id: id, run: run, opts: opts });
    next();
    return true;
  };
  Fx.skipSpec = function () {
    queue.length = 0;
    if (!running) return;
    var r = running;
    try { if (typeof r.cancel === 'function') r.cancel(); } catch (e) {}
    r.done();
  };

  /* ---------- Rôles : pose des classes fx-* et des calques ---------- */
  Fx.scan = function (scope) {
    scope = scope || document;
    Object.keys(ROLES).forEach(function (name) {
      var r = ROLES[name];
      if (!r.sel) return;
      var list = [], cls = 'fx-' + dashed(name);
      if (scope.nodeType === 1 && scope.matches(r.sel)) list.push(scope);
      Array.prototype.push.apply(list, scope.querySelectorAll(r.sel));
      list.forEach(function (el) {
        el.classList.add(cls);
        if (r.layer) Fx.layer(el);
      });
    });
  };
  var pending = [], raf = 0;
  function flush() { raf = 0; var nodes = pending; pending = []; nodes.forEach(function (n) { if (n.isConnected) Fx.scan(n); }); }
  Fx.observe = function () {
    if (!window.MutationObserver || Fx._mo) return;
    Fx._mo = new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        m.addedNodes.forEach(function (n) {
          if (n.nodeType !== 1 || n.hasAttribute('data-fx-ignore') || n.closest('.fx-layer')) return;
          pending.push(n);
        });
      });
      if (pending.length && !raf) raf = requestAnimationFrame(flush);
    });
    Fx._mo.observe(document.body, { childList: true, subtree: true });
  };

  /* ---------- Interrupteur « Animations » ---------- */
  Fx.mountSwitch = function (host) {
    if (!host || host.querySelector('.fx-switch')) return;
    var wrap = document.createElement('div');
    wrap.className = 'fx-switch';
    wrap.setAttribute('role', 'group');
    wrap.setAttribute('aria-label', 'Animations');
    var lab = document.createElement('span');
    lab.className = 'fx-switch-label';
    lab.textContent = 'Animations :';
    wrap.appendChild(lab);
    var defs = [['full', 'Complètes'], ['subtle', 'Discrètes'], ['none', 'Aucune']];
    var btns = defs.map(function (d) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'fx-switch-btn ' + Fx.SWITCH_BTN_CLASS;
      b.textContent = d[1];
      b.setAttribute('data-mode', d[0]);
      b.addEventListener('click', function () { Fx.setMode(d[0]); });   // le focus reste sur le bouton cliqué
      wrap.appendChild(b);
      return b;
    });
    function sync() { btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === Fx.mode())); }); }
    document.addEventListener('fx:mode', sync);
    sync();
    host.appendChild(wrap);
  };

  /* ---------- Outil de contrôle (console) ---------- */
  Fx.debug = {
    /* Lancer AVANT de déclencher une animation, sans toucher au clavier ni à la souris. */
    watch: function (ms) {
      var se = document.scrollingElement, max = 0, focusEvents = 0, start = document.activeElement, frames = 0, slow = 0, t0 = performance.now(), prev = t0;
      function f() { focusEvents++; }
      document.addEventListener('focusin', f, true);
      (function tick(t) {
        frames++; if (t - prev > 20) slow++; prev = t;
        var over = Math.max(se.scrollHeight - window.innerHeight, se.scrollWidth - window.innerWidth);
        if (over > max) max = over;
        if (t - t0 < (ms || 5000)) requestAnimationFrame(tick);
        else {
          document.removeEventListener('focusin', f, true);
          console.log({ debordementMaxPx: max, changementsDeFocus: focusEvents, focusInchange: document.activeElement === start, images: frames, imagesLentes: slow });
        }
      })(t0);
    },
    /* Animations réellement en cours (doit être 0 en mode « aucune » et sur un écran inactif). */
    running: function () { return document.getAnimations().filter(function (a) { return a.playState === 'running'; }).length; }
  };

  /* ---------- Démarrage ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    Fx.scan(document);
    Fx.observe();
    if (Fx.SWITCH_HOST) Fx.mountSwitch(document.querySelector(Fx.SWITCH_HOST));
    if (Fx.intro) Fx.intro();                 // défini au lot 5
  });

  /* ===== LOT 1 : début ===== */
  /* ===== LOT 1 : fin ===== */
  /* ===== LOT 2 : début ===== */
  /* ===== LOT 2 : fin ===== */
  /* ===== LOT 3 : début ===== */
  /* ===== LOT 3 : fin ===== */
  /* ===== LOT 4 : début ===== */
  /* ===== LOT 4 : fin ===== */
  /* ===== LOT 5 : début ===== */
  /* ===== LOT 5 : fin ===== */
  /* ===== LOT 6 : début ===== */
  /* ===== LOT 6 : fin ===== */
  /* ===== FIN DES LOTS ===== */
})();
```

Points d'attention pour l'agent :

- `Fx.layer` ajoute un `<span>` enfant : ne **jamais** désigner par un rôle un élément qui ne peut pas avoir d'enfants (`<img>`, `<input>`, `<textarea>`, `<video>`). Si un code existant réécrit le contenu d'un élément (`textContent = …`, `innerHTML = …`), le calque est perdu : les fonctions `Fx.*` le recréent à la demande, mais pas `Fx.scan` (voir 6).
- Un parent avec `overflow: hidden` coupe les halos qui débordent : le noter dans le rapport de lot si constaté.

### 3.7 Rôles à renseigner

Le propriétaire fournit, pour chaque rôle, le sélecteur CSS réel (à écrire dans `ROLES` ci-dessus). Un rôle sans sélecteur est ignoré. « Calque » = reçoit un `.fx-layer` (halo, éclat, anneau, point).

| Rôle (classe ajoutée) | Désigne | Calque | Lot | Sélecteur réel |
|---|---|---|---|---|
| `app` | La racine visuelle de l'application | non | 5 | ⟦À RENSEIGNER⟧ |
| `logo` | L'ensemble lune + mot « STUDIO » de l'en-tête | non | 5 | ⟦À RENSEIGNER⟧ |
| `panel` (`fx-panel`) | Chaque grand cadre : barre latérale, zone centrale, panneau de chat (dans cet ordre dans le DOM) | oui | 5 | ⟦À RENSEIGNER⟧ |
| `navIcon` (`fx-nav-icon`) | Chaque icône **cliquable** de la barre latérale gauche | oui | 1 | ⟦À RENSEIGNER⟧ |
| `btn` (`fx-btn`) | Chaque bouton doré (Envoyer, Urgent, Lancer, Tester, Chercher, Précédent, Suivant, Apprendre les boutons…) | oui | 1 | ⟦À RENSEIGNER⟧ |
| `sendBtn` | Le bouton « Envoyer » du chat (un par écran) | non | 3 | ⟦À RENSEIGNER⟧ |
| `card` (`fx-card`) | Chaque carte de jeu de l'écran Jeux | oui | 3 | ⟦À RENSEIGNER⟧ |
| `details` (`fx-details`) | Chaque section pliable **si c'est un `<details>`** | non | 1 | ⟦À RENSEIGNER⟧ |
| `foldArrow` (`fx-fold-arrow`) | Le petit triangle ▸ d'une section pliable (élément à part ; si c'est un caractère dans le texte, l'envelopper dans un `<span>` au rendu) | non | 1 | ⟦À RENSEIGNER⟧ |
| `badge` (`fx-badge`) | Chaque pastille rouge de notification | oui | 2 | ⟦À RENSEIGNER⟧ |
| `agentCard` (`fx-agent-card`) | Chaque carte d'agent du monde des agents | oui | 4 | ⟦À RENSEIGNER⟧ |
| `statusDot` (`fx-status-dot`) | Chaque point de statut d'un agent (liste de droite, écran Équipe) | non | 2 | ⟦À RENSEIGNER⟧ |
| `stepSeg` (`fx-step-seg`) | Chaque segment de la barre d'étapes de l'écran Consoles | oui | 3 | ⟦À RENSEIGNER⟧ |

**Question à trancher avant le lot 4** : les cartes d'agents du monde des agents sont-elles des **éléments DOM / SVG**, ou dessinées sur un **`<canvas>`** ? ⟦À RENSEIGNER : réponse⟧. Si c'est un canvas, A1, A3, A4 et A6 ne peuvent pas s'appliquer telles quelles (voir 6, point 1) ; A2 sur la liste de droite reste possible.

### 3.8 Interrupteur « Animations : complètes / discrètes / aucune »

- **Mémorisation** : `localStorage`, clé `cstudio.animations`, valeurs `full` | `subtle` | `none`. Absence de valeur = suivre le système (`prefers-reduced-motion: reduce` → `none`, sinon `full`).
- **Emplacement** : ⟦À RENSEIGNER : conteneur (suggestion : en-tête, près du sélecteur « Écran 1 2 3 4 »)⟧, à saisir dans `Fx.SWITCH_HOST`.
- **Accessibilité manette et clavier** : trois vrais `<button>` ordinaires (comportement identique aux boutons existants), `aria-pressed` pour l'état, aucun déplacement du focus au clic. Ne pas utiliser de flèches de navigation interne (elles entreraient en conflit avec la navigation manette).
- **Effet immédiat** : le changement de mode s'applique tout de suite (attribut `data-anim`) ; passer hors « complètes » interrompt un moment spectaculaire en cours.

```css
/* --- Interrupteur --- */
.fx-switch { display: inline-flex; align-items: center; gap: 6px; }
.fx-switch-label { font-family: Georgia, serif; color: var(--fx-creme); }
.fx-switch-btn[aria-pressed="true"] { background: var(--fx-or); color: var(--fx-nuit); font-weight: bold; text-decoration: underline; }
```

### 3.9 Points d'intégration (appels à ajouter dans le code existant)

Les fonctions ci-dessous sont définies dans les lots indiqués. **Chaque appel est une ligne ajoutée à un endroit existant ; ne modifie pas la logique autour.** Les emplacements sont à fournir par le propriétaire.

| Événement dans l'appli | Appel | Lot | Où l'ajouter |
|---|---|---|---|
| Un onglet vient d'être affiché | `Fx.tab(zoneCentrale, iconeActive, bandeauTitre)` | 1 | ⟦À RENSEIGNER : fonction qui change d'onglet⟧ |
| Une section custom est pliée ou dépliée | `Fx.fold(corps, ouvert, { arrow: triangle })` | 1 | ⟦À RENSEIGNER : code des sections pliables (inutile pour les `<details>`, géré seul)⟧ |
| Clic « Tout replier / Tout déplier » (sections custom) | `Fx.foldAll([{ body, arrow }, …], ouvert)` | 3 | ⟦À RENSEIGNER⟧ |
| Écran 1–4 choisi | `Fx.pill(barre, pastilleActive)` | 3 | ⟦À RENSEIGNER⟧ |
| **Message arrivé en direct** (pas lors du chargement de l'historique) | `Fx.message(elementMessage, { urgent: true/false })` | 2 | ⟦À RENSEIGNER : rendu des messages du chat⟧ |
| Pastille de notification créée ou mise à jour | `Fx.badge(pastille, { discover: true, id: 'nom' })` (`discover` seulement pour les « nouveautés à découvrir », lot 5) | 2 / 5 | ⟦À RENSEIGNER⟧ |
| L'utilisateur a vu l'écran de la pastille | `Fx.badgeSeen(pastille)` | 5 | ⟦À RENSEIGNER⟧ |
| Un agent attend une réponse / l'a reçue | `Fx.attention(iconeNav, true / false)` | 3 | ⟦À RENSEIGNER⟧ |
| **Statut d'un agent mis à jour** | `Fx.agentState([carte, point, iconeNav…], 'working' \| 'waiting' \| 'done' \| 'idle', { important, silent })` | 2 / 4 | ⟦À RENSEIGNER : code qui met à jour les statuts⟧ |
| Liens actifs entre agents | `Fx.flowLinks([lien, …])` | 6 | ⟦À RENSEIGNER⟧ |
| Nouvel élément dans une liste | `Fx.newItem(element)` | 3 | ⟦À RENSEIGNER⟧ |
| Action réussie / échec / échec corrigé | `Fx.ok(el)` / `Fx.error(el)` / `Fx.clearError(el)` | 2 | ⟦À RENSEIGNER⟧ |
| Début / fin d'une requête « Actualiser » | `Fx.busy(lien, true)` / `Fx.busy(lien, false)` | 3 | ⟦À RENSEIGNER⟧ |
| Étape de la console atteinte | `Fx.step(barre, nombreDEtapesFaites)` | 3 | ⟦À RENSEIGNER⟧ |
| Lancement d'un jeu | `Fx.launch(carte, idDuJeu, boutonLancer)` | 6 | ⟦À RENSEIGNER : identifiant stable d'un jeu et gestionnaire du bouton Lancer⟧ |
| Bouton « Démo » de l'Orchestrateur | `Fx.demo({ agents: […], links: […] })` | 6 | ⟦À RENSEIGNER : où poser le bouton, qui doit être atteignable à la manette comme les autres⟧ |
| Le code manette détecte une activité (bouton, stick) | `Fx.setInput('pad')` | 1 | ⟦À RENSEIGNER : code manette existant⟧ |

**Important pour `Fx.agentState`** : si l'Orchestrateur reconstruit son DOM à chaque rafraîchissement, réappliquer l'état courant avec `{ silent: true }` (sans effet de transition) pour éviter de rejouer A4/A5 à chaque rafraîchissement. Seul un **vrai changement de statut** appelle l'appel sans `silent`.

---

## 4. Lots de réalisation

Chaque fiche donne : déclencheur, cibles (rôles), comportement par mode, puis le code. « Aucune / reduced-motion » : voir 3.3 (même comportement). Les contrôles communs **C1 à C9** sont définis en section 5 ; chaque lot ne liste que ce qu'il ajoute.

---

### Lot 1 — Navigation et interaction de base (indispensables)

**Dépend de** : lot 0. **Livre** : T1, T2, P1, P2, H1, H2.

#### T1 — Fondu glissé du nouveau contenu

- **Déclencheur** : appel `Fx.tab(...)` juste après l'affichage de la nouvelle zone centrale.
- **Cible** : la zone centrale qui vient d'apparaître. (Simplification assumée : l'ancien contenu disparaît **immédiatement**, sans fondu de sortie, pour ne jamais retarder l'accès au nouveau.)
- **Complètes / Discrètes** : opacité 0 → 1 et glissement de 6 px vers le haut, 160 ms. **Aucune** : affichage instantané.

```css
/* T1 */
html:not([data-anim="none"]) .fx-tab-in { animation: fx-tab-in var(--fx-d-base) var(--fx-ease-out) backwards; }
```

#### T2 — Icône active qui s'allume en or

- **Déclencheur** : `Fx.tab(...)` (même appel que T1) pose `data-active="true"` sur l'icône de l'onglet actif et le retire des autres.
- **Cible** : rôle `navIcon` (halo du calque).
- **Complètes / Discrètes** : le halo passe à pleine intensité en 200 ms. **Aucune** : halo plein instantané. L'état « actif » (halo plein) reste dans tous les modes.

```css
/* T2 */
.fx-nav-icon > .fx-layer > .fx-halo { --fx-glow: var(--fx-braise-forte); }
.fx-nav-icon[data-active="true"] > .fx-layer > .fx-halo { opacity: 1; }
html:not([data-anim="none"]) .fx-nav-icon > .fx-layer > .fx-halo { transition-duration: var(--fx-d-med); }
```

```js
/* ===== LOT 1 : début ===== */
/* T1 + T2 (+ T3 si le lot 6 est livré) */
Fx.tab = function (pane, icon, banner) {
  Fx.qa('navIcon').forEach(function (i) { i.removeAttribute('data-active'); });
  if (icon) icon.setAttribute('data-active', 'true');
  Fx.play(pane, 'fx-tab-in', 160);
  if (banner && Fx.brush) Fx.brush(banner);
};
```

#### P1 — Section qui se déroule + liseré doré

- **Déclencheur** : une section **s'ouvre** (dépliage uniquement ; le repli est instantané, pour ne jamais garder le contenu à l'écran ni retarder une action). Pour les `<details>` : écouteur automatique (ci-dessous), **uniquement après une action de l'utilisateur** (clic, touche) afin de ne pas animer le rendu initial. Pour les sections custom : appel `Fx.fold(...)`.
- **Cible** : le corps de la section (pour un `<details>`, l'élément `<details>` lui-même ; l'en-tête `<summary>` reste visible).
- **Complètes** : le contenu se révèle de haut en bas (`clip-path`) en 220 ms, un liseré doré descend avec le bord de la révélation. **Discrètes** : même révélation, **sans liseré**. **Aucune** : ouverture instantanée.

```css
/* P1 */
html:not([data-anim="none"]) .fx-unfolding { animation: fx-unfold var(--fx-d-med) var(--fx-ease-out) var(--fx-delay, 0ms) backwards; }
html[data-anim="full"] .fx-unfolding::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px; z-index: 3; pointer-events: none;
  background: linear-gradient(90deg, transparent, var(--fx-or), transparent);
  animation: fx-unfold-line var(--fx-d-med) var(--fx-ease-out) var(--fx-delay, 0ms) backwards;
}
```

#### P2 — Triangle ▸ qui tourne de 90°

- **Déclencheur** : même appel que P1 (`Fx.fold` pose `data-open` sur le triangle) ; pour un `<details>` au marqueur natif, voir la variante CSS ci-dessous.
- **Cible** : rôle `foldArrow`. **Complètes / Discrètes** : rotation 150 ms. **Aucune** : rotation instantanée (l'état ouvert / fermé reste lisible).

```css
/* P2 */
.fx-fold-arrow { display: inline-block; }
.fx-fold-arrow[data-open="true"] { transform: rotate(90deg); }
html:not([data-anim="none"]) .fx-fold-arrow { transition: transform var(--fx-d-base) var(--fx-ease-out); }

/* Variante : <details> au marqueur natif → on le remplace par un triangle qui tourne (rôle details) */
.fx-details > summary { list-style: none; }
.fx-details > summary::-webkit-details-marker { display: none; }
.fx-details > summary::before { content: "▸"; display: inline-block; margin-right: .4em; }
.fx-details[open] > summary::before { transform: rotate(90deg); }
html:not([data-anim="none"]) .fx-details > summary::before { transition: transform var(--fx-d-base) var(--fx-ease-out); }
```

À n'activer que si le rôle `details` est renseigné **et** que le marqueur natif est bien celui affiché (sinon on obtiendrait deux triangles) : vérifier visuellement.

```js
/* P1 + P2 : corps = élément qui se déroule ; ouvert = booléen ; o.arrow, o.top (hauteur d'en-tête pour <details>), o.delay */
Fx.fold = function (body, open, o) {
  o = o || {};
  if (o.arrow) o.arrow.setAttribute('data-open', open ? 'true' : 'false');
  if (!open || !body || Fx.mode() === 'none') return;
  if (getComputedStyle(body).position === 'static') body.classList.add('fx-rel');
  body.style.setProperty('--fx-top', (o.top || 0) + 'px');
  body.style.setProperty('--fx-h', body.offsetHeight + 'px');
  body.style.setProperty('--fx-delay', (o.delay || 0) + 'ms');
  Fx.play(body, 'fx-unfolding', 260 + (o.delay || 0), function () {
    body.style.removeProperty('--fx-top'); body.style.removeProperty('--fx-h'); body.style.removeProperty('--fx-delay');
  });
};

/* <details> : écouteur automatique, seulement après une action de l'utilisateur */
var lastAct = 0, tBatch = [], tRaf = 0;
['click', 'keydown'].forEach(function (t) { document.addEventListener(t, function () { lastAct = performance.now(); }, true); });
document.addEventListener('toggle', function (e) {
  var d = e.target;
  if (!(d instanceof HTMLDetailsElement) || !d.classList.contains('fx-details')) return;
  if (performance.now() - lastAct > 500) return;
  tBatch.push(d);
  if (tRaf) return;
  tRaf = requestAnimationFrame(function () {
    var list = tBatch; tBatch = []; tRaf = 0;
    var many = list.length > 12;                  // dépliage massif : pas d'animation
    list.forEach(function (d, i) {
      var s = d.querySelector(':scope > summary');
      var arrow = d.querySelector(':scope > summary .fx-fold-arrow');
      Fx.fold(many ? null : d, d.open, { arrow: arrow, top: s ? s.offsetHeight : 0, delay: (Fx.mode() === 'full' && list.length > 1) ? Math.min(i, 5) * 30 : 0 });
    });
  });
}, true);
```

(Le décalage `delay` de P3 s'applique déjà ici pour les `<details>` ; le lot 3 ajoute `Fx.foldAll` pour les sections custom.)

#### H1 — Bouton doré : lueur, montée de 1 px, enfoncement

- **Déclencheur** : survol, focus, appui. **Cible** : rôle `btn` (halo du calque), sauf boutons désactivés (`:disabled`, `aria-disabled="true"`).
- **Complètes / Discrètes** : lueur en 120 ms, montée de 1 px au survol, enfoncement de 1 px et réduction à 98 % à l'appui en 80 ms. **Aucune** : lueur fixe au survol / focus, pas de déplacement.

```css
/* H1 */
.fx-btn:is(:hover, :focus-visible):not(:disabled):not([aria-disabled="true"]) > .fx-layer > .fx-halo { opacity: .7; }
html:not([data-anim="none"]) .fx-btn { transition: transform var(--fx-d-fast) var(--fx-ease-out); }
html:not([data-anim="none"]) .fx-btn:hover:not(:disabled):not([aria-disabled="true"]) { transform: translateY(-1px); }
html:not([data-anim="none"]) .fx-btn:active:not(:disabled):not([aria-disabled="true"]) { transform: translateY(1px) scale(.98); transition-duration: var(--fx-d-instant); }
```

#### H2 — Anneau de focus doré net + halo

- **Déclencheur** : tout élément qui prend le focus au clavier (`:focus-visible`) **ou à la manette**. Le code manette existant appelle `Fx.setInput('pad')` ; l'attribut `data-input="pad"` fait alors apparaître l'anneau sur tout `:focus`. Si le code manette marque l'élément sélectionné avec sa propre classe, l'ajouter à la règle (ligne commentée).
- **Dans tous les modes** : l'anneau est un **état fixe**, toujours visible ; il est à double couche (liseré bleu nuit intérieur + anneau or extérieur) pour rester net sur le parchemin clair comme sur le fond sombre. Il ne déplace rien (`outline` et `box-shadow` n'occupent pas d'espace). Seule l'apparition de 120 ms disparaît en « aucune ».

```css
/* H2 */
:where(a[href], button, input, textarea, select, summary, [role="button"], [tabindex]:not([tabindex="-1"])):focus-visible,
html[data-input="pad"] :where(a[href], button, input, textarea, select, summary, [role="button"], [tabindex]:not([tabindex="-1"])):focus
/* , ⟦À RENSEIGNER : sélecteur du focus manette existant, s'il y en a un⟧ */ {
  outline: 3px solid var(--fx-or) !important;
  outline-offset: 2px !important;
  box-shadow: 0 0 0 2px var(--fx-nuit), 0 0 12px 4px rgba(248, 181, 33, .45) !important;
}
html:not([data-anim="none"]) :focus-visible { transition: box-shadow var(--fx-d-fast) linear; }
```

```js
/* ===== LOT 1 : fin ===== */
```

#### Contrôles du lot 1

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 (section 5) | Voir section 5 |
| Passer d'un onglet à l'autre 20 fois d'affilée à la souris, au clavier et à la manette ne retarde jamais le clic suivant et laisse la zone dans son état final | Enchaîner rapidement ; 300 ms après, `getComputedStyle(zone).opacity === "1"` et `zone.className` ne contient plus `fx-tab-in` |
| Replier / déplier une section 20 fois de suite laisse le corps intact | Après 400 ms : `getComputedStyle(corps).clipPath === "none"`, pas de classe `fx-unfolding`, pas de propriété `--fx-*` restante dans `style` |
| Le focus tabulé fait le tour **de tout l'écran** avec un anneau visible sur le parchemin et sur le fond bleu nuit | Parcourir chaque écran avec Tab ; puis à la manette (le code manette appelle `Fx.setInput('pad')`) |
| Aucun bouton n'est décalé de façon permanente ou ne change de taille de mise en page | Comparer des captures avant / après au pixel près, hors zone survolée |
| Le triangle de chaque section ne s'affiche **qu'une fois** | Inspection visuelle sur chaque écran à sections pliables |
| Les `<details>` ne s'animent pas au chargement ni au changement d'onglet | Charger Studio et Tests : aucune révélation animée avant le premier clic |

---

### Lot 2 — Retours d'état (indispensables)

**Dépend de** : lot 0. **Livre** : V1, V2, M1, M2, A2.

#### V1 — Validation : coche tracée + lueur

- **Déclencheur** : `Fx.ok(el)` après une action réussie (ex. « Ça marche » enregistré, test validé).
- **Cible** : l'élément concerné (bouton, ligne, carte) — il reçoit un calque. La coche apparaît dans son coin supérieur droit.
- **Complètes / Discrètes** : lueur dorée de 400 ms + coche qui se trace (300 ms) avec léger rebond. **Aucune** : la coche apparaît instantanément et disparaît après 1,4 s ; pas de lueur. Dans tous les modes, un lecteur d'écran n'est pas concerné (élément décoratif) : l'action réussie doit déjà avoir son propre retour textuel dans l'appli.

```css
/* V1 : coche */
.fx-check { position: absolute; right: -7px; top: -7px; width: 18px; height: 18px; overflow: visible; }
.fx-check circle { fill: var(--fx-or); stroke: var(--fx-nuit); stroke-width: 1; }
.fx-check path { fill: none; stroke: var(--fx-nuit); stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 18; stroke-dashoffset: 0; }
html:not([data-anim="none"]) .fx-check { animation: fx-pop var(--fx-d-slow) var(--fx-ease-spring) backwards; }
html:not([data-anim="none"]) .fx-check path { animation: fx-draw 300ms var(--fx-ease-out) 100ms backwards; }
```

#### V2 — Erreur : secousse + liseré rouge brique fixe

- **Déclencheur** : `Fx.error(el)` ; le liseré reste jusqu'à `Fx.clearError(el)` (à appeler quand l'utilisateur corrige ou réussit).
- **Complètes / Discrètes** : secousse horizontale de 3 px en 300 ms + liseré. **Aucune** : liseré seul (état fixe).

```css
/* V2 */
[data-fx-error="true"] > .fx-layer > .fx-ring { --fx-ring-color: var(--fx-brique); opacity: 1; }
html:not([data-anim="none"]) .fx-shake-go { animation: fx-shake 300ms var(--fx-ease-out); }
```

#### M1 — Nouveau message : glisse + fond or qui s'estompe

- **Déclencheur** : `Fx.message(el)` pour un message **arrivé en direct** ; **jamais** pour l'historique chargé d'un coup. **Cible** : l'élément du message, qui doit être un bloc (`display: block` ou `flex`).
- **Complètes / Discrètes** : glisse de 12 px en 200 ms, fond or qui s'estompe sur 1,2 s. **Aucune** : message simplement ajouté (le fond or n'est pas montré).

```css
/* M1 */
html:not([data-anim="none"]) .fx-msg-go { animation: fx-msg-in 200ms var(--fx-ease-out) backwards; }
```

#### M2 — Pastille rouge qui apparaît avec rebond

- **Déclencheur** : `Fx.badge(pastille)` quand elle apparaît ou que son compteur augmente. **Cible** : rôle `badge`.
- **Complètes / Discrètes** : rebond de 300 ms (échelle 0,3 → 1,2 → 1). **Aucune** : apparition instantanée.

```css
/* M2 */
html:not([data-anim="none"]) .fx-pop-go { animation: fx-pop 300ms var(--fx-ease-spring) backwards; }
```

#### A2 — Pouls discret du point de statut

- **Déclencheur** : `Fx.agentState(...)` pose `data-agent-state="working"` sur le point de statut (liste de droite, écran Équipe) et sur l'icône de barre latérale concernée.
- **Cibles** : rôle `statusDot` ; rôle `navIcon` (son point `.fx-dot`).
- **Complètes** : le point pulse (échelle 1 → 1,35, 2 s), **seulement s'il est visible à l'écran** (`fx-live`). **Discrètes / Aucune** : pas de pulsation ; sur l'icône de barre latérale, le petit point or reste affiché (état fixe) ; sur la liste, le point garde sa couleur et le **texte « travaille / attend »** (déjà présent) porte l'information. **Ne supprime jamais ce texte.**

```css
/* A2 */
.fx-nav-icon[data-agent-state="working"] > .fx-layer > .fx-dot { opacity: 1; }
html[data-anim="full"] .fx-status-dot[data-agent-state="working"].fx-live { animation: fx-pulse 2s var(--fx-ease-in-out) infinite; }
html[data-anim="full"] .fx-nav-icon[data-agent-state="working"].fx-live > .fx-layer > .fx-dot { animation: fx-pulse 2s var(--fx-ease-in-out) infinite; }
```

```js
/* ===== LOT 2 : début ===== */
/* V1 : coche */
Fx.check = function (el, linger) {
  if (!el) return;
  var layer = Fx.layer(el), old = layer.querySelector('.fx-check');
  if (old) old.remove();
  var s = document.createElementNS(SVGNS, 'svg');
  s.setAttribute('class', 'fx-check'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
  s.innerHTML = '<circle cx="12" cy="12" r="11"/><path d="M6.5 12.5l3.8 3.8 7.2-7.6"/>';
  layer.appendChild(s);
  setTimeout(function () { s.remove(); }, linger || 1400);
};
Fx.ok = function (el) { Fx.flash(el, { ms: 400 }); Fx.check(el, 1400); };

/* V2 */
Fx.error = function (el) { if (!el) return; Fx.layer(el); el.setAttribute('data-fx-error', 'true'); Fx.play(el, 'fx-shake-go', 300); };
Fx.clearError = function (el) { if (el) el.removeAttribute('data-fx-error'); };

/* M1 (M5 s'y ajoute au lot 6 via data-urgent) */
Fx.message = function (el, o) {
  if (!el) return;
  o = o || {};
  if (o.urgent) el.setAttribute('data-urgent', 'true');
  Fx.flash(el, { out: true, flat: true, ms: 1200 });
  Fx.play(el, 'fx-msg-go', o.urgent ? 400 : 200);
};

/* M2 (le lot 5 enrichit Fx.badge pour N1) */
Fx.pop = function (el) { Fx.play(el, 'fx-pop-go', 300); };
Fx.badge = function (el) { if (el) { Fx.layer(el); Fx.pop(el); } };

/* A2 + socle des états d'agent (les lots 4 et 6 s'y accrochent) */
Fx._deferred = new Map();
Fx.agentState = function (els, state, o) {
  o = o || {};
  var list = (els && els.nodeType) ? [els] : Array.prototype.slice.call(els || []);
  if (Fx._lock && !o.demo) { list.forEach(function (el) { Fx._deferred.set(el, [state, o]); }); return; }   // démo en cours (lot 6)
  list.forEach(function (el) {
    var prev = el.getAttribute('data-agent-state');
    if (prev === state) return;
    el.setAttribute('data-agent-state', state);
    Fx.watchLoop(el, state === 'working');
    if (el.classList.contains('fx-nav-icon') || el.classList.contains('fx-agent-card')) Fx.layer(el);
    if (!o.silent && Fx.mode() !== 'none') Fx.hooks.agentState.forEach(function (h) { h(el, prev, state, o); });
  });
};
Fx.flushDeferred = function () { var m = Fx._deferred; Fx._deferred = new Map(); m.forEach(function (v, el) { Fx.agentState(el, v[0], v[1]); }); };
/* ===== LOT 2 : fin ===== */
```

#### Contrôles du lot 2

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 | Section 5 |
| `Fx.ok` / `Fx.error` ne changent ni le focus ni la taille de l'élément | `Fx.debug.watch(2000)` pendant l'appel ; comparer `getBoundingClientRect()` avant / après |
| Le liseré d'erreur **persiste** après la secousse et disparaît avec `clearError` | Appeler `Fx.error(el)` puis attendre 2 s : `data-fx-error="true"` et anneau visibles |
| Un historique de 50 messages chargé d'un coup n'anime rien | Ouvrir une conversation existante : aucun élément `fx-msg-go` |
| Un message en direct ne fait pas défiler la page | `Fx.debug.watch(3000)` pendant l'arrivée : `debordementMaxPx` 0 |
| Écran sans agent qui travaille : zéro boucle | Mode « complètes », attendre 10 s sans toucher : `Fx.debug.running()` renvoie 0 |
| Un agent qui travaille hors écran ou dans un onglet non affiché ne pulse pas | Mettre `working` sur un point d'un autre écran : pas de classe `fx-live`, `Fx.debug.running()` n'augmente pas |
| La liste des agents garde son texte « travaille / attend » dans les trois modes | Inspection visuelle |

---

### Lot 3 — Souhaitables d'usage

**Dépend de** : lots 0 à 2. **Livre** : H3, H4, T4, P3, M3, M4, V3, V4, N2, N3.

#### H3 — Carte de jeu : élévation + lueur

- **Déclencheur** : survol ou focus à l'intérieur de la carte. **Cible** : rôle `card`.
- **Complètes / Discrètes** : montée de 2 px et halo en 150 ms. **Aucune** : halo fixe, pas de montée.

```css
/* H3 */
.fx-card:is(:hover, :focus-within) > .fx-layer > .fx-halo { opacity: .6; }
html:not([data-anim="none"]) .fx-card { transition: transform var(--fx-d-base) var(--fx-ease-out); }
html:not([data-anim="none"]) .fx-card:is(:hover, :focus-within) { transform: translateY(-2px); }
```

#### H4 — Icône de barre latérale : lueur douce

- **Déclencheur** : survol / focus clavier ou manette. **Cible** : rôle `navIcon`. **Complètes / Discrètes** : halo à 55 % en 120 ms. **Aucune** : halo fixe.

```css
/* H4 (T2 reste plus fort : l'icône active passe à 100 %) */
.fx-nav-icon:is(:hover, :focus-visible) > .fx-layer > .fx-halo { opacity: .55; }
.fx-nav-icon[data-active="true"]:is(:hover, :focus-visible) > .fx-layer > .fx-halo { opacity: 1; }
```

#### T4 — Pastille « Écran 1–4 » active qui glisse

- **Déclencheur** : `Fx.pill(barre, pastilleActive)` (la pastille active existante garde son style ; un cadre doré glisse vers elle). **Complètes / Discrètes** : glissement en 160 ms. **Aucune** : le cadre saute.

```css
/* T4 */
.fx-slider { position: absolute; left: 0; top: 0; pointer-events: none; z-index: 2; border-radius: 4px;
  box-shadow: 0 0 0 2px var(--fx-or), 0 0 8px 1px var(--fx-braise); }
html:not([data-anim="none"]) .fx-slider { transition: transform var(--fx-d-base) var(--fx-ease-out); }
```

#### P3 — « Tout replier / Tout déplier » avec décalage

- **Déclencheur** : `Fx.foldAll(...)` pour les sections custom (les `<details>` sont déjà décalés dans le lot 1). Décalage de 30 ms par section, 6 au plus (180 ms max). Le **repli** est instantané. **Complètes** : décalage actif. **Discrètes / Aucune** : toutes les sections s'ouvrent en même temps (en « aucune », sans animation).

#### M3 — Un agent attend une réponse

- **Déclencheur** : `Fx.attention(icône, true)`, retiré par `Fx.attention(icône, false)` quand l'utilisateur a répondu. Ne rejoue pas si déjà actif.
- **Complètes** : l'icône bat 3 fois (800 ms chacune, 2,4 s en tout), puis garde un **anneau fixe**. **Discrètes / Aucune** : anneau fixe seul. Jamais de boucle infinie.

```css
/* M3 */
.fx-nav-icon[data-attention="true"] > .fx-layer > .fx-ring { opacity: 1; }
html[data-anim="full"] .fx-beat-go { animation: fx-beat 800ms var(--fx-ease-in-out) 3; }
```

#### M4 — Bouton « Envoyer » : éclat bref

- **Déclencheur** : clic sur le rôle `sendBtn` (écouteur automatique en phase de capture, qui **n'interfère pas** avec le gestionnaire existant). **Complètes / Discrètes** : éclat de 200 ms. **Aucune** : rien.

#### V3 — Barre d'étapes qui se remplit

- **Déclencheur** : `Fx.step(barre, n)` : les `n` premiers segments se remplissent d'or. **Complètes / Discrètes** : remplissage de gauche à droite en 350 ms. **Aucune** : remplissage instantané (état fixe). Le numéro de chaque segment reste lisible (le remplissage est à 60 % d'opacité).

```css
/* V3 */
.fx-step-seg > .fx-layer > .fx-flash { background: var(--fx-or); transform: scaleX(0); transform-origin: left center; }
.fx-step-seg[data-done="true"] > .fx-layer > .fx-flash { opacity: .6; transform: scaleX(1); }
html:not([data-anim="none"]) .fx-step-seg > .fx-layer > .fx-flash { transition: transform 350ms var(--fx-ease-out), opacity 350ms var(--fx-ease-out); }
```

#### V4 — « Actualiser » : icône qui tourne pendant la requête

- **Déclencheur** : `Fx.busy(lien, true)` au début de la requête, `Fx.busy(lien, false)` à la fin (et un garde-fou coupe tout seul au bout de 30 s). **Complètes / Discrètes** : le symbole ↻ tourne en 900 ms par tour **tant que la requête dure**. **Aucune** : ↻ immobile ; `aria-busy="true"` indique le chargement.

```css
/* V4 */
.fx-spinner { display: inline-block; margin-right: .35em; }
html:not([data-anim="none"]) .is-busy > .fx-spinner { animation: fx-spin 900ms linear infinite; }
```

#### N2 — Nouvel élément : liseré or qui s'estompe

- **Déclencheur** : `Fx.newItem(el)` quand l'appli sait qu'un élément est nouveau (carte, clip, document). **Complètes / Discrètes** : anneau or qui passe de 100 % à 55 % en 4 s, puis reste à 55 % tant que l'élément n'est pas vu. **Aucune** : anneau fixe à 55 %.

#### N3 — La marque « nouveau » se retire une fois vue

- **Déclencheur** : survol ou focus de l'élément (écouteurs actifs 600 ms après N2, pour ne pas « voir » un élément sous un curseur immobile). **Complètes / Discrètes** : fondu de 250 ms. **Aucune** : retrait instantané.
- La persistance de l'état « nouveau » entre deux sessions n'est **pas** gérée par ce plan (voir 6).

```css
/* N2 + N3 */
.fx-card[data-new="true"] > .fx-layer > .fx-ring,
[data-new="true"] > .fx-layer > .fx-ring { opacity: .55; }
html:not([data-anim="none"]) [data-new="true"].fx-new-go > .fx-layer > .fx-ring { animation: fx-new-settle 4s var(--fx-ease-out) backwards; }
[data-new="seen"] > .fx-layer > .fx-ring { opacity: 0; }
html:not([data-anim="none"]) [data-new="seen"] > .fx-layer > .fx-ring { transition: opacity 250ms var(--fx-ease-out); }
```

```js
/* ===== LOT 3 : début ===== */
/* P3 : sections custom */
Fx.foldAll = function (items, open) {
  items.forEach(function (it, i) {
    Fx.fold(it.body, open, { arrow: it.arrow, top: it.top || 0, delay: (open && Fx.mode() === 'full') ? Math.min(i, 5) * 30 : 0 });
  });
};

/* T4 */
Fx.pill = function (bar, active) {
  if (!bar || !active) return;
  if (getComputedStyle(bar).position === 'static') bar.classList.add('fx-rel');
  var s = bar.querySelector(':scope > .fx-slider'), first = false;
  if (!s) { s = document.createElement('span'); s.className = 'fx-slider'; s.setAttribute('aria-hidden', 'true'); bar.appendChild(s); first = true; }
  if (first) s.style.transition = 'none';
  s.style.width = active.offsetWidth + 'px';
  s.style.height = active.offsetHeight + 'px';
  s.style.transform = 'translate(' + active.offsetLeft + 'px,' + active.offsetTop + 'px)';
  if (first) { void s.offsetWidth; s.style.transition = ''; }
};

/* M3 */
Fx.attention = function (icon, on) {
  if (!icon) return;
  if (on) {
    if (icon.getAttribute('data-attention') === 'true') return;
    Fx.layer(icon); icon.setAttribute('data-attention', 'true'); Fx.play(icon, 'fx-beat-go', 2400);
  } else icon.removeAttribute('data-attention');
};

/* M4 : écouteur automatique, ne gêne pas le clic */
document.addEventListener('click', function (e) {
  var r = ROLES.sendBtn;
  if (!r.sel || !e.target.closest) return;
  var b = e.target.closest(r.sel);
  if (b) Fx.flash(b, { ms: 200 });
}, true);

/* V3 */
Fx.step = function (bar, n) {
  if (!bar || !ROLES.stepSeg.sel) return;
  Array.prototype.forEach.call(bar.querySelectorAll(ROLES.stepSeg.sel), function (s, i) {
    Fx.layer(s); s.setAttribute('data-done', i < n ? 'true' : 'false');
  });
};

/* V4 */
Fx.busy = function (el, on) {
  if (!el) return;
  var sp = el.querySelector(':scope > .fx-spinner');
  clearTimeout(el._fxBusy);
  if (on) {
    el.setAttribute('aria-busy', 'true'); el.classList.add('is-busy');
    if (!sp) { sp = document.createElement('span'); sp.className = 'fx-spinner'; sp.setAttribute('aria-hidden', 'true'); sp.textContent = '↻'; el.insertBefore(sp, el.firstChild); }
    el._fxBusy = setTimeout(function () { Fx.busy(el, false); }, 30000);
  } else {
    el.removeAttribute('aria-busy'); el.classList.remove('is-busy'); if (sp) sp.remove();
  }
};

/* N2 + N3 */
Fx.seen = function (el) {
  if (!el || el.getAttribute('data-new') !== 'true') return;
  el.setAttribute('data-new', 'seen');
  setTimeout(function () { if (el.getAttribute('data-new') === 'seen') el.removeAttribute('data-new'); }, 300);
};
Fx.newItem = function (el) {
  if (!el) return;
  Fx.layer(el); el.setAttribute('data-new', 'true'); Fx.play(el, 'fx-new-go', 4000);
  var seen = function () { el.removeEventListener('pointerenter', seen); el.removeEventListener('focusin', seen); Fx.seen(el); };
  setTimeout(function () { el.addEventListener('pointerenter', seen); el.addEventListener('focusin', seen); }, 600);
};
/* ===== LOT 3 : fin ===== */
```

#### Contrôles du lot 3

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 | Section 5 |
| La carte survolée ne gêne pas le clic sur « Lancer » / « Tester » (la montée de 2 px ne déplace pas la cible au point de la manquer) | Cliquer au bord inférieur des boutons d'une carte en survol ; à la manette, appuyer sur A dès que la carte reçoit le focus |
| Les cartes de la grille ne se chevauchent pas et ne provoquent pas de défilement en montant | `Fx.debug.watch(3000)` en survolant chaque carte : `debordementMaxPx` 0 |
| Le cadre doré de T4 est sur la bonne pastille après chaque changement d'écran et après un redimensionnement de fenêtre | Changer d'écran 1→4, redimensionner, rechanger |
| `Fx.attention(icône, true)` appelé 5 fois de suite ne rejoue pas les battements | Observer : une seule série de 3 battements |
| `Fx.busy` s'arrête seul au bout de 30 s si la fin n'est pas signalée ; `aria-busy` retiré | Lancer `Fx.busy(lien, true)` sans fin ; vérifier à 31 s |
| L'élément « nouveau » garde son anneau tant qu'il n'a pas été survolé ou focalisé, et le perd **immédiatement** après | Créer un élément nouveau, attendre 10 s, puis le survoler |
| Mode « aucune » : la barre d'étapes saute sans transition et reste lisible | Basculer le mode et appeler `Fx.step` |

---

### Lot 4 — Monde des agents

**Dépend de** : lots 0 à 2. **Pré-requis** : les cartes d'agents sont des éléments DOM ou SVG (question de 3.7). **Livre** : A1, A4, A5, A7.

#### A1 — Braise vivante

- **Déclencheur** : `Fx.agentState(carte, 'working')` pose `data-agent-state="working"`.
- **Cible** : rôle `agentCard` (halo du calque).
- **Complètes** : le halo doré monte et descend (opacité 35 % ↔ 90 %, 3,5 s), **seulement quand la carte est visible à l'écran** (`fx-live`) et l'onglet du navigateur visible. **Discrètes / Aucune** : halo fixe à 55 % tant que l'agent travaille (état fixe).

```css
/* A1 */
.fx-agent-card[data-agent-state="working"] > .fx-layer > .fx-halo { opacity: .55; }
html[data-anim="full"] .fx-agent-card[data-agent-state="working"].fx-live > .fx-layer > .fx-halo { animation: fx-breathe 3.5s var(--fx-ease-in-out) infinite; }
```

#### A4 — Démarrage : la carte s'allume d'un coup

- **Déclencheur** : transition vers `working`. **Complètes / Discrètes** : éclat de 400 ms, puis la braise (A1) prend le relais. **Aucune** : halo fixe immédiat.

#### A5 — Fin normale : lueur éteinte + coche

- **Déclencheur** : transition `working` → `done` **sans** `important`. **Complètes / Discrètes** : le halo s'éteint en 600 ms et une petite coche apparaît 1,4 s. **Aucune** : halo retiré, coche visible 1,4 s sans animation.

#### A7 — Passage à « attend » : la braise s'éteint

- **Déclencheur** : transition `working` → `waiting` (ou `idle`). **Complètes / Discrètes** : le halo s'éteint en 300 ms. **Aucune** : retrait instantané.

```css
/* A5 + A7 : extinction douce du halo (durée dans --fx-ember-ms) */
html:not([data-anim="none"]) .fx-ember-go > .fx-layer > .fx-halo { animation: fx-ember-out var(--fx-ember-ms, 300ms) var(--fx-ease-out) both; }
```

```js
/* ===== LOT 4 : début ===== */
Fx.emberOut = function (el, ms) {
  el.style.setProperty('--fx-ember-ms', ms + 'ms');
  Fx.play(el, 'fx-ember-go', ms);
};
Fx.hooks.agentState.push(function (el, prev, next, o) {
  if (!el.classList.contains('fx-agent-card')) return;
  if (next === 'working') { Fx.flash(el, { ms: 400 }); return; }                              // A4
  if (prev !== 'working') return;
  if (next === 'done' && o.important && Fx.milestone && Fx.milestone(el)) return;           // A6 (lot 5) prend la main
  Fx.emberOut(el, next === 'done' ? 600 : 300);                                              // A5 : 600 ms ; A7 : 300 ms
  if (next === 'done') Fx.check(el, 1400);                                                   // A5 : coche
});
/* ===== LOT 4 : fin ===== */
```

#### Contrôles du lot 4

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 | Section 5 |
| Avec 8 agents « travaille » visibles : 60 images par seconde | Performance DevTools, ralentissement CPU ×4, 5 s : au moins 55 images/s |
| Faire défiler (pan / zoom) le monde des agents ne bloque ni ne ralentit la navigation à la manette | Gâchettes (zoom) et stick pendant que 8 braises tournent |
| Une carte sortie de l'écran (panoramique) cesse de respirer | Panoramique : sa classe `fx-live` disparaît ; `Fx.debug.running()` diminue |
| Un rafraîchissement du DOM de l'Orchestrateur qui réapplique `working` avec `silent: true` **ne rejoue pas** l'éclat A4 ni A5 | Surveiller 30 s ; aucun `fx-go-pulse` en dehors des vrais changements |
| Plus de 16 agents « travaille » : au plus 16 boucles | `document.querySelectorAll('.fx-live').length <= 16` |
| `done` puis `working` en moins de 600 ms ne laisse ni halo coincé ni coche en double | Appeler les deux états à la suite ; état final correct |
| Mode « discrètes » : halo fixe sans respiration ; mode « aucune » : idem, sans transition | Basculer et observer |

---

### Lot 5 — Moments spectaculaires

**Dépend de** : lots 0 à 4. **Livre** : O1, O2, O3, N1, A6. **Règles communes** : chacun ne se joue qu'une fois par événement réel, avec un délai minimal de 60 s avant rejeu, jamais deux en même temps (file d'attente), interrompu par n'importe quelle touche, clic ou bouton de manette, sans jamais bloquer une action (aucun calque ne reçoit d'événements). Ces règles sont déjà portées par `Fx.spec` (3.6).

#### O1 + O2 + O3 — Ouverture de l'application (2,5 s)

- **Déclencheur** : au **premier chargement de la session du navigateur** (clé `sessionStorage` `cstudio.intro.done`) ; pas à chaque rechargement dans la même session. Le mode doit être « complètes ».
- **Chronologie** (0 = chargement du DOM) :
  - 0 – 0,9 s : rideau bleu nuit ; la lune et le logo (copie du rôle `logo`) apparaissent au centre en grand, avec une lueur dorée qui respire (O1).
  - 0,9 – 1,5 s : le rideau s'efface ; le logo glisse à sa place dans l'en-tête puis se fond dans le vrai logo (O1) ; les cadres et filets de chaque `panel` se tracent à l'encre dorée (1,2 s, O2).
  - À partir de 0,9 s : les panneaux (barre latérale, zone centrale, chat) apparaissent en cascade, avec 80 ms de décalage (O3).
- **Discrètes** : l'application apparaît en un fondu de 160 ms, une fois par session. **Aucune** : aucun rideau, affichage direct.
- **Interruption** : n'importe quelle touche, clic ou bouton de manette termine tout de suite l'ouverture (les actions de l'utilisateur ne sont pas avalées).
- **Sans le rôle `logo`** : rideau, lueur et cascade seulement.
- **Sécurité** : un garde-fou retire le rideau au bout de 3,5 s même si le script échoue.

```css
/* O1 : rideau (présent dès le premier affichage grâce à la classe posée par le JS en <head>) */
html.fx-intro-pending::before { content: ""; position: fixed; inset: 0; background: var(--fx-nuit, #011a37); z-index: 2147482999; pointer-events: none; }
html.fx-intro-run::before { animation: fx-curtain-out 600ms linear 900ms forwards; }
.fx-intro-halo { position: fixed; left: 50%; top: 50%; width: 46vmin; height: 46vmin; margin: -23vmin 0 0 -23vmin; border-radius: 50%; z-index: 2147483000; pointer-events: none;
  background: radial-gradient(closest-side, rgba(248, 181, 33, .55), transparent 75%); animation: fx-intro-halo 1800ms var(--fx-ease-out) both; }

/* O3 : cascade des panneaux (--fx-i = rang du panneau, posé par le JS) */
html.fx-intro-run .fx-panel { animation: fx-rise var(--fx-d-slow) var(--fx-ease-out) calc(900ms + var(--fx-i, 0) * 80ms) backwards; }

/* O2 : tracé à l'encre (aussi utilisé par D1) */
.fx-trace { position: absolute; left: 0; top: 0; pointer-events: none; overflow: visible; }
.fx-trace rect { fill: none; stroke: var(--fx-or); stroke-width: 2; stroke-dasharray: var(--fx-len); stroke-dashoffset: 0; }
html[data-anim="full"] .fx-trace rect { animation: fx-trace-draw var(--fx-trace-ms, 1200ms) var(--fx-ease-in-out) var(--fx-trace-delay, 0ms) backwards; }
html[data-anim="full"] .fx-trace { animation: fx-trace-fade 400ms linear calc(var(--fx-trace-ms, 1200ms) + var(--fx-trace-delay, 0ms)) forwards; }
```

```js
/* ===== LOT 5 : début ===== */
var KEY_INTRO = 'cstudio.intro.done';
var introPlayed = false;
try { introPlayed = sessionStorage.getItem(KEY_INTRO) === '1'; } catch (e) {}
if (Fx.mode() === 'full' && !introPlayed) {
  root.classList.add('fx-intro-pending');                       // rideau dès le premier affichage
  Fx._introGuard = setTimeout(function () { root.classList.remove('fx-intro-pending'); }, 3500);
}

/* O2 / D1 : tracé d'un cadre (el = élément cadré) */
Fx.trace = function (el, ms, delay) {
  if (!el || Fx.mode() !== 'full') return;
  var w = el.offsetWidth, h = el.offsetHeight;
  if (!w || !h) return;
  var svg = document.createElementNS(SVGNS, 'svg'), rect = document.createElementNS(SVGNS, 'rect');
  svg.setAttribute('class', 'fx-trace'); svg.setAttribute('width', w); svg.setAttribute('height', h);
  svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); svg.setAttribute('aria-hidden', 'true');
  rect.setAttribute('x', 1); rect.setAttribute('y', 1); rect.setAttribute('width', w - 2); rect.setAttribute('height', h - 2); rect.setAttribute('rx', 6);
  svg.appendChild(rect);
  svg.style.setProperty('--fx-len', Math.round(2 * (w + h)) + 'px');
  svg.style.setProperty('--fx-trace-ms', (ms || 1200) + 'ms');
  svg.style.setProperty('--fx-trace-delay', (delay || 0) + 'ms');
  Fx.layer(el).appendChild(svg);
  setTimeout(function () { svg.remove(); }, (ms || 1200) + (delay || 0) + 500);
};

/* O1 + O2 + O3 */
Fx.intro = function () {
  clearTimeout(Fx._introGuard);
  if (introPlayed) { root.classList.remove('fx-intro-pending'); return; }
  introPlayed = true;
  try { sessionStorage.setItem(KEY_INTRO, '1'); } catch (e) {}
  if (Fx.mode() === 'subtle') Fx.play(Fx.q('app'), 'fx-fade-go', 160);
  if (Fx.mode() !== 'full') { root.classList.remove('fx-intro-pending'); return; }
  Fx.spec('intro', function (done) {
    var nodes = [], anim = null, panels = Fx.qa('panel');
    root.classList.add('fx-intro-run');
    panels.forEach(function (p, i) { p.style.setProperty('--fx-i', i); Fx.trace(p, 1200, 900); });
    var halo = document.createElement('div');
    halo.className = 'fx-intro-halo'; halo.setAttribute('aria-hidden', 'true'); halo.setAttribute('data-fx-ignore', '');
    document.body.appendChild(halo); nodes.push(halo);
    var logo = Fx.q('logo'), r = logo ? logo.getBoundingClientRect() : null;
    if (r && r.width > 0) {
      var S = Math.min(2.4, (window.innerWidth * 0.5) / r.width);
      var tx = window.innerWidth / 2 - (r.left + r.width * S / 2), ty = window.innerHeight / 2 - (r.top + r.height * S / 2);
      var c = logo.cloneNode(true);
      c.removeAttribute('id');
      Array.prototype.forEach.call(c.querySelectorAll('[id]'), function (n) { n.removeAttribute('id'); });
      c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', ''); c.setAttribute('data-fx-ignore', '');
      c.style.cssText += ';position:fixed;margin:0;left:' + r.left + 'px;top:' + r.top + 'px;width:' + r.width + 'px;height:' + r.height + 'px;z-index:2147483001;pointer-events:none;transform-origin:0 0;';
      document.body.appendChild(c); nodes.push(c);
      var big = 'translate(' + tx + 'px,' + ty + 'px) scale(' + S + ')', home = 'translate(0,0) scale(1)';
      anim = c.animate([
        { transform: big, opacity: 0, offset: 0 },
        { transform: big, opacity: 1, offset: 0.34 },
        { transform: big, opacity: 1, offset: 0.40, easing: 'cubic-bezier(.65,0,.35,1)' },
        { transform: home, opacity: 1, offset: 0.66 },
        { transform: home, opacity: 0, offset: 0.78 },
        { transform: home, opacity: 0, offset: 1 }
      ], { duration: 2500, fill: 'both' });
    }
    var t = setTimeout(end, 2500);
    function end() {
      clearTimeout(t);
      if (anim) anim.cancel();
      nodes.forEach(function (n) { n.remove(); });
      panels.forEach(function (p) { p.style.removeProperty('--fx-i'); });
      Array.prototype.forEach.call(document.querySelectorAll('.fx-trace'), function (n) { n.remove(); });
      root.classList.remove('fx-intro-run', 'fx-intro-pending');
      done();
    }
    return end;
  }, { max: 4000, fallback: function () { root.classList.remove('fx-intro-pending'); } });
};
```

#### N1 — Pastille « nouveauté » qui s'embrase puis se calme

- **Déclencheur** : `Fx.badge(pastille, { discover: true, id })` pour une nouveauté **à découvrir** (pastille de la fusée, de « Titrage »). Réservé à ces cas : une simple notification garde M2.
- **Complètes** : le halo rouge-or s'embrase (1,5 s), puis reste stable et faible tant que l'écran n'a pas été vu. **Discrètes / Aucune** : halo faible fixe seulement. `Fx.badgeSeen(pastille)` retire le halo (fondu de 250 ms hors « aucune »).

```css
/* N1 */
.fx-badge[data-discover="true"] > .fx-layer > .fx-halo { --fx-glow: var(--fx-brique-lueur); opacity: .45; }
html[data-anim="full"] .fx-badge-burst > .fx-layer > .fx-halo { animation: fx-burst 1500ms var(--fx-ease-out); }
```

```js
var baseBadge = Fx.badge;
Fx.badge = function (el, o) {
  baseBadge(el);
  if (!el || !(o && o.discover)) return;
  el.setAttribute('data-discover', 'true');
  Fx.spec('badge:' + (o.id || 'x'), function (done) {
    el.classList.add('fx-badge-burst');
    var t = setTimeout(end, 1500);
    function end() { clearTimeout(t); el.classList.remove('fx-badge-burst'); done(); }
    return end;
  });
};
Fx.badgeSeen = function (el) { if (el) el.removeAttribute('data-discover'); };
```

#### A6 — Fin importante : étincelles montantes + halo

- **Déclencheur** : `Fx.agentState(carte, 'done', { important: true })` (tranche livrée, jeu prêt à tester). **Cible** : rôle `agentCard`.
- **Complètes** : 14 étincelles montent depuis la carte et un halo éclate (2 s). **Discrètes / Aucune, ou rejeu avant 60 s, ou autre moment spectaculaire en cours** : repli sur A5 (halo éteint + coche).

```css
/* A6 */
.fx-layer > .fx-spark { position: absolute; bottom: 30%; width: 4px; height: 4px; border-radius: 50%; pointer-events: none;
  background: var(--fx-or-clair); box-shadow: 0 0 6px 1px var(--fx-or); }
html[data-anim="full"] .fx-layer > .fx-spark { animation: fx-spark var(--sd, 1500ms) var(--fx-ease-out) var(--sdel, 0ms) both; }
html[data-anim="full"] .fx-milestone > .fx-layer > .fx-halo { animation: fx-burst 2000ms var(--fx-ease-out); }
```

```js
function milestoneNow(card, done) {
  var layer = Fx.layer(card), sparks = [], i, s;
  card.classList.add('fx-milestone');
  for (i = 0; i < 14; i++) {
    s = document.createElement('b');
    s.className = 'fx-spark';
    s.style.left = (10 + Math.random() * 80) + '%';
    s.style.setProperty('--sx', Math.round(Math.random() * 80 - 40) + 'px');
    s.style.setProperty('--sd', Math.round(1100 + Math.random() * 600) + 'ms');
    s.style.setProperty('--sdel', Math.round(Math.random() * 400) + 'ms');
    layer.appendChild(s); sparks.push(s);
  }
  var t = setTimeout(end, 2000);
  function end() { clearTimeout(t); card.classList.remove('fx-milestone'); sparks.forEach(function (n) { n.remove(); }); if (done) done(); }
  return end;
}
Fx.milestone = function (card) {
  if (Fx.mode() === 'full' && Fx._lock) { milestoneNow(card); return true; }     // pendant la démo D2 (déjà dans un moment spectaculaire)
  Fx.spec('milestone', function (done) { return milestoneNow(card, done); },
    { fallback: function () { Fx.emberOut(card, 600); Fx.check(card, 1400); } });
  return true;                                                                  // « géré » : le hook du lot 4 ne rejoue pas A5
};
/* ===== LOT 5 : fin ===== */
```

#### Contrôles du lot 5

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 | Section 5 |
| Appuyer sur une touche, cliquer ou presser un bouton de manette pendant l'ouverture la termine **sans** perdre l'action (le clic atteint son bouton, la touche s'écrit) | Lancer l'appli, cliquer sur une icône dès 0,5 s : l'onglet s'ouvre et l'ouverture s'arrête |
| L'ouverture ne se rejoue pas au rechargement dans la même session, mais se rejoue dans une nouvelle fenêtre | Recharger ; ouvrir une fenêtre neuve |
| Le rideau ne reste **jamais** : même avec le JS en erreur, il disparaît en 3,5 s | Provoquer une erreur dans `Fx.intro` (ex. renvoyer une exception) et chronométrer |
| Le logo cloné atterrit exactement sur le vrai logo (pas de saut visible) | Capture à 1,6 s ; superposer |
| Le focus clavier est identique avant et après l'ouverture | `document.activeElement` avant / après ; aucun `focusin` pendant (`Fx.debug.watch(3500)`) |
| Un moment spectaculaire à la fois | Déclencher A6 et N1 ensemble : le second attend la fin du premier |
| Rejouer A6 dans les 60 s donne le repli A5, pas deux étincelles | Deux `Fx.agentState(…, 'done', { important: true })` à 10 s d'écart |
| Hors « complètes », aucun spectaculaire ne joue | Basculer le mode ; `Fx.debug.running()` reste 0 hors boucle |
| Aucune étincelle ni trace ne reste dans le DOM après 3 s | `document.querySelectorAll('.fx-spark, .fx-trace').length === 0` |

---

### Lot 6 — Bonus décoratifs

**Dépend de** : lots 0 à 5. Chaque élément est livrable seul (T3, M5 et A3 dépendent du lot 2 ou 4 ; D1 du lot 5 ; D2 des lots 4, 5 et A3).

#### T3 — Bandeau de titre révélé de gauche à droite

- **Déclencheur** : `Fx.tab(…, bandeau)` appelle `Fx.brush(bandeau)`. **Complètes** : révélation de gauche à droite en 300 ms. **Discrètes / Aucune** : affichage direct.

```css
/* T3 */
html[data-anim="full"] .fx-brush-go { animation: fx-brush-in 300ms var(--fx-ease-out) backwards; }
```

#### M5 — Message « Urgent » : liseré rouge brique

- **Déclencheur** : `Fx.message(el, { urgent: true })` (pose déjà `data-urgent`). **Complètes** : entrée de 400 ms par la gauche. **Discrètes / Aucune** : entrée normale de M1 / aucune ; le liseré est fixe dans tous les modes.

```css
/* M5 */
[data-urgent="true"] { box-shadow: inset 3px 0 0 var(--fx-brique); }
html[data-anim="full"] [data-urgent="true"].fx-msg-go { animation: fx-msg-urgent-in 400ms var(--fx-ease-out) backwards; }
```

#### A3 — Liens en pointillés qui défilent

- **Déclencheur** : `Fx.flowLinks([liens actifs])` (jusqu'à 4). **Cibles** : traits SVG des tâches confiées. ⟦À RENSEIGNER : le `stroke-dasharray` actuel des pointillés et le **sens** des traits (de qui délègue vers qui reçoit) ; si le sens est inversé, ajouter `animation-direction: reverse`⟧.
- **Complètes** : les tirets avancent vers l'agent receveur (1,5 s par cycle), seulement sur les liens actifs et visibles. **Discrètes / Aucune** : le lien actif est simplement coloré en or, sans mouvement.

```css
/* A3 : ⟦À RENSEIGNER : régler --fx-dash et --fx-dash-period (somme des deux nombres) sur le pointillé existant⟧ */
.fx-flow { stroke: var(--fx-or); stroke-opacity: 1; }
html[data-anim="full"] .fx-flow.fx-live { stroke-dasharray: var(--fx-dash, 6 6); animation: fx-flow 1.5s linear infinite; }
```

#### D1 — Premier lancement d'un jeu

- **Déclencheur** : `Fx.launch(carte, idDuJeu, boutonLancer)` — **uniquement le tout premier lancement de ce jeu** (mémorisé dans `localStorage`, clé `cstudio.launched`). L'appel ne retarde **jamais** le lancement lui-même.
- **Complètes** : le cadre de la carte se trace, la carte s'éclaire, le bouton rayonne (2 s). **Discrètes / Aucune / rejeu trop rapproché** : éclat simple de 600 ms (discrètes) ou rien (aucune).

```css
/* D1 */
html[data-anim="full"] .fx-launching > .fx-layer > .fx-halo { animation: fx-burst 2000ms var(--fx-ease-out); }
html[data-anim="full"] .fx-launching > .fx-layer > .fx-flash { animation: fx-flash-pulse 1000ms var(--fx-ease-out); }
html[data-anim="full"] .fx-launching-btn > .fx-layer > .fx-ring { animation: fx-radiate 1200ms var(--fx-ease-out); }
```

#### D2 — Mode démo de l'Orchestrateur (8 à 10 s)

- **Déclencheur** : bouton « Démo » (à la demande uniquement, jamais automatique). `Fx.demo({ agents, links })` : les agents (cartes dans l'ordre de la séquence ; le dernier = agent de tête) s'activent un à un toutes les 0,8 s, chacun travaille 1,6 s ; le lien correspondant s'allume ; l'agent de tête finit par A6. À la fin ou à l'interruption, **les statuts réels sont restaurés** et les mises à jour reçues pendant la démo sont rejouées ensuite.
- **Complètes** : séquence complète. **Discrètes** : séquence avec les seuls effets courts (A4, A5), sans braise, sans pointillés animés, sans A6. **Aucune** : les statuts changent au même rythme, sans effet.
- **Rien n'est écrit sur le serveur** : la démo est purement visuelle.

```js
/* ===== LOT 6 : début ===== */
/* T3 */
Fx.brush = function (el) { Fx.play(el, 'fx-brush-go', 300); };

/* A3 */
var flowing = [];
Fx.flowLinks = function (els) {
  flowing.forEach(function (el) { el.classList.remove('fx-flow'); Fx.watchLoop(el, false); });
  flowing = (els || []).slice(0, 4);
  flowing.forEach(function (el) { el.classList.add('fx-flow'); Fx.watchLoop(el, true); });
};

/* D1 */
Fx.launch = function (card, id, btn) {
  var key = 'cstudio.launched', seen = {};
  try { seen = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) {}
  if (!card || seen[id]) return false;
  Fx.spec('launch:' + id, function (done) {
    seen[id] = 1; try { localStorage.setItem(key, JSON.stringify(seen)); } catch (e) {}
    Fx.layer(card); if (btn) Fx.layer(btn);
    card.classList.add('fx-launching'); if (btn) btn.classList.add('fx-launching-btn');
    Fx.trace(card, 1200, 0);
    var t = setTimeout(end, 2000);
    function end() { clearTimeout(t); card.classList.remove('fx-launching'); if (btn) btn.classList.remove('fx-launching-btn'); done(); }
    return end;
  }, { fallback: function () { Fx.flash(card, { ms: 600 }); } });
  return true;
};

/* D2 */
Fx.demo = function (cfg) {
  return Fx.spec('demo', function (done) {
    var agents = cfg.agents || [], links = cfg.links || [], timers = [], STEP = 800, WORK = 1600, T0 = 500;
    var snap = agents.map(function (a) { return a.getAttribute('data-agent-state'); });
    Fx._lock = true;
    function at(ms, fn) { timers.push(setTimeout(fn, ms)); }
    agents.forEach(function (a, i) {
      var start = T0 + i * STEP;
      at(start, function () { if (links[i]) Fx.flowLinks([links[i]]); Fx.agentState(a, 'working', { demo: true }); });
      at(start + WORK, function () { Fx.agentState(a, 'done', { demo: true, important: i === agents.length - 1 }); });
    });
    at(T0 + (agents.length - 1) * STEP + WORK + 2200, end);
    function end() {
      timers.forEach(clearTimeout);
      Fx.flowLinks([]);
      Array.prototype.forEach.call(document.querySelectorAll('.fx-spark'), function (n) { n.remove(); });
      Array.prototype.forEach.call(document.querySelectorAll('.fx-milestone'), function (n) { n.classList.remove('fx-milestone'); });
      agents.forEach(function (a, i) { Fx.agentState(a, snap[i] || 'idle', { demo: true, silent: true }); });
      Fx._lock = false;
      Fx.flushDeferred();
      done();
    }
    return end;
  }, { anyMode: true, cooldown: 5000, max: 15000 });
};
/* ===== LOT 6 : fin ===== */
```

#### Contrôles du lot 6

| Ce qui doit rester vrai | Comment vérifier |
|---|---|
| C1–C9 | Section 5 |
| Lancer un jeu pour la première fois ne retarde pas son démarrage (l'appel `Fx.launch` est placé **à côté** du lancement, pas avant) | Chronométrer le lancement avec et sans `Fx.launch` : écart nul |
| Le second lancement du même jeu ne joue rien de spectaculaire | Lancer deux fois |
| La démo restaure exactement les statuts d'avant | Noter les `data-agent-state` avant / après, y compris après interruption par une touche |
| Une mise à jour réelle reçue pendant la démo est appliquée à la fin | Appeler `Fx.agentState(carte, 'waiting')` pendant la démo ; vérifier le statut après |
| La démo est atteignable à la manette comme les autres boutons et ne vole pas le focus | Naviguer, valider ; `document.activeElement` inchangé pendant la démo |
| Au plus 4 liens animés en même temps, et ils s'arrêtent hors écran ou avec l'onglet masqué | Passer 6 liens à `flowLinks` : seuls les 4 premiers ont `fx-live` |
| T3 ne laisse pas de `clip-path` après 400 ms | `getComputedStyle(bandeau).clipPath === "none"` |

---

## 5. Contrôles communs (C1 à C9)

À exécuter à la fin de **chaque** lot, sur chacun des écrans touchés par le lot (voir 1.4), dans les trois modes. Ouvrir la console du navigateur ; l'outil `Fx.debug` est défini au lot 0.

| # | Ce qui doit rester vrai | Comment vérifier |
|---|---|---|
| **C1** | **Aucun défilement de page.** | Lancer `Fx.debug.watch(6000)` puis déclencher l'animation sans toucher à rien d'autre : `debordementMaxPx` doit valoir 0 (ou la valeur de base mesurée avant le lot). Contrôler aussi qu'aucune barre de défilement n'apparaît à l'œil. |
| **C2** | **Le focus ne bouge pas.** | Dans le même relevé : `changementsDeFocus: 0` et `focusInchange: true`. Vérifier aussi que le calque ajouté n'est pas atteignable à la tabulation (`Tab` n'y entre jamais). |
| **C3** | **Navigation à la manette intacte.** | Parcourir chaque écran à la manette pendant l'animation : l'ordre de navigation est identique à celui d'avant le lot ; un bouton pressé en pleine animation agit **immédiatement** ; la manette peut interrompre un moment spectaculaire. |
| **C4** | **Mode « aucune » vraiment immobile.** | Choisir « Aucune » ; `Fx.debug.running()` doit renvoyer 0 sur chaque écran et pendant chaque action ; chaque information reste lisible par sa forme statique (anneau, point, liseré, texte). |
| **C5** | **Mode « discrètes ».** | Choisir « Discrètes » : aucune boucle, aucun moment spectaculaire ; les transitions courtes subsistent ; `document.querySelectorAll('.fx-live').length` reste 0. |
| **C6** | **Écran inactif = immobile.** | En « complètes », ne rien toucher pendant 10 s sur un écran sans agent qui travaille : `Fx.debug.running()` renvoie 0. Avec des agents qui travaillent : seules les boucles A1, A2, A3 visibles tournent. |
| **C7** | **Onglet du navigateur masqué = pause.** | Changer d'onglet du navigateur 5 s, revenir : l'attribut `data-fx-hidden` est retiré au retour ; les boucles reprennent ; pendant l'absence (journaliser avec `document.addEventListener('visibilitychange', …)`), l'attribut était bien présent. |
| **C8** | **Préférence du système et mémorisation.** | DevTools → Rendering → « Emulate CSS prefers-reduced-motion: reduce » ; vider la clé `cstudio.animations` ; recharger : `data-anim="none"`. Choisir explicitement « Complètes » : le choix est conservé après rechargement et prime. |
| **C9** | **60 images par seconde.** | DevTools → Performance, ralentissement CPU ×4, enregistrer 5 s pendant l'animation : plus de 55 images par seconde, aucune tâche de plus de 50 ms. Pour chaque exception de la section 6, mesurer séparément. |



**Rapport de lot** : à la fin de chaque lot, l'agent écrit une courte note : lot livré, contrôles passés / échoués, rôles sans sélecteur (donc ignorés), mesures de C9, écarts constatés.

---

## 6. À décider et à mesurer

### À décider (par le propriétaire)

1. **Cartes du monde des agents : DOM / SVG ou `<canvas>` ?** Si canvas, A1, A3, A4, A6 ne s'appliquent pas tels quels : soit les dessiner dans le code de rendu, soit superposer des calques DOM positionnés par coordonnées (travail à chiffrer à part). A2 sur la liste de droite reste possible.
2. **`prefers-reduced-motion`** : le plan choisit « aucune » par défaut. Alternative : « discrètes ». Le choix explicite dans l'interrupteur prime dans tous les cas.
3. **T1 sans fondu de sortie** : l'ancien contenu disparaît immédiatement. Alternative (plus lourde, retarde l'accès) : fondu de sortie de 80 ms.
4. **Repli de section instantané** (seul le dépliage est animé), pour ne jamais retenir du contenu à l'écran.
5. **« Nouveau » (N2 / N3)** : l'état est-il connu côté serveur ou doit-il être mémorisé dans `localStorage` ? Et « vu » = survol ou focus, ou aussi « resté visible 3 s » ?
6. **Position de l'interrupteur** et du bouton « Démo ».
7. **Couleurs** : rouge brique `#b5432a` et or clair `#ffe08a` à valider sur le parchemin réel.
8. **Ouverture** : une fois par **session de navigateur** (choix actuel) ou à chaque démarrage du serveur Flask ?
9. **Annonce aux lecteurs d'écran** des changements de statut d'agent (zone `aria-live`) : hors périmètre de ce plan, à décider.
10. **Le mode démo D2 en « aucune »** : séquence d'états instantanés (choix actuel) ou bouton masqué ?
11. **Sons** : aucun dans ce plan.

### À mesurer (avant de généraliser)

1. **Exceptions à « transform / opacity seulement »** : `clip-path` (P1, T3), `stroke-dashoffset` (A3, O2, D1, coche), ombres portées de survol retirées au profit d'opacité de calque (vérifier qu'aucune ne reste), `box-shadow` d'anneau de focus. Contrôle : Performance + « Paint flashing » (DevTools → Rendering).
2. **Coût du `MutationObserver`** sur les écrans qui se rafraîchissent par scrutation (Orchestrateur, chat) : comparer le temps de rafraîchissement avant / après.
3. **Mode de masquage des onglets** : si les zones d'onglets inactifs sont masquées autrement que par `display: none` (ex. `visibility`, `opacity`, hors écran), l'`IntersectionObserver` ne les verra pas comme invisibles : relever la méthode et, si besoin, retirer `fx-live` à la main au changement d'onglet.
4. **Calques et `overflow: hidden`** : les halos coupés par un parent à `overflow: hidden` ; relever les cas, ajuster au cas par cas (ne jamais retirer le `overflow` existant sans accord).
5. **Contenu réécrit** (`textContent`, `innerHTML`) : les calques et classes `fx-*` des éléments réécrits sont perdus ; relever les endroits et brancher `Fx.scan(élément)` après chaque réécriture si nécessaire.
6. **Animations et transitions déjà présentes** dans `style.css` : le mode « aucune » les coupe aussi (règle globale). Les relever ; confirmer ou exclure chacune.
7. **Clone du logo (O1)** : si le logo est composé de plusieurs éléments positionnés, le clone peut se déformer hors de son conteneur ; vérifier à 100 %, 125 % et 150 % de zoom du système.
8. **Éléments `inline`** (certains messages) : un calque absolu a besoin d'un bloc ; relever les cas.
9. **Mise à l'échelle de l'affichage** (100 %, 125 %, 150 %) et ordinateur sans carte graphique dédiée.
10. **Contraste de l'anneau de focus** sur chaque fond de l'application (parchemin, bleu nuit, cartes, vidéos).
11. **Fréquence de rafraîchissement de l'Orchestrateur** : si elle est élevée, vérifier que `silent: true` évite bien tout rejeu d'effet.
12. **Nombre maximal réel** d'agents qui travaillent en même temps (le plan prévoit 16 boucles).

### Hors périmètre

Sons, particules sur canvas, modifications de la logique métier, tout élément absent du tableau de la section 2.
