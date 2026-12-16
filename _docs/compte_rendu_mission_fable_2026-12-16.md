# Compte rendu — mission Fable « studio de création de jeux vidéo » (2026-12-15 / 16)

## Ce qui est fait

| Élément | Vérifié ? | Moyen |
|---|---|---|
| Architecture du studio (`ARCHITECTURE.md`) : arborescence, chaîne de production, briques prévues, projets à intégrer | relu, non testable | — |
| Jeu `jeux/duel_clairiere` (Godot 4.5) : duel 3D à la troisième personne, 5 personnages Mixamo, poings, arc, arbres, lapins, endurance, saut, parade, esquive, jauge et 5 ultis, 2 manches gagnées, clairière | oui, en automatique | `python run.py reseau` : 4 duels complets entre deux instances sur cette machine, résultat identique hôte et client, les 5 personnages et leurs ultis joués |
| Règles chiffrées | oui | `python run.py tests` : 59 tests réussis, 0 échec |
| Exécutable Windows `build/DuelClairiere.exe` (159 Mo) | oui, en automatique | duel complet joué par deux exemplaires de l'exécutable, codes de sortie 0 |
| Rendu visuel | partiellement | 3 captures d'écran relues (menu, salon, partie) ; le mouvement n'a pas été vu |
| Système de test de Jeux_Claude porté (`commun/godot/addons/studio_playtest`, `outils/playtest`) et branché sur le duel | partiellement | 56 tests Godot et 37 tests Python réussis selon l'agent qui a fait le portage (doublures, sans micro ni modèle) ; journal d'événements réel produit par un duel avec `--playtest` |
| Téléchargements Mixamo : 5 personnages, 19 animations | oui | fichiers présents, importés par Godot |
| Veille GitHub (`_docs/veille_github.md`) | recherche seule | rien installé |
| Design dans `DESIGN/mvp_duel/` (`cadrage.md`, `gdd.md`) | relu | — |

## Ce qui n'a pas pu être fait, et pourquoi

- **Le critère de réussite n'est pas constaté.** Un duel entre deux joueurs distants n'a pas eu lieu : il faut deux personnes et deux machines. Le réseau n'a été éprouvé que sur l'adresse locale de cette machine. Contrôle à faire : `tests_manuels.md`.
- **Aucun essai au clavier et à la souris** : les robots de test injectent leurs intentions sans passer par les périphériques.
- **Étape 3 (5 questions) non tenue** : l'utilisateur est parti se coucher en demandant d'enchaîner. Dix choix ont été faits à sa place ; ils sont listés « à valider » dans `DESIGN/mvp_duel/gdd.md`.
- **Voix réelle non exécutée** : ni micro, ni transcription, ni réponse vocale. La session `studio_jeux` n'est pas déclarée dans `vram_lock.py` de VertIA.
- **Son, musique, armes visibles, effets des ultis** : non faits.
- **Les six projets existants** ne sont pas intégrés, seulement inscrits dans l'architecture et la feuille de route.

## Écarts avec la demande

1. Godot à la place d'Unreal (validé par l'utilisateur).
2. 5 personnages au lieu de 2 (demandé en cours de route).
3. Assets : la demande prévoyait les stores Epic/Unreal, puis les sites gratuits, puis Anim3D via Codex. Le décor et les lapins sont des formes simples générées par le code. Codex et Anim3D n'ont servi qu'à un test de liaison.
4. « Astra 6.3 en effort minimal » : le niveau le plus bas proposé par ce modèle est `low`. Le modèle n'est pas dans la liste autorisée de `politique_delegation.json` ; l'utilisateur a donné son accord oralement, le fichier n'a pas été modifié.
5. Quotas : aucun relevé ne m'a été transmis par la session de lancement pendant la mission. J'ai lu moi-même `~/.codex/quotas_etat.json`, dont le dernier relevé date de 00 h 34 (Fable 37 %, écart d'environ 10 points). Je ne connais pas la consommation réelle à la fin.
6. Lectures hors du périmètre annoncé : `D:\ServOMorph\Jeux_Claude` (demandé en cours de route), `~/.codex` (configuration et quotas, pour diagnostiquer Codex), le dossier Téléchargements.
7. Écritures hors de `studio_jeux` : fichiers Mixamo arrivés dans Téléchargements puis déplacés (3 doublons de cette session supprimés) ; données de test dans `%APPDATA%\Godot\app_userdata\Duel de la Clairiere` ; `lancement_fable.md` et son archive dans VibeObs (prévu par la mission).
8. Modèle réseau fondé sur la confiance entre les deux joueurs : aucune protection contre la triche.

## Modifications de `D:\ServOMorph\VibeObs\.claude\commands\lancement_fable.md`

Ancienne version archivée : `D:\ServOMorph\VibeObs\_archives\lancement_fable_2026-12-16_avant_mission_studio_jeux.md`.

1. Trois questions ajoutées à la formulation : outils et connexions requis (7), délégation et plafonds (8), conduite en cas d'absence de l'utilisateur (9). Les valeurs par défaut sont les plus prudentes : pas de délégation, arrêt en cas d'absence.
2. Trois clauses ajoutées au prompt : test réel de chaque outil avant tout travail ; accord préalable pour tout changement d'outil ou de technologie ; liste « à valider » pour les choix faits en l'absence de l'utilisateur.
3. Chemins absolus exigés dans le prompt.
4. Compte rendu : chaque élément dit s'il a été vérifié et comment ; un critère de réussite non constatable est annoncé comme tel.
5. Quotas : format de la ligne de relevé transmise à Fable ; Fable signale l'absence de relevé ; plafond et mesure précisés pour les autres services.

Non modifié, dans le doute : je n'ai pas ajouté de lecture directe du fichier de quotas par Fable, car cela aurait élargi les dossiers accessibles à la commande.

## Comment améliorer le processus

- Tester les outils avant de rédiger le prompt : Codex refusait le modèle avec l'ancien programme en ligne de commande, et le bon navigateur Chrome n'était pas celui piloté par défaut.
- Fixer la technologie avant la mission : le passage d'Unreal à Godot a été décidé après les questions d'alignement.
- Transmettre réellement les relevés de quota à la session Fable, ou lui donner un moyen de mesure autorisé.
- Prévoir dès le prompt le second joueur et le créneau du test à deux, puisque le critère de réussite en dépend.
- Un piège rencontré : Godot lancé depuis Python avec un chemin Windows à barres inverses reste bloqué sans message ; il faut des barres obliques.
