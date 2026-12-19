---
type: guide
description: Sous-onglet Orchestrateur de C-Studio : vue d'ensemble, vitesses et quotas, agents permanents, détail par élément, tranches et attente, documents sources, monde animé des agents et mise en file d'un travail
tags: appli-studio, orchestrateur, agents, utilisation
maj: 2026-12-19
---

# Sous-onglet Orchestrateur

Décrit `outils/studio/orchestrateur.py`, `outils/studio/monde.py`, `outils/studio/permanents.py`, `outils/studio/vitesses.py`, `outils/studio/quotas.py`, `outils/studio/web/orchestrateur.js`, `outils/studio/web/monde.js` et les briefs `CODEUR/brief_tranche12.md`, `brief_tranche15.md`, `brief_tranche16.md`. Aucun résultat de contrôle n'est affirmé ici.

Le sous-onglet **Orchestrateur** (groupe Agents) présente trois niveaux : la vue d'ensemble, le détail d'un élément ouvert par un clic, puis un document source. Un second mode, « monde des agents », remplace la vue d'ensemble par un plan animé.

## Vue d'ensemble

Chargée à l'ouverture et relue toutes les 5 secondes tant qu'aucun élément n'est ouvert et que le sous-onglet est visible.

- **Tâche en cours** : texte et heure de déclaration lus dans `donnees/orchestrateur.json` (commande `python outils/studio/orchestrateur.py tache "<texte>"`), sinon première ligne de la section « En cours » de `roadmap_dynamique.md`. Absente : « non disponible ».
- **Vitesses** : panneau replié par défaut ; consigne générale, groupes et agents, barre du repère 5 h et boutons Stop, Ralenti, Normal, Boost et Repère 5 h. Détail dans [vitesses et repère 5 h](appli_studio_vitesses_repere.md).
- **Quotas** : panneau replié par défaut ; relevé et consigne générale, puis services Claude, opencode et Codex avec leurs mesures 5 h, Semaine, Fable et Mois. Détail dans [vitesses et repère 5 h](appli_studio_vitesses_repere.md).
- **Agents permanents** : panneau ouvert par défaut. La ligne de tête résume le nombre d'agents actifs et au travail. Chaque ligne montre un point d'état, le nom, le rôle, le modèle (« modèle inconnu » sinon), la vitesse effective, « depuis <heure> » ou « activité inconnue » et la tâche déclarée (« Aucune tâche déclarée. » sinon). Un clic déplie le rôle et le dossier. Les états viennent de l'activité déclarée (`donnees/activite.json`) : `travaille` pour « en cours », `attend` pour « en attente » ou « terminé », `inconnu` sans déclaration, `en réserve` si l'agent n'est pas actif dans le registre. Un agent resté inconnu pendant 10 minutes porte l'alerte « ne répond pas ». La liste lit `_docs/agents_permanents.json` et est relue toutes les 15 secondes.
- **Agents** : une ligne par agent (Orchestrateur, DESIGN, CODEUR, TESTEUR, DOCUMENTATION, zones de `.claude/zones.md`, agents supplémentaires de l'activité déclarée) avec son état et sa tâche. L'état vient de l'activité déclarée (`donnees/activite.json`), « non déclaré » s'il manque. Pour l'Orchestrateur sans déclaration, la tâche en cours est reprise.
- **Ce qui vous attend** : nombre de décisions, d'essais et de demandes lus dans la section « En attente de moi » de `roadmap_dynamique.md`. Absente : « non disponible ».
- **Demandes en attente** : nombre total, urgentes et rangées ; le détail liste chaque demande avec sa date, sa priorité, si elle est rangée dans la roadmap et si elle a reçu une réponse.
- **Tranches** : numéro, titre (première ligne du brief `CODEUR/brief_trancheN.md`) et statut, la plus récente en haut. Statuts : à faire, en cours, livrée, intégrée, contrôlée. Le statut est surchargé par `orchestrateur.py tranche <N> <statut>`, sinon déduit : `contrôlée` si un bilan existe dans `TESTEUR/`, `intégrée` si un commit cite « tranche N », `en cours` si la tâche déclarée du CODEUR cite la tranche et que son état est `en cours`, `à faire` sinon.

## Détail d'un élément

Un clic sur une ligne de la vue d'ensemble ouvre son détail ; rien n'est demandé au serveur avant ce clic. Le bouton « Vue d'ensemble » du fil d'Ariane ramène à l'accueil du sous-onglet.

- **Tranche** : titre, statut, résumé des premières lignes du brief, dernier commit (date et message), résultat du contrôle en une ligne tiré du bilan du TESTEUR (« voir le bilan », défaut signalé, ou « pas de bilan »), boutons « Voir le document : Brief » et, si un bilan existe, « Bilan du TESTEUR ».
- **Ce qui vous attend** : listes des décisions, des essais et validations, des demandes d'autres sessions, titres des sections de `tests_manuels.md`, et boutons « Voir le document : Roadmap » et « Tests manuels ».
- **Agent** : nom, état (avec l'état déclaré s'il diffère), tâche, dernières lignes du journal de session (30 au plus). Pour l'Orchestrateur, sections de la roadmap « En cours », « À faire » et « Boîte d'entrée ». Bouton « Voir le document : Journal » et, pour l'Orchestrateur, « Roadmap ».

Un fichier absent ou illisible n'empêche pas le sous-onglet de fonctionner : la partie concernée affiche « non disponible ».

## Document source

« Voir le document » affiche le Markdown dans le sous-onglet, sous le fil d'Ariane, par le lecteur de documents. Seules ces clés sont servies par le serveur : `roadmap`, `journal`, `tests-manuels`, `brief-<N>`, `bilan-<N>`. Le fil d'Ariane permet de revenir au détail ou à la vue d'ensemble.

## Chat du sous-onglet

L'écran transmis au chat est `orchestrateur`, ou `orchestrateur/tranche-<N>` quand une tranche est ouverte. Le bloc de contexte du chat décrit alors l'élément affiché (titre, résumé, commit, contrôle, fichiers sources pour une tranche ; tâche en cours, agents et dernières tranches pour la vue d'ensemble).

## Monde des agents

Bouton « Voir le monde des agents » sous le titre de la vue d'ensemble ; « Tranches et attente » revient à la vue classique.

- **Plan** : toile canvas avec un lieu par agent. La racine est le lieu `studio_jeux`, affiché « Studio Jeux » (zone racine du projet), puis le PILOTE et le Messager (agent du chat Claude rapide), les zones et les sous-agents déclarés ; la zone VibeObs et ses sous-agents sont ajoutés s'ils ne figurent pas déjà dans les zones. Trait plein : lien parent-enfant. Pointillé : tâche confiée par le PILOTE (agents de la feuille de route). Les agents sont animés selon leur état réel : travaille (vert, occupe le poste), attend (orange), terminé (bleu clair), inconnu (gris, point d'interrogation). Aucun état n'est inventé : sans déclaration, l'agent est « inconnu ». Le nom et l'état sont lisibles à taille fixe ; la tâche apparaît au zoom 0,95 et plus.
- **Déplacement** : glisser la souris, flèches ou ZQSD ; molette pour zoomer ; boutons « - », « + » et « Recentrer ». À la manette : stick droit pour déplacer, gâchettes gauche et droite pour le zoom. Le plan se recadre à l'arrivée d'agents ou au redimensionnement.
- **Répertoire** : liste des agents ; un clic ouvre sa fiche et centre la vue dessus si l'agent est hors champ. Les panneaux Plan, Répertoire et Fiche se replient par leur titre.
- **Fiche** : nom, rôle, état (et état déclaré), agent parent, tâche, heure de la dernière déclaration, journal d'activité paginé par quatre lignes (« Plus récent » / « Plus ancien »), puis le formulaire « Lui confier un travail (mis en file) ».
- **Confier un travail** : texte d'une ligne, 300 caractères au plus, bouton « Mettre en file » (ou Entrée). Le serveur ajoute la ligne suivante à la fin de la section « Boîte d'entrée » de `roadmap_dynamique.md` : `- AAAA-MM-JJ · moi (monde, agent <nom>) · <texte> · à trier`. Fichier relu avant écriture, écriture atomique, le reste du fichier n'est pas modifié. Section introuvable ou fichier occupé : rien n'est écrit et un message le dit.
- Le monde et la liste sont relus toutes les 5 secondes quand la page est visible.

### Source du répertoire

Lu côté serveur : `.claude/zones.md`, les `agent_role.md` des zones, l'activité déclarée (`donnees/activite.json`), `donnees/orchestrateur.json`, l'état observé du chat (Claude rapide : réponse en cours ou non, modèle de `chat_config.json`, présence d'une session à l'écoute), et les sous-agents déclarés dans l'activité sous la forme `parent/nom`. La zone VibeObs et ses sous-agents sont lus dans `D:\ServOMorph\VibeObs\_docs\com_sv\agents_monde.json` si VibeObs n'est pas dans `.claude/zones.md` ; son état est ignoré s'il date de plus de 10 minutes. Le journal de chaque agent vient des `journal_session.md` connus et des lignes qui citent son nom (20 lignes au plus).

## Voir aussi

- [Vitesses, repère 5 h et quotas](appli_studio_vitesses_repere.md)
- [Utiliser l'application](appli_studio_utilisation.md)
- [Pièges rencontrés](appli_studio_pieges.md)

## Sources

`outils/studio/orchestrateur.py`, `outils/studio/monde.py`, `outils/studio/permanents.py`, `outils/studio/vitesses.py`, `outils/studio/quotas.py`, `outils/studio/equipe.py`, `outils/studio/serveur.py`, `outils/studio/web/orchestrateur.js`, `outils/studio/web/monde.js`, `outils/studio/web/monde.css`, `outils/studio/web/app.js`, `_docs/agents_permanents.json`, `CODEUR/brief_tranche12.md`, `CODEUR/brief_tranche15.md`, `CODEUR/brief_tranche16.md`.
