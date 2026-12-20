# Tests manuels en attente

## Duel de la Clairière — duel entre deux machines distantes (critère de réussite de la mission)
1. Les deux joueurs sont sur le même réseau ZeroTier.
2. Hôte : `python run.py`, « Héberger ». Invité : `build/DuelClairiere.exe`, adresse ZeroTier de l'hôte, « Rejoindre ».
3. Choisir deux personnages, « Prêt », jouer jusqu'à 2 manches gagnées.
Attendu : les deux écrans affichent le même score et le même vainqueur ; aucun décrochage.
Vérifié à ce jour : uniquement sur une seule machine (deux instances, robots).

## Duel de la Clairière — prise en main au clavier et à la souris
Jouer une manche : déplacement, course, saut, poing, tir à l'arc, parade, esquive, ulti.
Attendu : chaque commande répond ; la caméra suit sans traverser le décor.
Vérifié à ce jour : rien (les robots ne passent pas par le clavier ni la souris).

## Duel de la Clairière — animations des 5 personnages
Regarder chaque personnage marcher, courir, frapper, tirer, rouler, lancer son ulti.
Attendu : pas de membre tordu ni de glissement gênant.
Vérifié à ce jour : deux images fixes (Warrok, Erika, Maria), pas le mouvement.

## Duel de la Clairière — équilibrage et ressenti
Juger les valeurs de `DESIGN/mvp_duel/gdd.md` (section « Décisions prises par la session, à valider »).

## Duel de la Clairière — machine de l'ami (16 Go de RAM)
Lancer `DuelClairiere.exe` sur sa machine. Attendu : jeu fluide.
Vérifié à ce jour : rien.

## Test commenté au micro (StudioPlaytest)
`python run.py -- --playtest`, parler pendant une manche, puis suivre `outils/playtest/README.md`.
Attendu : fichiers WAV audibles, transcription, réponse vocale.
Vérifié à ce jour : journal d'événements écrit ; micro, transcription et voix jamais exécutés en réel.
Préalable : déclarer la session `studio_jeux` dans `vram_lock.py` de VertIA, ou passer `--session-gpu <session déclarée>`.

## CoreDive 3D — premier lancement et prise en main (clavier-souris)
`python run_coredive.py dev`. Nouvelle partie, HUB, entrer dans les Galeries Verdoyantes, se déplacer, sauter, double saut, frapper, miner, franchir une porte.
Attendu : chaque commande répond, la caméra ne traverse pas le décor, les salles s'enchaînent.
Vérifié à ce jour : rien à la main. Le robot traverse le jeu sans passer par le clavier ni la souris, et sans fenêtre.

## CoreDive 3D — qualité des graphismes
Regarder le HUB, chaque biome, chaque boss, l'Arène du Voile et le Miroir.
Attendu : jugement de l'utilisateur (demande : « superbes graphismes »).
Vérifié à ce jour : rien. Aucune capture du jeu n'a été produite ni relue ; décors et ennemis sont des formes construites par le code.

## CoreDive 3D — sons et musiques
Jouer avec le son : chaque action (saut, coup, minage, fabrication, portail, mort, résurrection) et chaque musique (titre, HUB, 4 biomes, boss, Voile, Miroir, victoire, défaite).
Attendu : chaque son correspond à son action, volumes cohérents, boucles sans coupure.
Vérifié à ce jour : les 39 fichiers se chargent ; aucun n'a été écouté. Choix incertains signalés : `mort`, `cicatrice`, `coup_recu`, `saut`.

## CoreDive 3D — menus et interface
Ouvrir titre, pause (Échap), équipement (Tab), fabrication à l'établi, Grimoire, options, contrôles, écran de fin.
Attendu : textes lisibles, navigation à la souris et à la manette.
Vérifié à ce jour : ouverture et fermeture par test automatique (79 contrôles). Défauts connus : le Grimoire s'ouvre défilé jusqu'au premier bouton « Maîtriser » ; lettre de rareté « Commune » presque blanche.

## CoreDive 3D — manette
Jouer une salle à la manette (mappage standard).
Attendu : toutes les actions accessibles.
Vérifié à ce jour : rien.

## CoreDive 3D — difficulté sans aides
Jouer un run sans `--dev-infini` ni `--dev-degats`.
Attendu : biome 1 faisable avec l'équipement de départ ; progression ressentie.
Vérifié à ce jour : rien. Le robot ne réussit qu'avec invulnérabilité et dégâts forcés à 6 ; l'équilibrage n'a pas été fait.

## CoreDive 3D — grappin, salles secrètes, porteurs de recettes, établis de biome
Fabriquer la corde, utiliser le grappin sur une ancre ; trouver une salle secrète ; vaincre un porteur ; utiliser un établi de biome.
Attendu : chaque système fonctionne comme dans le design v3.
Vérifié à ce jour : règles testées (tests automatiques) ; jamais utilisés en jeu par le robot (0 salle secrète visitée).

## Application Studio Jeux — premier essai
`python run_studio.py`. Ouvrir la fiche Nuit Cendrée, cliquer sur Lancer, jouer puis quitter ; envoyer un message dans le Chat, puis un second qui renvoie au premier.
Attendu : fenêtre lisible sur l'écran principal, le jeu passe au premier plan, le second message garde le fil de la conversation.
Vérifié à ce jour : lancement du jeu (menu affiché), un message au chat avec réponse ; premier plan et reprise de conversation non contrôlés.

## Application Studio Jeux — retour vu depuis le jeu
Dans Nuit Cendrée, menu pause, ouvrir les retours.
Attendu : le retour « Essai Studio Jeux (à supprimer) » y figure.
Vérifié à ce jour : visible par `tools/retours.py list` ; jamais regardé dans le jeu.

## Application Studio Jeux — chat écrit depuis la fenêtre (critère 4)
`python run_studio.py`. Dans le panneau Chat, envoyer une question sur le studio, puis une seconde qui renvoie à la première ; essayer « Nouvelle conversation ». Chaque message consomme l'abonnement.
Attendu : réponses reçues et utiles, le fil est gardé, la nouvelle conversation repart de zéro.
Vérifié à ce jour : un message et sa réponse (navigateur automatisé) ; la reprise au second message n'a jamais été essayée.

## Application Studio Jeux — voix (critère 5)
Préalables, à votre main : déclarer `studio_jeux` dans `vram_lock.py` et lever la pause VertIA. Puis bouton Micro, parler, « Arrêter » ; cocher « Lire les réponses ».
Attendu : phrase transcrite et envoyée, réponse de Claude entendue.
Vérifié à ce jour : seul le refus (session non déclarée) est affiché ; enregistrement, transcription et lecture jamais essayés en réel.

## Application Studio Jeux — page Équipe (critère 6)
Ouvrir Équipe pendant que des sessions travaillent.
Attendu : on comprend qui travaille et sur quoi, et la page est jugée utile.
Vérifié à ce jour : activités déclarées affichées ; utilité non jugée. La page montre ce qui a été déclaré, pas les sessions réellement ouvertes.

## Application Studio Jeux — habillage et lisibilité
Parcourir Jeux, une fiche, Tests, Équipe, Studio et le Chat sur votre écran principal ; relire la page Studio (proposition à valider).
Attendu : texte lisible sur chaque cadre, habillage à votre goût, phases et métiers validés ou corrigés.
Vérifié à ce jour : rien de coupé en 1920 de large ; goût et confort de lecture non jugés.

## Application Studio Jeux — visionneuse 3D (confort)
`python run_studio.py`, onglet Assets, « Voir en 3D » sur un modèle, puis un animé. Tourner à la souris, molette, lire une animation, changer l'échelle, fil de fer.
Attendu : manipulation à la souris confortable, panneau lisible et peu gênant.
Vérifié à ce jour : commandes actionnées par événements simulés seulement ; défauts connus dans `TESTEUR/bilan_tranche6.md`.

## Application Studio Jeux — utilité de l'inventaire d'assets
Onglet Assets : chercher un modèle dont vous avez besoin avec le filtre, regarder sa vignette et sa pastille de licence.
Attendu : l'inventaire fait gagner du temps ; les mentions de licence sont comprises (« licence trouvée » ne veut pas dire libre d'usage).
Vérifié à ce jour : liste, filtre et vignette fonctionnent ; utilité non jugée.

## Application Studio Jeux — images et sons
Onglet Assets, « 2D » : ouvrir une planche de sprites, saisir colonnes et images par seconde, « Jouer ». « Sons » : écouter un morceau.
Attendu : animation correcte et lisible, son audible, licences comprises.
Vérifié à ce jour : découpage et lecture constatés par navigateur automatisé ; rien écouté, confort non jugé.

## Application Studio Jeux — lire les documents
Fiche d'un jeu, onglet Documents, puis page Design : retrouver un document précis, suivre un renvoi « réf: », ouvrir la maquette.
Attendu : texte agréable à lire, on trouve sans passer par l'explorateur de fichiers.
Vérifié à ce jour : fonctionnement constaté par navigateur automatisé ; confort et utilité non jugés.

## Application C-Studio — lisibilité et deux lancements
Réduire la fenêtre vers 1280x720 et lire les cartes et les pastilles. Puis lancer `python run_studio.py` alors que la fenêtre est déjà ouverte.
Attendu : petit texte lisible sans effort ; au second lancement, comportement qui vous convient.
Vérifié à ce jour : tailles mesurées seulement (8 à 9 px pour le plus petit texte) ; second lancement jamais essayé.

## Application C-Studio — bouton Capture et second lancement
Dans le chat, « Capture », sélectionner une zone, revenir à la fenêtre. Puis lancer `python run_studio.py` alors qu'elle est ouverte.
Attendu : la vignette apparaît dans le message ; le second lancement ramène la fenêtre existante sans en ouvrir une autre.
Vérifié à ce jour : collage d'image simulé seulement ; bouton et second lancement jamais essayés.

## Application C-Studio — manette réelle
Brancher la manette, cliquer dans la fenêtre de C-Studio, naviguer entre les onglets, ouvrir une fiche, valider et revenir ; lancer un jeu et vérifier que l'application ne bouge plus.
Attendu : boutons reconnus (sinon apprentissage dans l'onglet Manette), noms affichés justes, vitesse de répétition confortable, cadre de sélection visible.
Vérifié à ce jour : fausse manette seulement.

## Relance du studio à l'ouverture de Windows (2026-12-17)
- Fermer puis rouvrir la session Windows (ou redémarrer le PC).
- Attendu : environ 90 secondes après l'ouverture, une fenêtre PowerShell lance la session « Studio Jeux » en Fable, qui exécute `/start`.
- Contrôle : une ligne « relance de la session » datée dans `_contexte/demarrage.log`.
- Pour désactiver : supprimer le raccourci « C-Studio - relance du studio » du dossier Démarrage (`shell:startup`).

## Séquence de lancement d'un jeu (2026-12-18, remplace « Réservation de la carte graphique » du 17/12)
Préalable : serveur de C-Studio redémarré.
- Onglet Jeux, cliquer sur « Lancer » d'un jeu (à faire pour Nuit Cendrée, CoreDive 3D, Jeu pour Nino 2D, Ponganoid).
- Attendu : panneau « Préparation du lancement » avec une barre et 5 étapes cochées dans l'ordre (jeton, carte graphique disponible, mémoire vive optimisée, vérifications, lancement) ; le message indique les Mo de mémoire libérés.
- Attendu : le jeu s'ouvre seul sur l'écran principal, sans bordure, à la taille exacte de l'écran, image non déformée ni rognée (point à regarder surtout pour les jeux Pygame).
- Carte graphique prise par un autre programme : le panneau attend à l'étape 1 ou 2, puis lance seul.
- « Annuler » ferme le panneau sans lancer ; « Lancer sans attendre » démarre tout de suite (fenêtre placée aussi).
- Jeu fermé : la carte graphique est rendue (plus de détenteur « studio_jeux » chez VertIA).

## CoreDive 3D : arche des portails et établi (2026-12-18)
- Lancer « Jeu pour Nino (3D, CoreDive) ». Au HUB : les portails sont des arches de pierre (« Arch Gate », CC0) avec la surface lumineuse dans l'ouverture ; l'établi est le nouveau modèle (plateau en planches, enclume, cristal).
- À juger par l'utilisateur avant acceptation : l'arche convient-elle (forme, taille, couleur de pierre selon les biomes, portails de salle en version discrète) ? La lueur du portail déborde-t-elle de l'arche ?
- Établi : le cristal change de couleur avec le niveau d'établi (jaune, bleu, orange).
- Non fait : rejeu automatique par l'exécutable reconstruit (`python run_coredive.py robot-exe`).

## C-Studio : versions des assets côte à côte (2026-12-18)
Préalable : serveur de C-Studio redémarré (aucun jeu en cours).
- Onglet Assets, bouton « Versions » : une section par asset, les assets à plusieurs versions dépliés en premier (CoupFatal, Kaboom, Etabli, PointsDoubles), les autres repliés.
- Attendu : pour chaque version, l'aperçu (ou « pas d'aperçu »), le modèle utilisé (« inconnu » s'il n'est pas tracé), la date et le dossier de production ; versions de la plus ancienne à la plus récente.
- À regarder : aucun défilement dans l'écran, sections repliables ; « Actualiser » relit le relevé de DESIGN.
- Non fait : version Quaternius (CC0) des armes (absente du relevé `DESIGN/appli_studio/assets_versions.json`).

## CoreDive 3D : caméra façon Valheim et zoom à la molette (2026-12-18)
- Lancer le jeu : la caméra est plus proche qu'avant (4 m au lieu de 6,2 m), pivot à hauteur d'épaule (1,6 m), légère plongée, champ de 65°.
- Molette vers l'avant : la caméra se rapproche jusqu'à 1,5 m ; vers l'arrière : elle s'éloigne jusqu'à 8 m ; mouvement progressif, par pas de 0,5 m.
- À juger : distance de départ, hauteur et angle par rapport à Valheim (valeurs posées de mémoire, sans mesure dans Valheim) ; visée et combats au zoom le plus proche et le plus lointain.
- Non fait : zoom à la manette.

## C-Studio : webradio des musiques des jeux (2026-12-18)
Préalable : serveur de C-Studio redémarré.
- Groupe Création, sous-onglet « Radio » : liste des musiques trouvées dans les dossiers de musique des jeux (Nuit Cendrée au moins), filtre par jeu, aucun défilement.
- Cliquer une piste : elle se joue ; à la fin, la suivante s'enchaîne ; « Précédente » et « Suivante » changent de piste.
- « Valider » : la piste passe à « validée » (trait vert), encore là après rechargement de la page.
- « Supprimer et régénérer » : la piste quitte la radio et une nouvelle musique est demandée à VertIA avec la description affichée ; l'état passe de « en file » à « en génération » puis « à écouter », et la nouvelle piste se joue.
- « Supprimer sans régénérer » : la piste quitte la radio sans nouvelle génération.
- À savoir : un fichier de musique d'un jeu n'est jamais effacé du jeu, il est seulement retiré de la radio ; une musique générée par le studio part dans `outils/studio/donnees/radio/corbeille/`. Une musique validée n'est pas copiée dans le jeu.

## CoreDive 3D : HUB en îlots selon la charte (2026-12-18)
Lancer « Jeu pour Nino (3D, CoreDive) » depuis C-Studio, arriver au HUB.
- Départ sur un îlot : grimoire à gauche, établi à droite, les deux s'ouvrent avec la touche d'interaction.
- Chemin de dalles jusqu'à la plate-forme ronde aux anneaux orange, puis un pont par portail (orange, rouge, bleu, vert de gauche à droite) ; chaque portail mène à son monde.
- On peut tomber dans le vide entre les îlots : on reprend au dernier sol, avec une blessure. Dire si c'est gênant (garde-fous à ajouter ou non).
- Lisibilité : noms des portails, taille des ponts, cristal et anneaux au-dessus du centre, ruines au loin.

## CoreDive 3D : décors des 4 mondes selon la charte (2026-12-18)
Entrer dans chaque monde depuis le HUB.
- Galeries Verdoyantes : vert, grands arbres, arches moussues, cristal vert. Mines Obscures : ambre, portiques de poutres avec lanterne, éboulis. Îles Célestes : bleu, arches brisées. Descente vers le Noyau : rouge, pics, flaques de lave.
- Dire si une couleur est trop forte ou trop sombre, et si un grand décor gêne (ils se traversent, sans collision).
- Jouer le 3e monde en entier : le parcours automatique y a échoué 1 fois sur 3 cette nuit.

## C-Studio : en-tête identique et écran « Header » (2026-12-18)
- Passer d'un onglet à l'autre : le logo et le titre ne bougent plus ; un nom long est écrit plus petit dans la même boîte.
- Réglages > Mise en page > « Header » : déplacer le logo ou le titre, enregistrer, vérifier sur trois onglets que le réglage est le même partout.

## C-Studio : animations, lots 0 et 1 (2026-12-18)
Appuyer sur F5. Sous « Écran 1 2 3 », l'interrupteur « Animations : Complètes / Discrètes / Aucune ».
- Changer d'onglet : le contenu arrive en fondu glissé, l'icône du groupe actif s'allume en or.
- Déplier une section (Studio, Tests) : elle se déroule avec un liseré doré, le triangle tourne. Replier : immédiat.
- Boutons dorés : lueur et légère montée au survol, enfoncement au clic. Touche Tab : anneau doré net partout.
- « Aucune » : plus rien ne bouge (le robot non plus). Le choix est gardé après F5.
- À la manette : vérifier que rien n'est ralenti ni décalé ; dire si l'interrupteur est mal placé.

## C-Studio : animations, lot 2 (2026-12-18)
Appuyer sur F5.
- Consoles : « Ça marche » montre une coche dorée sur le bouton ; un enregistrement refusé secoue le bouton et laisse un liseré rouge brique.
- Chat : une réponse qui arrive glisse avec un fond or qui s'estompe ; l'historique ne s'anime pas à l'ouverture. Un envoi refusé secoue le formulaire.
- Pastille rouge : petit rebond quand son nombre augmente.
- Orchestrateur : le point vert d'un agent qui travaille pulse dans la liste ; un point or apparaît sur l'icône « Agents » de la barre (mis à jour seulement quand l'Orchestrateur est affiché).
- Dire si le rouge brique et l'or clair conviennent sur le parchemin.

## C-Studio : animations, lot 3 (2026-12-18)
Appuyer sur F5.
- Jeux : une carte survolée monte de 2 px avec une lueur ; « Lancer » et « Tester » restent faciles à cliquer.
- Barre de gauche : lueur douce au survol d'une icône. Sélecteur « Écran » : un cadre doré glisse vers l'écran choisi.
- « Tout déplier » : les sections s'ouvrent en cascade. « Envoyer » : éclat bref au clic.
- Consoles : valider une étape remplit son numéro d'or ; « Actualiser » montre une flèche qui tourne pendant la lecture.
- À la manette : appuyer sur A dès qu'une carte est choisie, vérifier que l'action part tout de suite.


## C-Studio : animations, lot 5, ouverture (2026-12-18)

- Fermer puis rouvrir C-Studio : le logo apparaît seul sur fond nuit avec un halo, puis les panneaux se dessinent ; durée d'environ 1 seconde, sans saccade.
- Appuyer sur F5 dans la même session : l'ouverture ne se rejoue pas.
- Cliquer ou appuyer sur une touche après le début : l'ouverture s'interrompt et l'appli est utilisable tout de suite.
- Interrupteur sur « aucune » puis réouverture : pas d'ouverture.

## CoreDive 3D : salles en îlots du 3e monde (2026-12-18)

- Jouer le 3e monde jusqu'à une salle faite d'îles flottantes : aucune île ne recouvre un portail, et l'arrivée dans la salle se fait sur une île, pas dans un bloc.
- Dans une salle de ce type avec un escalier en spirale : il se monte sans saut impossible.

## C-Studio : guidage pas à pas des tests manuels (2026-12-18)

- Page Tests, déplier un jeu, « Me guider » : un contrôle à la fois, avec son rang et une barre d'avancement.
- « Ça marche » passe au suivant ; « Ça bloque » sans remarque demande une phrase ; « Plus tard » passe sans valider.
- « Bilan » liste chaque contrôle avec son verdict ; fermer puis rouvrir reprend au premier contrôle sans verdict.
- À la manette : les boutons du guidage se choisissent et se valident.
- Bas de la page Tests, « C-Studio et hors jeux », « Me guider » : les contrôles de l'appli et du Duel de la Clairière défilent de la même façon.

## Reprise à l'identique de studio_jeux après un redémarrage (2026-12-18)

- Avant d'éteindre : `python run_systeme.py voir` liste les sessions, « oui » devant celles à rouvrir.
- Après le redémarrage et le `/start` : chaque agent marqué « oui » revient dans une fenêtre de terminal, avec sa conversation, à la place et à la taille d'avant (réduit s'il l'était) ; C-Studio se rouvre à sa place.
- DESIGN, qui tournait dans VS Code, revient dans un terminal avec sa conversation.
- Aucun agent ne reprend une action seul : chacun attend un message.
- Créer le fichier vide `_contexte/pas_de_relance` puis refaire `/start` : rien n'est relancé.

## C-Studio : icône Réglages et onglet Versions de l'Atelier (2026-12-19)

À faire après un redémarrage de C-Studio (bandeau de fermeture, aucun jeu en cours).
- Menu latéral : le groupe « Réglages » montre une icône (engrenage et clé), dans le même style que les quatre autres ; elle reste lisible quand le groupe est actif.
- Création, Assets : un cinquième onglet « Versions » apparaît après « Mes variantes ».
- Onglet Versions : les assets s'affichent avec leurs versions côte à côte, la date et le modèle sous chaque vignette ; « Actualiser » relit la liste.
- Onglet Versions : rail de puces à gauche (nom et nombre de versions), un seul asset affiché, ses cartes se partagent toute la largeur ; « Plusieurs versions seulement » filtre le rail ; les flèches changent de page et affichent le premier asset de la page.
- Aucun défilement dans l'onglet Versions.
- À juger : les aperçus de CoupFatal sont presque noirs (un point rouge au centre) ; dire si l'aperçu fourni par DESIGN est à refaire.
- Les onglets 3D, 2D, Sons et Mes variantes fonctionnent comme avant.

## C-Studio : clip promo avec musique (2026-12-20)

- Création, Vidéos : `c-studio_promo_v1_musique.mp4` est en haut de la liste (25,6 s) ; le lire avec le son.
- Attendu : la musique démarre avec l'image, volume correct, fondu sur la dernière seconde et demie.
- À juger : la musique convient-elle au clip (montée telle quelle, sans calage sur les plans) ; garder ou retirer le brouillon muet de la liste.
- Chat : le bouton « Demander à la session » n'est plus grisé quand la session écoute ; envoyer une demande et constater qu'elle arrive.

## C-Studio : Mise en page, thème, profils et réglages visuels (2026-12-20)

Appuyer sur F5. Réglages, « Mise en page ».
- Section « Thème » : changer une couleur ou la police, l'effet se voit tout de suite ; « Enregistrer le thème » le garde après F5. À savoir : seuls le texte clair, l'encre des cadres et la police changent, les fonds et cadres peints restent tels quels.
- Section « Profils » : donner un nom, « Enregistrer sous » ; « Charger » remet les réglages du profil ; « Supprimer » demande une confirmation.
- Section « Export et import » : « Exporter le document » télécharge un fichier ; le réimporter demande une confirmation ; un fichier quelconque est refusé avec un message.
- « Écran à modifier », Jeux, choisir « Chat » : section « Visuel » (taille du texte, marge, opacité ; « Coins arrondis » grisé avec son explication) ; « Appliquer à tous les écrans » recopie le réglage du chat sur les autres écrans.
- Aucun défilement dans l'onglet ni dans le panneau.
- Vérifié à ce jour : navigateur invisible seulement (thème, profil enregistré, opacité) ; charger et supprimer un profil, export, import et « Appliquer à tous les écrans » jamais essayés.
- Pour tout annuler : « Tout réinitialiser ».
