---
type: guide
description: Reprise à l'identique de studio_jeux avec run_systeme.py : relever, voir, choisir, relancer les sessions et C-Studio, garde-fous et fermeture des fenêtres obsolètes
tags: appli-studio, bureau, reprise, sessions
maj: 2026-12-19
---

# Reprise à l'identique avec run_systeme.py

Décrit `run_systeme.py` et `outils/bureau/systeme.py` (avec `outils/bureau/bureau.py` pour les fenêtres). Cette reprise relève les sessions Claude vivantes du périmètre de studio_jeux et C-Studio, garde leur position et permet de les rouvrir après un redémarrage. Le relevé est écrit dans `outils/bureau/donnees/systeme_studio_jeux.json`.

## Commandes

```
python run_systeme.py [relever | voir | choisir <numero|tous> oui|non | oublier <numero> | relancer [--essai] [--forcer] | obsoletes | fermer <numero,numero|tous>]
```

Sans action, la commande fait `voir`. `run_systeme.py` ne fait que déléguer à `outils/bureau/systeme.py`.

## relever

- Lit les sessions déclarées dans `~/.claude/sessions/*.json`. Seuls `pid`, `sessionId`, `cwd`, `name`, `entrypoint`, `updatedAt` et `startedAt` sont gardés : aucun jeton ni champ sensible du fichier n'est copié.
- Lit les processus Windows (PowerShell/CIM) et les fenêtres visibles par `bureau.fenetres`. Une session n'est retenue que si son dossier appartient au périmètre (racine du projet et dossiers de `_docs/agents_permanents.json`) et que son processus `claude` est vivant.
- Pour chaque session, relève le modèle (`--model`), le nom et la consigne (`--remote-control "nom" ["consigne"]`) lus dans la ligne de commande, puis complète avec la fiche de l'agent du registre de même dossier et de même nom. L'identifiant d'agent est associé de même.
- Associe la fenêtre : pour une session VS Code (`entrypoint` `claude-vscode`), une fenêtre `code.exe` dont le titre commence par le nom ; pour les autres, une fenêtre terminal (`windowsterminal.exe`, `powershell.exe`, `conhost.exe`, `pwsh.exe`) dont le titre, nettoyé des puces de début, égale le nom.
- Ajoute C-Studio si une fenêtre porte `--app=http://127.0.0.1:4100` : entrée `c-studio`, dossier la racine, commande de lancement `"<python>" run_studio.py`.
- Marque la session qui exécute la commande comme `principale` en remontant les pid parents.
- Fusionne avec le relevé précédent : les entrées revues sont actualisées, les absentes restent, le choix `rouvrir` est conservé, l'ancienne session principale disparue est oubliée. Une session jamais vue n'est marquée à rouvrir que si elle tient un agent actif du registre qu'aucune autre entrée à rouvrir ne tient déjà.
- Le relevé est écrit de façon atomique dans le JSON. `relever` affiche aussi la liste obtenue.

## voir, choisir, oublier

`voir` affiche une ligne par entrée : numéro, `oui` ou `non` (champ `rouvrir`), rôle (`principale`, identifiant d'agent, origine ou genre), nom tronqué, nom du dossier, modèle ou `-`, et place de la fenêtre (`sans fenetre`, `reduite` ou coordonnées du cadre).

- `choisir <numero|tous> oui|non` modifie le champ `rouvrir`. Les numéros peuvent être une liste séparée par des virgules, ou `tous`. Le fichier est réécrit et la liste réaffichée.
- `oublier <numero>` retire l'entrée (même forme de numéros). Les numéros doivent exister dans le relevé, sinon la commande répond par une erreur d'usage.

## relancer

1. Charge le relevé. S'il est vide, demande de lancer d'abord `python run_systeme.py relever`.
2. Garde-fou du fichier d'arrêt : si `_contexte/pas_de_relance` existe, la relance est refusée avec le code 3 (« Relance interdite »), sauf avec `--essai`.
3. Retient les entrées `rouvrir` en excluant la session principale, les sessions encore vivantes et C-Studio s'il est déjà ouvert.
4. Lit le niveau Claude dans `~/.codex/etat_rythme.json` (`niveaux.claude`, en majuscules) ; si le fichier est absent, illisible, ou si `genere_le` dépasse `valide_s` (1 200 s par défaut), le niveau vaut `INCONNU`.
5. Si des sessions restent à relancer et que le niveau est `ARRETER`, `RESERVE` ou `INCONNU`, elles ne sont pas relancées sans `--forcer` ; C-Studio reste traité. Le message indique le niveau et le compte.
6. Avec `--essai`, affiche chaque cible, la commande prévue et le nombre à relancer, sans rien ouvrir ni écrire.
7. Pour une session : vérifie que l'identifiant est un UUID et que le modèle ne contient que des caractères autorisés, ouvre un terminal PowerShell avec nettoyage des variables d'environnement `CLAUDE*`, se place dans le dossier et lance `claude [--model <modele>] --resume <id> --remote-control '<nom>'`. Aucune consigne n'est rejouée et aucune option d'autorisation n'est ajoutée : la conversation reprise attend un message. La nouvelle fenêtre terminal est attendue jusqu'à 20 s puis replacée selon le cadre enregistré.
8. Pour C-Studio : lance la commande enregistrée dans le dossier du projet, attend jusqu'à 30 s la fenêtre `--app=http://127.0.0.1:4100` et lui applique le cadre enregistré.
9. Place aussi les fenêtres déjà ouvertes des entrées choisies qui ont un cadre sauvegardé, puis affiche le nombre de relances et de fenêtres replacées.

## obsoletes et fermer

- `obsoletes` propose les fenêtres du périmètre devenues inutiles : terminal ou VS Code d'une session terminée, ou d'une session marquée « ne pas rouvrir ». Ne sont jamais proposées la session principale, une session d'un autre projet, une entrée à rouvrir, C-Studio, ni une fenêtre dont le titre est partagé par deux fenêtres ou deux sessions. La liste numérotée est écrite dans `outils/bureau/donnees/fenetres_obsoletes.json`.
- `fermer <numero,numero|tous>` relit cette liste, vérifie que chaque fenêtre porte encore le même titre et lui envoie `WM_CLOSE` (fermeture polie), jamais un arrêt de processus. Après 3 s, indique si la fenêtre est fermée ou « encore ouverte (une confirmation attend peut-être) ».

## Garde-fous et limites

- Aucune donnée d'authentification n'est recopiée dans le relevé ni dans le JSON ; seuls les champs listés des sessions sont conservés.
- La relance ne reprend jamais une action seule : `claude --resume` est lancé sans consigne.
- Une session vivante n'est jamais doublée ; la session principale n'est ni relancée ni fermée.
- Les garde-fous de rythme et le fichier `_contexte/pas_de_relance` bloquent la relance, avec `--forcer` réservé au contournement explicite du niveau. `--essai` n'ouvre rien.
- Le relevé ne concerne que Windows (fenêtres et processus via PowerShell et API Win32) et le dossier `~/.claude/sessions`.

## Voir aussi

- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`run_systeme.py`, `outils/bureau/systeme.py`, `outils/bureau/bureau.py`, `outils/bureau/tests/test_systeme.py`, `_contexte/on_start.md`, `_contexte/on_close.md`.
