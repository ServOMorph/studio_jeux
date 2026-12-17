# Tranche 16 : monde animé des agents (onglet Orchestrateur), premier MVP

## Demande de l'utilisateur (chat, 15:11, mot pour mot, fautes corrigées)
« En t'inspirant du système de IA Life, tu vas créer une animation qui va permettre de voir les agents au travail. [...] Quand j'ouvre cet onglet je vois les agents au travail façon IA Life avec tous les contrôles qui te paraissent opportuns pour avoir des infos sur leur travail, je garde la possibilité de me déplacer dans ce monde. Tu dois répertorier tous les agents et sous-agents, toute l'architecture agentique, et me permettre à terme de leur donner du travail directement en interagissant avec eux, qui sera mis en file et traité par toi dans la roadmap dynamique. Livre-moi un premier MVP et préviens-moi par overlay. »

## Cadre
- Écriture : `CODEUR/atelier_monde/studio/` seulement (copie de `outils/studio/` sans `donnees/`, faite par toi). Ne pas toucher `CODEUR/atelier/` (tranche 15 en cours), ni `outils/`.
- Le moins possible de retouches aux fichiers existants : module neuf (`monde.py`, `web/monde.js`, `web/monde.css`, `tests/test_monde.py`) et points de branchement minimaux, décrits un par un pour la fusion avec la tranche 15.
- `D:\ServOMorph\IA_Life` en lecture seule : s'en inspirer, ne rien y lancer (Ollama, règle GPU). Aucun code tiers, aucune bibliothèque, aucune installation.
- Essais sur le port 4197, sans fenêtre visible. Aucune écriture dans la vraie `roadmap_dynamique.md` pendant les tests.

## À produire
1. Répertoire de l'architecture agentique, lu côté serveur : `.claude/zones.md`, les `agent_role.md`, l'activité déclarée (`donnees/activite.json`), l'orchestrateur, les sessions connues (PILOTE, CODEUR, TESTEUR, DESIGN, DOCUMENTATION, RECHERCHE, Studio Jeux, Claude rapide du chat) et les sous-agents déclarés. Ne jamais inventer un état : agent sans déclaration = « inconnu ».
2. Monde en canvas 2D : un lieu par rôle, liens hiérarchiques visibles, agents animés selon leur état réel (travaille, attend, inconnu), rafraîchi automatiquement.
3. Déplacement de la vue (glisser, flèches, ZQSD, manette) et zoom ; bouton de recentrage.
4. Clic sur un agent (ou A à la manette) : fiche avec rôle, tâche, journal d'activité, heure de la dernière déclaration.
5. Depuis la fiche, saisir un travail pour cet agent : ligne ajoutée à la « Boîte d'entrée » de la roadmap dynamique (`- AAAA-MM-JJ · moi (monde, agent <nom>) · <texte, une ligne, 300 caractères au plus> · à trier`), insertion dans cette section seulement, relecture avant, écriture atomique, section introuvable = aucune écriture et message clair.
6. Sans défilement de 1280x720 à 1920x1040, contrôles Host/Origin existants, tout panneau plier/déplier, aucun texte sous 11 px, aucun emoji dans le code.

## Livraison
`CODEUR/livraison_tranche16/` : fichiers neufs, liste exacte des branchements, résultat de `python -m pytest`, captures, ce qui n'est pas fait.
