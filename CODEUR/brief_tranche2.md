# Brief CODEUR — tranche 2 (retours, chat écrit, équipe)

Cadre : `D:\ServOMorph\studio_jeux\_docs\mission_appli_studio.md`. Dossier d'écriture : `outils/studio/` uniquement,
plus l'exception du point 1. Aucune installation, aucun commit. Ne pas casser la tranche 1 : ses 8 tests restent verts.
Le registre `projets.json` a changé (IA_Life désactivé par le chef de projet) : ne pas le rétablir.
Le TESTEUR contrôle la tranche 1 en ce moment sur le port 4100 : pour tes essais, utilise un autre port (4199).

## 1. Retours (critère 3)
- Onglet « Retours » de la fiche projet : saisir un retour (titre, texte), le voir dans la liste avec son statut et
  ses réponses.
- Stockage par défaut : `outils/studio/donnees/retours/<id_projet>.json` (dossier `donnees/` à ignorer par git :
  fournir un `.gitignore` local).
- Nuit Cendrée : le jeu a déjà ses retours (`%APPDATA%\Godot\app_userdata\Nuit Cendrée\retours.json`, outil
  `D:\ServOMorph\Jeux_Claude\tools\retours.py`, formats à lire dans ce projet, lecture seule). L'application lit ce
  fichier et y ajoute les retours saisis, au même format, pour que la session qui développe le jeu les reçoive par
  son outil. Écriture atomique (fichier temporaire puis remplacement) et copie de sauvegarde datée avant la première
  écriture de chaque lancement du serveur. Le chemin du fichier vient du registre (champ `retours`), jamais du client.
  Tests uniquement sur une copie temporaire : aucun test n'écrit dans le vrai fichier.
- Si le format réel ne permet pas un ajout sûr : ne pas écrire, garder le stockage par défaut et me le dire.

## 2. Chat écrit (critère 4)
- Panneau latéral permanent « Chat », repliable. `POST /api/chat` (message) démarre une réponse en arrière-plan ;
  `GET /api/chat/<id>` rend l'état et le texte ; historique gardé dans `donnees/chat.json`.
- Moteur : `claude -p` (binaire trouvé dans le PATH), dossier de travail `D:\ServOMorph\studio_jeux`, modèle `sonnet`,
  même conversation poursuivie d'un message à l'autre (lire `claude --help` pour les options réelles de reprise et de
  format de sortie ; ne rien supposer). Outils limités à la lecture (Read, Glob, Grep) ; aucune option qui contourne
  les permissions. Le message part sur l'entrée standard ou en argument de liste, jamais dans une ligne de commande
  interprétée par un shell. Une seule réponse en cours à la fois ; délai de 300 s.
- L'interface affiche que chaque message consomme l'abonnement.
- Tests avec un faux moteur (commande de remplacement injectable) ; un seul essai réel, court, dont tu me donnes le résultat.

## 3. Équipe (critère 6)
- Page « Équipe » : pour chaque zone de `.claude/zones.md` ayant un `agent_role.md` : rôle (section « Rôle »),
  actions ouvertes de son `_contexte/signals.md`, et tâche en cours lue dans `outils/studio/donnees/activite.json`
  (`{"agent": {"tache": "...", "depuis": "AAAA-MM-JJ HH:MM", "etat": "en cours|en attente|termine"}}`, écrit par le chef
  de projet ; fichier absent : « aucune activité déclarée »). Fournir `activite.py` : `python activite.py <agent> <etat> "<tache>"`.
- Ne pas prétendre savoir si une session est ouverte : afficher seulement ce qui est lu.

## Critère de fin
`python -m pytest D:\ServOMorph\studio_jeux\outils\studio\tests -q` réussit (anciens et nouveaux tests).

## Bilan attendu
Fichiers créés ou modifiés, résultat exact des tests, résultat de l'essai réel du chat, ce qui n'est pas fait, choix à valider.
