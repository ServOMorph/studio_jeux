---
type: guide
description: Vitesses par agent et par groupe dans l'Orchestrateur de C-Studio, mode « repère 5 h » et panneau des quotas
tags: appli-studio, orchestrateur, vitesses, quotas, utilisation
maj: 2026-12-19
---

# Vitesses, repère 5 h et quotas

Décrit `outils/studio/vitesses.py`, `outils/studio/quotas.py` et `outils/studio/web/orchestrateur.js`.

Les panneaux **Vitesses** et **Quotas** sont sur la vue d'ensemble du sous-onglet [Orchestrateur](appli_studio_orchestrateur.md) (groupe Agents). Ils servent à fixer une consigne de rythme pour tout le studio, un groupe ou un agent, à suivre le quota 5 h et à consulter les quotas des services. Les vitesses sont enregistrées dans `donnees/vitesses.json`. Le sous-onglet les affiche et les conserve ; il ne règle pas lui-même le débit des processus.

## Panneau Vitesses

Le panneau est replié à l'ouverture ; son en-tête indique « Général : <libellé> » ou « Par groupe et par agent ». Déplié, il contient :

- **Tout le studio** : les boutons **Stop**, **Ralenti**, **Normal**, **Boost**, **Repère 5 h** (sans « hérite ») et la barre du repère 5 h. Quand Tableau de bord pilote le rythme (`~/.codex/etat_rythme.json`), le bouton du général est désactivé et affiche la consigne imposée, avec la mention « Donné par Tableau de bord (niveau … ou relevé absent ou périmé) ; les réglages par groupe et par agent ne peuvent que ralentir. ».
- Une carte par groupe, repliable par son nom. Chaque carte montre les mêmes boutons plus **hérite**, et l'état « Hérite du général : <effectif> » quand le groupe suit le studio. Dépliée, elle liste ses agents et propose **Renommer**, **Supprimer** et, à la création, **+ groupe**.
- Une carte **Sans groupe** pour les agents qui n'appartiennent à aucun groupe.
- Pour chaque agent : les boutons **Stop**, **Ralenti**, **Normal**, **Boost**, **Repère 5 h**, **hérite**, une ligne « Effectif : <libellé> (<origine>) » et un menu pour changer de groupe ou choisir « Aucun groupe ».

Un clic sur un bouton de vitesse enregistre aussitôt la consigne ; les contrôles sont désactivés pendant l'envoi. Les contrôles du panneau sont relus toutes les 30 secondes quand la vue d'ensemble est affichée. Hors pilotage Tableau de bord, la consigne générale `stop`, `ralenti`, `normal` ou `boost` est aussi recopiée dans `donnees/rythme.json` ; la consigne générale `repère 5 h` reste dans `donnees/vitesses.json`. Quand Tableau de bord pilote, la consigne générale vient de `~/.codex/etat_rythme.json` (niveau `ACCELERER`, `NORMAL`, `RALENTIR`, `ARRETER` ou `RESERVE`) et toute tentative de la changer est refusée en 409.

Si le fichier est absent, les quatre groupes par défaut sont **Appli** (`codeur`, `testeur`, `design`, `documentation`), **Jeux** (`nuit_cendree`, `ia_life`), **Recherche** (`recherche`) et **Délégués** (`opencode`, `codex`), tous en « hérite ».

## Consigne effective d'un agent

Le serveur applique cet ordre :

1. Si la consigne générale est **Stop**, tous les agents sont en `stop` (origine `general`).
2. Sinon, si l'agent a sa propre consigne (autre que « hérite »), c'est elle qui s'applique (origine `agent`).
3. Sinon, le premier groupe, dans l'ordre du fichier, qui contient l'agent et porte une consigne autre que « hérite » fournit la consigne (origine `groupe <nom>`).
4. Sinon, l'agent suit la consigne générale (origine `general`).
5. Si Tableau de bord pilote le rythme et que la consigne retenue est plus rapide que la générale, c'est la générale qui s'applique (origine `general`).

Choisir **hérite** sur un agent efface sa consigne propre ; sur un groupe, le groupe suit le studio. La consigne retenue peut être **Repère 5 h** : elle est alors remplacée à la lecture par le rythme calculé ci-dessous. La page Orchestrateur donne la vitesse effective de chaque agent permanent, et la commande `python outils/studio/chat_session.py vitesse <agent>` permet de la lire hors interface.

## Repère 5 h

Le serveur lit le quota du service `claude`, mesure `5h` : le pourcentage consommé (`pourcent`) et l'heure de remise à zéro (`remise_a_zero`). Il calcule la position attendue dans une fenêtre de 5 heures qui se termine à cette remise à zéro : 0 % au début de la fenêtre, 100 % à la remise à zéro. C'est le **repère**.

Le rythme tiré de la jauge et du repère est :

| Condition | Rythme |
|---|---|
| jauge strictement supérieure au repère + 2 points | `stop` |
| jauge comprise entre repère − 2 et repère + 2 inclus | `ralenti` |
| jauge entre repère − 10 inclus et repère − 2 exclu | `normal` |
| jauge à plus de 10 points sous le repère | `boost` |
| jauge ou repère introuvable, ou relevé périmé | `ralenti` |

La barre affiche la jauge remplie et un trait pour le repère. Le texte indique « Jauge X %, repère Y % : … » avec « au-dessus du repère : attendre » pour `stop`, « au rythme » pour `ralenti`, « on peut accélérer » pour `normal` et `boost`. Un relevé périmé ajoute « (relevé périmé) » ; des valeurs manquantes affichent « Repère 5 h indisponible ». Une remise à zéro lisible accepte une date ISO, le format anglais du service ou `JJ/MM HH:MM`.

## Panneau Quotas

Le panneau est replié à l'ouverture. Son en-tête résume le dernier relevé (et « (périmé) » le cas échéant) et la consigne générale. Déplié, il montre :

- la consigne générale et sa description ;
- l'heure du dernier relevé, avec la mention « (périmé) » si le relevé a plus de 20 minutes ;
- une ligne par service **Claude**, **opencode** et **Codex** : niveau affiché en pastille, erreur éventuelle, et pour chaque mesure **5 h**, **Semaine**, **Fable**, **Mois** le pourcentage et l'heure de remise à zéro (ou « inconnu »). Un service dont le niveau est `ECHEC` n'affiche pas ses mesures.

Le serveur interroge d'abord `http://127.0.0.1:4000/api/quotas`, puis, en cas d'échec, lit `~/.codex/quotas_etat.json`. Les quotas sont relus toutes les 30 secondes avec la vue d'ensemble. Sans données, le panneau affiche « Quotas indisponibles. » ou « Lecture des quotas en cours. ».

## Limites connues

- Le lien entre une consigne de vitesse et le comportement réel d'un agent dépend des outils qui lisent cette consigne (API `/api/vitesses`, `lire_vitesse`, `chat_session.py`) ; C-Studio ne bloque ni ne ralentit lui-même une session.
- Le pilotage par Tableau de bord se fait par `~/.codex/etat_rythme.json` : un relevé absent, périmé (au-delà de `valide_s`, 1 200 s par défaut) ou de niveau inconnu impose `RESERVE`, traduit en `stop`.
- Créer, renommer ou supprimer un groupe utilise des boîtes de dialogue du navigateur ; un groupe supprimé n'est pas restauré automatiquement.
- Un agent n'appartient qu'à un seul groupe : le changer de groupe le retire des autres, et le menu « Aucun groupe » le laisse sans groupe.
- Le repère 5 h et les quotas dépendent du service local de quotas ; sans relevé frais, le mode repère 5 h retombe sur `ralenti`.

## Voir aussi

- [Sous-onglet Orchestrateur](appli_studio_orchestrateur.md)
- [Utiliser l'application](appli_studio_utilisation.md)

## Sources

`outils/studio/vitesses.py`, `outils/studio/quotas.py`, `outils/studio/chat_session.py`, `outils/studio/web/orchestrateur.js`, `outils/studio/donnees/vitesses.json`.
