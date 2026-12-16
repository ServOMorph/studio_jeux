# Veille GitHub / documentation - Godot 4.5, studio de jeux

Date de la recherche : 2026-12-16. Recherche documentaire seule : rien installé, téléchargé ni exécuté.
Convention : « non vérifié » = information non lue sur la page ouverte. Les dates de releases sont données sans année quand la page ne la précise pas.
Contexte important : plusieurs pages indiquent des versions Godot plus récentes que 4.5 (4.6, 4.7, 4.8). Le projet est en 4.5 : épingler les versions d'outils compatibles 4.5.

## 1. Tests automatisés en ligne de commande

| Nom | URL | Licence | Activité / compat 4.5 | Apport | Risques |
|---|---|---|---|---|---|
| GUT | https://github.com/bitwes/Gut | MIT (lu) | Releases : 9.7.1 (10 juil.), 9.6.1 marquée Latest, 9.5.0 (16 sept.) = « Godot 4.5 minimum » ; 9.6.0 = 4.6, 9.7.0 = 4.7. Pour 4.5 : 9.5.0 (README). | CLI documentée : `godot -s addons/gut/gut_cmdln.gd -d --path . -gdir=... -gexit`, export JUnit XML (`-gjunit_xml_file`), code de sortie 0 si OK / 1 si échec. Doc : https://gut.readthedocs.io/en/latest/Command-Line.html | La page CLI ne mentionne pas `--headless` (à tester soi-même avec `--headless` en plus : non vérifié). Il faut épingler 9.5.0 (les versions ultérieures visent 4.6/4.7). |
| gdUnit4 | https://github.com/MikeSchulze/gdUnit4 (l'URL gdUnit4/gdUnit4 renvoie 404) | MIT (lu) | v6.2.3 (1er nov.), 6.0.x = base Godot 4.5.0 ; 6.x compatible 4.5 d'après le README ; master v7.0.0 ne supporte PAS la 4.5. | « Command Line Tool » pour CI, rapports HTML et JUnit XML, action GitHub gdunit4-action. | Le README ne documente pas la commande `runtest` ni le comportement en `--headless` (page FAQ CI en 404) : non vérifié. Épingler une 6.x, pas master. Historiquement plus lourd (plugin éditeur) : non vérifié. |
| Tests maison via `--script` | https://docs.godotengine.org/en/4.5/tutorials/editor/command_line_tutorial.html | Doc officielle | Options lues : `--headless`, `--script`, `--check-only`, `--import`, `--quit`. | Aucun code tiers : un script SceneTree qui charge les scènes, vérifie et fait `quit(code)`. `--check-only` donne un contrôle de syntaxe GDScript. | Les arguments inconnus sont ignorés sans avertissement (faute de frappe silencieuse). Codes de sortie généraux non documentés sur cette page. |

Verdict provisoire : GUT a la CLI la mieux documentée (options, JUnit, code de sortie lus). gdUnit4 est crédible mais sa CLI n'a pas pu être lue. À trancher par un essai de l'utilisateur.

## 2. Réseau multijoueur

| Nom | URL | Licence | Activité / compat | Apport | Risques |
|---|---|---|---|---|---|
| netfox (netfox, noray, extras) | https://github.com/foxssake/netfox | MIT (lu) | Dernière release lue : v1.49.12 (23 nov., année non lue). README : « Godot 4.x supported », 4.5 non cité explicitement ; exemples écrits pour 4.1. | Rollback netcode, prédiction client, réconciliation, synchro d'horloge, interpolation, debugger de rollback, simulateur de conditions réseau, intégration noray (NAT punchthrough / relais). | Compat exacte 4.5 : non vérifié (doc des versions supportées non lue). Branche netcode FPS annoncée expérimentale. Modèle pensé client/serveur ; adaptation à l'hôte-joueur à valider. Code tiers à auditer. |
| Démos réseau officielles | https://github.com/godotengine/godot-demo-projects/tree/master/networking | MIT (lu) | Branche master = dev ; choisir la branche correspondant à la version stable. Contenu du dossier non lu. | Références officielles (ENet, RPC, MultiplayerSynchronizer). Sans dépendance. | Contenu exact non vérifié. |
| Doc high-level multiplayer | https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html | Doc officielle | Existe pour 4.0 à 4.8. | Basée sur ENet, UDP : port à ouvrir en UDP ; MultiplayerSynchronizer envoie les propriétés de l'autorité vers les pairs ; ENet, WebRTC, WebSocket. | Bonnes pratiques spécifiques « duel à 2 avec hôte » : pas trouvées de source fiable. Un gist communautaire (non officiel) conseille de fixer l'autorité avant `_ready()`. |
| Tailscale | https://tailscale.com/kb/1139/tailscale-vs-zerotier/ | Service propriétaire (clients partiellement ouverts : non vérifié) | Comparatif lu en résumé de recherche. | Alternative à ZeroTier en couche 3, suffisant pour ENet/UDP. | Les sources disent que ZeroTier reste meilleur pour le broadcast couche 2 (inutile ici). Conditions du palier gratuit : non vérifié. |
| NetBird | https://netbird.io | Non vérifié | Service géré gratuit « jusqu'à 5 utilisateurs » (source : site NetBird, partial). | Alternative open source à Tailscale. | Auto-hébergement complexe (OIDC obligatoire, d'après les sources). Source = éditeur, à relativiser. |
| Steam (SteamMultiplayerPeer) | https://github.com/expressobits/steam-multiplayer-peer ; GodotSteam intègre un MultiplayerPeer | Non vérifié | Asset Library : v0.2.5 pour Godot 4.4 (compat 4.5 non vérifiée). Le dépôt GodotSteam-MultiplayerPeer autonome est dit retiré, fonction fusionnée dans GodotSteam 4.x, avec option `server_relay`. | Relais Steam (SDR) et NAT traversal gratuits via Steam, remplace ZeroTier à la publication. Drop-in pour ENetMultiplayerPeer. | Pas compatible avec les canaux ni le mesh (d'après la source). Dépend du compte Steam / AppID. |
| GodotSteam | https://codeberg.org/godotsteam/godotsteam (déplacé de GitHub : le dépôt GitHub GodotSteam/GodotSteam est en lecture seule et renvoie vers Codeberg) | Non vérifié (page Codeberg non ouverte) | Asset Library : « GodotSteam GDExtension 4.4+ », versions vues 4.17 / 4.20 / 4.24 / 4.5.4 sans ordre, SDK Steamworks 1.63. | Intégration Steamworks (succès, lobbies, relais) pour la sortie Steam. | Version exacte compatible 4.5 : non vérifié. Binaires tiers à valider. |

## 3. Pilotage de Godot par un agent IA

| Nom | URL | Licence | Activité / compat | Apport | Risques |
|---|---|---|---|---|---|
| gdtoolkit (gdlint, gdformat, gdparse) | https://github.com/Scony/godot-gdscript-toolkit | MIT (lu) | Release 4.8.0 (13 déc., année non lue) ; 4.5.0 (9 oct.) ajoute `@abstract`. Compat 4.5 non écrite explicitement. 4.8.0 exige Python >= 3.11. | Lint et formatage GDScript en CLI (`gdlint`, `gdformat`), sortie JSON GitLab, pre-commit. Contrôle statique sans lancer Godot. | Python requis. `gdformat` peut détruire du code : toujours sous git. Parseur parfois en retard sur la syntaxe récente : non vérifié. |
| Contrôle natif Godot | https://docs.godotengine.org/en/4.5/tutorials/editor/command_line_tutorial.html | Doc officielle | Lu : `--headless`, `--import`, `--export-release/--export-debug <preset> <path>`, `--check-only`. | Base de l'import/export automatisé, sans code tiers. En CI sans GPU, `--headless` est requis pour exporter. | Le dossier de destination de l'export doit exister. |
| godot-ci (image Docker) | https://github.com/abarichello/godot-ci | MIT (lu) | 119 commits ; releases non listées ; un résultat de recherche cite une image mise à jour pour 4.6 (janv. 2026, source secondaire). | Image Docker pour exporter en CI (GitHub Actions / GitLab). | Tags précis pour 4.5 : non vérifié. Image tierce, à épingler par digest. |
| firebelley/godot-export, setup-godot | https://github.com/firebelley/godot-export ; marketplace « setup-godot » | Non vérifié | Cités par recherche seulement. | Actions GitHub d'export. | Non ouverts : non vérifié. |
| godot-ai (hi-godot) | https://github.com/hi-godot/godot-ai | MIT (lu) | 1 360 commits. README : Godot 4.7+ pour nouvelle installation, donc hors 4.5. | MCP vers l'éditeur ouvert : scènes, scripts, signaux, validation de syntaxe, tests. | Incompatible 4.5 d'après le README. Télémétrie activée par défaut. Exécute du code du projet avec les droits de l'utilisateur. |
| Coding-Solo/godot-mcp | https://github.com/Coding-Solo/godot-mcp | MIT (lu) | 60 commits, 38 issues et 37 PR ouvertes ; date du dernier commit non lue. UID : Godot 4.4+ ; Node.js 18+. | Lancer l'éditeur/projet, récupérer sortie console et erreurs, créer scènes, ajouter nœuds. | Écrit dans le projet ; auto-approbation proposée dans l'exemple de config (à ne pas activer). Un élément dans l'onglet sécurité (contenu non lu). |
| Autres MCP Godot | hybridindie/godot-mcp (4.4+), satelliteoflove/godot-mcp, tomyud1/godot-mcp, ee0pdt/Godot-MCP, yanhuifair/Godot-MCP | Non vérifié | Résumés de recherche uniquement, pages non ouvertes. | Variantes (undo, captures, journal d'erreurs). | Maturité, licences, sécurité : non vérifié. Beaucoup de choix : risque de dispersion. |

Remarque : pour un agent qui écrit déjà des .tscn/.gd en texte et lance Godot en CLI, un MCP n'est pas indispensable ; ses avantages (captures, état éditeur) viennent au prix d'un code tiers privilégié. Générateur ou validateur dédié de .tscn : aucun projet fiable trouvé, non vérifié. La validation passe par `--headless --import` puis chargement des scènes par un script de test.

## 4. Mixamo vers Godot 4

| Nom | URL | Licence | Activité / compat | Apport | Risques |
|---|---|---|---|---|---|
| Doc officielle Retargeting 3D Skeletons | https://docs.godotengine.org/en/4.5/tutorials/assets_pipeline/retargeting_3d_skeletons.html | Doc officielle | Existe pour 4.4 à 4.7 et latest. | BoneMap + SkeletonProfileHumanoid, mapping automatique à l'assignation du profil. Pose de référence en T-pose exigée ; ne pas utiliser « Transform as Node » pour le rig. | Texte complet non relu : détails à confirmer en l'ouvrant. |
| Article « Animation retargeting in Godot 4.0 » | https://godotengine.org/article/animation-retargeting-in-godot-4-0/ | Officiel | Date non lue. | Import du FBX d'animation avec option « As AnimationLibrary », mêmes BoneMap/profil. | Décrit 4.0 : à recouper avec la doc 4.5. |
| MixaBridge | https://www.godotengine.org/asset-library/asset/5096 ; dépôt https://github.com/uzairdeveloper223/mixabridge | MIT (lu) | v1.0.2, 31 mai 2026, Godot 4.4+. | Auto-map de plus de 80 os Mixamo, réglages de retarget, création de l'AnimationLibrary. Exige des FBX d'animation exportés sans skin. | Auteur individuel, projet récent, un seul numéro de version vu. Code du dépôt non audité. Alternative sans code tiers : préréglage BoneMap sauvegardé en .tres + import par lot via script. |
| Fils du forum Godot | https://forum.godotengine.org/t/mixamo-animation-retarget/137067 ; https://forum.godotengine.org/t/retargeting-mixamo-animations-fails/39619 | n/a | Contenu non ouvert. | Pièges signalés en résumé : modèle non T-pose, hanche devenue racine après auto-rig, ancien plugin Mixamo possiblement cassé en 4.5+. | Informations de seconde main : non vérifié. |

Pièges FBX à garder en tête (non tous vérifiés) : T-pose obligatoire, FBX d'animation sans skin, pas de « Transform as Node », vérifier le nœud racine (Hips) et l'échelle. La doc indique aussi que les animations de ce type s'importent plus proprement avec « As AnimationLibrary ».

## 5. Assets 3D gratuits, usage commercial, clairière en forêt

| Nom | URL | Licence | Activité | Contenu / apport | Risques |
|---|---|---|---|---|---|
| Kenney Nature Kit | https://kenney.nl/assets/nature-kit | CC0 (lu) | Sortie 29 avril 2020 | 330 assets, tags arbre, rocher, feuillage. Formats : non précisés sur la page. | Style bas poly très simple ; ancien. |
| Quaternius Stylized Nature MegaKit | https://quaternius.com/packs/stylizednaturemegakit.html | CC0 (lu), « personnel, éducatif, commercial » | Date non lue | 116 modèles : 40 arbres, 35 plantes/fleurs, 27 rochers, herbe, buissons ; FBX, OBJ, Blend, glTF. Pas d'animaux. | La page parle d'une version Source payante Patreon (la version gratuite suffit ici). |
| Quaternius 150 lowpoly nature models / Ultimate Nature Pack | https://quaternius.itch.io/150-lowpoly-nature-models | CC0 v1.0 (itch.io, vu en résultat de recherche) | Non lue | Pack bas poly arbres, rochers. | Contenu précis non vérifié. |
| Poly Haven | https://polyhaven.com/license | CC0 (lu), usage commercial autorisé, pas d'attribution | Actif (don Patreon encouragé) | HDRI, textures, modèles : sol, rochers, ciel pour la clairière. | Seuls les assets sont CC0 ; logos, rendus d'exemple, textes exclus. Modèles généralement plus lourds. |
| OpenGameArt « rabbit 0 » (CDmir) | https://opengameart.org/content/rabbit-0 | CC0 (annoncé par la fiche) | Date non lue | Lapin rigué et animé, fichiers .blend et FBX. | Qualité et nombre d'animations non vérifiés. Rig à vérifier. |
| Pack Quaternius d'animaux | non trouvé | non vérifié | non vérifié | Une recherche n'a pas permis de confirmer qu'un lapin existe dans un pack Quaternius. | Ne pas supposer son existence. |

Note de prudence : une fois les fichiers récupérés, vérifier la licence sur la page de téléchargement du moment et conserver une copie de cette page dans le dépôt (preuve).

## 6. Structure de dépôt multi-jeux Godot

| Approche | Source | Apport | Risques |
|---|---|---|---|
| Un dépôt « addons communs » monté en sous-module git dans chaque jeu | Gist Jummit (https://gist.github.com/Jummit/e0c1e3872f6d0ed7a12688ed0931ceac) ; gist QueenOfSquiggles (branche `submod-addon`) | Code partagé versionné, version épinglée par jeu. | Sous-modules : maniement délicat sous Windows, mise à jour explicite (non vérifié en pratique). Pas de source officielle Godot. |
| Sous-dépôt géré dans le dépôt principal | V-Sekai (https://v-sekai.github.io/manuals/decisions/20230803-subrepo-addon-management.html) | Addons dans le dépôt du jeu mais gérés séparément. | Décision d'un autre projet, non transposée. |
| Outil de synchro d'addons (GLAM) | https://gist.github.com/henriquelalves/610533feccfafc23130e84e8556b9187 | Copie des addons depuis des dépôts et enregistre les hashes de commit. | Outil communautaire, activité non vérifiée. |
| Monorepo (un dépôt, dossiers par jeu et `shared/`) | Pas de source Godot précise trouvée ; recommandation de bon sens, pas un fait de la recherche | Pas de sous-module, un seul commit par changement transversal. | `res://` d'un projet Godot ne sort pas de son dossier : le code partagé doit être copié ou lié (lien symbolique / jonction) dans chaque projet. Non vérifié. |

Les résultats sont minces sur une structure de studio documentée complète : ce sont des options, pas un standard établi.

## Recommandations (classées par gain attendu)

### A. Adoptables sans installer de code tiers

1. Boucle de validation par CLI Godot officielle : `--headless --import`, `--check-only`, puis un script `--script` qui charge chaque scène et sort avec un code d'erreur. Gain : détecte les .tscn/.gd cassés sans interface. Source : doc officielle 4.5 (lue).
2. Export par CLI officielle : `--headless --export-release "<preset>" <chemin>` (le dossier cible doit exister). Gain : build reproductible par l'agent.
3. S'appuyer sur la doc officielle de retargeting (BoneMap + SkeletonProfileHumanoid, T-pose, As AnimationLibrary) et sauvegarder un préréglage de BoneMap Mixamo réutilisable. Gain : pipeline d'animation fiable sans plugin.
4. Étudier le dossier `networking` des démos officielles et la doc high-level multiplayer avant d'écrire le réseau (ENet UDP, MultiplayerSynchronizer, autorité). Gain : base solide du duel hôte-client.
5. Assets CC0 : Quaternius Stylized Nature MegaKit (arbres, herbe, rochers), Kenney Nature Kit, Poly Haven (sol, HDRI) ; lapin : fiche OpenGameArt « rabbit 0 ». Téléchargement manuel à faire par l'utilisateur ; archiver les pages de licence dans le dépôt.
6. Structure : décider dès le départ « monorepo avec dossier partagé » ou « dépôt d'addons en sous-module » ; ne pas dupliquer le code entre jeux.

### B. Demandent une installation (à faire valider par l'utilisateur)

1. netfox (MIT) : prédiction/rollback et simulateur de latence ; à essayer sur un prototype avant de s'engager ; compat 4.5 à confirmer dans sa doc.
2. Framework de test : GUT 9.5.0 (CLI la mieux documentée, JUnit, codes de sortie) ou gdUnit4 6.x ; essayer un seul des deux, en mode `--headless`, avant de choisir.
3. gdtoolkit (MIT) : `gdlint`/`gdformat` ; nécessite Python 3.11+ pour la 4.8.0 ; choisir une version compatible de la branche 4.x ; formatage seulement sous git.
4. Alternative à ZeroTier : Tailscale (service) ou, plus tard, relais Steam via GodotSteam/SteamMultiplayerPeer (gratuit avec Steam, à l'étape de publication).
5. MixaBridge (MIT, v1.0.2) : seulement si la méthode manuelle (A3) coûte trop cher ; auditer le code avant usage.
6. Image Docker godot-ci pour la CI : utile seulement si un dépôt distant est mis en place ; épingler la version.
7. Serveurs MCP Godot : faible priorité (godot-ai exige 4.7+, Coding-Solo écrit dans le projet) ; auditer avant tout essai.

## Non vérifié (récapitulatif)

- Commande `runtest` de gdUnit4 et son comportement en `--headless` ; page FAQ CI en 404.
- Comportement de GUT avec `--headless` (la page CLI ne le cite pas).
- Compatibilité exacte de netfox avec Godot 4.5 et conditions de son usage en mode hôte-joueur.
- Licence, dernière version et compatibilité 4.5 de GodotSteam (Codeberg non ouvert) et de SteamMultiplayerPeer.
- Conditions du palier gratuit de Tailscale et de NetBird ; licences des clients.
- Années de plusieurs dates de releases (pages sans année).
- Dernière date de commit de Coding-Solo/godot-mcp et contenu de son alerte de sécurité.
- Autres serveurs MCP Godot, godot-export, setup-godot : pages non ouvertes.
- Existence d'un générateur ou validateur .tscn dédié.
- Formats des fichiers du Kenney Nature Kit, contenu de l'Ultimate Nature Pack, qualité du lapin OpenGameArt.
- Pièges FBX/Mixamo détaillés : seuls ceux résumés par la recherche, non relus dans les pages.
- Structure de dépôt de studio : aucune source officielle ; liens symboliques non testés.
