# Tranche 15 : relais automatique vers la session, plier/déplier partout, écran Équipe sans défilement

Demandes de l'utilisateur du 2026-12-17 (session et chat de l'appli). Atelier, port 4198, sans fenêtre. Base : commit de la tranche 14 intégrée (resynchronise-toi sur `outils/studio/`).

## 1. Relais automatique vers la session
Constat : le Claude rapide (Haiku, lecture seule) répond « utilisez le bouton Demander à la session » quand la demande exige une modification. L'utilisateur veut que l'instruction parte directement à la session.

- La consigne du Claude rapide change : quand la demande exige de modifier, créer, lancer, enregistrer ou mémoriser quelque chose (tout ce qu'il ne peut pas faire en lecture seule), il répond par une première ligne exactement `[RELAIS]`, suivie d'une phrase qui reformule la demande pour la session (une ou deux lignes, sans rien inventer). Pour une question à laquelle il peut répondre en lisant, il répond normalement, sans marqueur.
- Le serveur détecte le marqueur en début de réponse (y compris pendant l'affichage progressif : rien ne s'affiche tant que les 8 premiers caractères ne sont pas connus) :
  - si la session écoute : le message d'origine de l'utilisateur (texte intégral, écran, captures) est mis dans la file de la session (`via: session`), avec la reformulation du Claude rapide dans un champ `resume`. Dans le chat : « Transmis à la session », puis la réponse de la session au même endroit quand elle arrive ;
  - si la session n'écoute pas : le message est gardé en file (persistant dans `donnees/`), le chat affiche « La session n'écoute pas : demande gardée, elle lui sera remise à son retour », et `/api/chat/attente` la rend dès que la session revient. Pas d'abandon au bout de 15 minutes pour ces demandes.
- `/api/chat/attente` renvoie pour chaque message : `id`, `date`, `texte` (celui de l'utilisateur, jamais modifié), `ecran`, `captures`, `resume`, et `origine` (`bouton` ou `relais`).
- Le bouton « Demander à la session » reste (envoi direct sans passer par le Claude rapide).
- Le marqueur n'est jamais affiché à l'utilisateur. Un marqueur ailleurs qu'en tout début de réponse est du texte ordinaire.
- Mesures : compter les relais dans `/api/chat/mesures`.

## 2. Plier/déplier partout (préférence permanente de l'utilisateur)
- Toute section d'un écran (panneaux des fiches, groupes de l'écran Tests, phases, équipe, listes d'assets et de documents, orchestrateur, réglage manette, vidéos, sortie des tâches) a un en-tête cliquable qui la replie ou la déplie, avec un indicateur d'état.
- État mémorisé par section et par écran (`localStorage`), conservé au rechargement et aux rafraîchissements automatiques.
- Boutons « Tout replier » / « Tout déplier » par écran.
- Utilisable au clavier (Entrée, Espace, `aria-expanded`) et à la manette (A sur l'en-tête).
- Un composant unique réutilisé partout, pas une variante par écran.

## 3. Écran Équipe sans défilement
- « pas de scroll, tout afficher sur la page » : l'écran Équipe tient entier de 1280x720 à 1920x1040, sans défilement interne ni de page (densité ajustée, colonnes, sections repliables si besoin, aucun texte sous 11 px).
- Piste donnée par le Claude rapide à vérifier : le défilement viendrait de `.ecran .content>.paper` dans `web/style.css`.

## Contraintes
- Aucune installation. Routes locales avec les contrôles Host/Origin existants.
- Tests pytest : marqueur en début, marqueur ailleurs, session présente, session absente puis de retour, texte d'origine intact, repli mémorisé.

## Livraison
Dans `CODEUR\livraison_tranche15\` : fichiers modifiés, résultat de pytest, essais faits, ce qui n'a pas été constaté.

## 4. Réponses très courtes (préférence permanente de l'utilisateur)
- Consigne du Claude rapide : deux phrases au plus, sans préambule ni liste, sauf demande explicite de détail.
- Dans le chat, une réponse de plus de 300 caractères est repliée après les deux premières lignes, avec « Lire la suite » (même composant plier/déplier).

## 5. Tri autonome des demandes relayées (remplace la remise immédiate du point 1 pour les demandes non urgentes)
- Règle fixe, sans jugement du modèle : une demande relayée est **urgente** si le message de l'utilisateur contient le mot « urgent » (insensible à la casse, « urgente », « urgence » compris). C'est la règle de la roadmap dynamique.
- Urgente : remise tout de suite à la session (file `/api/chat/attente`, `priorite: "urgent"`). Chat : « Urgent : transmis à la session ».
- Non urgente : ajoutée à la « Boîte d'entrée » de `D:\ServOMorph\studio_jeux\roadmap_dynamique.md`, une ligne au format du fichier : `- AAAA-MM-JJ · moi (chat, écran <titre>) · <texte de l'utilisateur sur une ligne, 300 caractères au plus> · à trier`. Chat : « Rangé dans la roadmap ». La session la triera entre deux tâches.
  - Écriture sûre : insertion à la fin de la section « Boîte d'entrée » seulement, fichier relu juste avant, écriture atomique, rien d'autre modifié ; section introuvable = aucune écriture, la demande reste dans la file persistante et le chat le dit.
  - La demande reste aussi dans `donnees/` avec `priorite: "normale"` et son identifiant, lisible par `GET /api/chat/demandes` ; `python chat_session.py demandes` les liste, `python chat_session.py repondre <id>` y répond dans le bon écran.
- Le bouton « Demander à la session » reste une remise immédiate.
- Onglet Orchestrateur, vue d'ensemble : compteur « Demandes en attente » (urgentes, rangées), détail au clic.
- Tests : mot « urgent » présent ou absent, casse, insertion dans une roadmap d'essai (jamais la vraie pendant les tests), section absente, deux demandes simultanées.

## 6. Aucun défilement, sur tous les écrans (préférence permanente de l'utilisateur, 14:51, écran Studio)
- Ce qui vaut pour Équipe (point 3) vaut pour tous les écrans, dont Studio : ni défilement de page ni défilement interne de 1280x720 à 1920x1040.
- Moyens : densité, colonnes, sections repliées par défaut quand le contenu dépasse, pagination par boutons pour les longues listes (assets, documents, journal, messages du chat).
- Livrer la liste des écrans mesurés et des cadres qui défilaient.

## 7. Changer d'écran d'affichage (demande de l'utilisateur, 15:00)
- En haut à droite, à la place de la version : un sélecteur d'écran (un bouton par écran branché, numéroté de gauche à droite, l'écran courant marqué). Un clic déplace la fenêtre de l'application sur cet écran et la maximise.
- Côté serveur : route GET (liste des écrans : position, taille, principal, courant) et route POST (numéro d'écran choisi dans cette liste, rien d'autre), par ctypes Win32 comme `run_studio.py` (EnumDisplayMonitors, fenêtre « C-Studio » de classe `Chrome_WidgetWin*`, restaurer, déplacer, maximiser). Aucune autre fenêtre touchée.
- Le dernier écran choisi est mémorisé dans `donnees/` ; `run_studio.py` ouvre la fenêtre sur cet écran au lancement suivant (modification de `run_studio.py` à livrer à part, comme en tranche 10). Écran mémorisé débranché = écran principal.
- La version passe en bas à droite, en blanc, dans l'espace entre le cadre de la page et le cadre du chat ; 11 px au moins, sans chevaucher.
- Atteignable à la manette. Tests : écrans simulés (liste, numéro hors liste refusé, écran débranché).
- Pendant tes essais : aucun déplacement réel de fenêtre sur les écrans de l'utilisateur (fenêtres simulées ou sans fenêtre).

## 8. Bouton « Urgent » et file des urgences (demande de l'utilisateur, 15:11)
- Dans le chat, un bouton « Urgent » à côté d'Envoyer : remise immédiate à la session avec `priorite: "urgent"`, quel que soit le texte, sans passer par le Claude rapide ; session absente = gardé en file persistante.
- File des urgences visible dans l'onglet Orchestrateur (texte, date, état : en attente ou répondu), détail au clic.
- Atteignable à la manette. Tests pytest : texte sans le mot « urgent », session présente, session absente.
