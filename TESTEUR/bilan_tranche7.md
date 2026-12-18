# Contrôle de la tranche 7 et non-régression (ad3fdd3), 13h09

Instance isolée 4199, données et APPDATA temporaires. Visionneuse pilotée sur une copie, par événements simulés.

## Six critères

| Critère | Verdict | Ce qui a été vu |
|---|---|---|
| 1. Sept projets, état réel | Constaté | 8 cartes pour 7 projets ; dates de dernier commit conformes à git (Nuit, Nino, Jeux_2D, LoomKeeper, PixelArt). Comptes d'actions et de tests manuels non recomptés cette fois. |
| 2. Lancer Nuit et ses tests | Constaté | Lancement, second lancement refusé, fermeture détectée ; tests en 111 s : 477, 0 échec, résultat lisible. |
| 3. Retour enregistré et reçu | Constaté pour l'enregistrement | Écrit dans le `retours.json` du jeu (APPDATA isolé), statut et réponse conservés. Lecture par le jeu non rejouée. |
| 4. Écrire à Claude | Constaté | Un message, réponse en 4 s, mise en forme rendue, nouvelle conversation. Le suivi sur un second message n'a jamais été essayé. |
| 5. Micro et réponse entendue | Préparé | Refus propre : session « studio_jeux » non déclarée. Ni enregistrement ni lecture essayés. |
| 6. Qui travaille, sur quoi | Constaté (activités déclarées) | Quatre métiers, statut, tâche et heure. |

## Les quatre défauts de la tranche 6 : corrigés

Pose remise au repos (Idle, Death, Idle, Arrêter) ; aucun sommet sous le panneau (bras, berline, .gltf) ; fil de fer lisible ; classement de licence en quatre classes avec extrait. Aussi : onglets sur une ligne à 1280, plus d'erreurs de texture sur le .gltf, « Lire » et « Arrêter » grisés sans animation.

## Défauts restants

1. **Important : fausse « licence libre confirmée ».** Les 15 images de `assets/ui/art/titres/` (Nuit Cendrée) héritent de la ligne de la police : « assets/fonts/Cinzel.ttf, Titres de l'interface, SIL Open Font License ». Le mot « Titres » y correspond au nom du dossier `titres` (`assets.py`, `_citations`, repli sur le nom de dossier). Aucune ligne de `LICENCES.md` ne cite ces images.
2. **À valider : « usage restreint » pour « sans fichier de licence ».** 34 fichiers `labo/*.glb`, les `props`, `quaternius`, tombes, textures sont en rouge alors que le texte dit « CC0 (déclarée) ». C'est non prouvé plutôt que restreint ; « licence à vérifier » serait plus juste.
3. Mineur : l'avis « N fichier(s) masqué(s) » ne suit pas le filtre (« 80 masqués » sous 1 résultat).

## Cinq classements et plus, relus dans le texte

| Fichier | Classe | Juste ? |
|---|---|---|
| `voitures/berline_bleue.glb` | libre | Oui (CC0, LICENCE.txt voisin) |
| `ui/art/titres/chiffre_0.png` | libre | **Non** (défaut 1) |
| `gdquest_arms/fps_arms.glb` | restreint | Oui (CC BY-NC-SA 4.0) |
| `labo/*.glb` | restreint | Discutable (défaut 2) |
| `codex_labo/Arche.glb` | à vérifier | Oui (non cité) |
| `cinematique/rendus/brume/f.wav` | inconnue | Oui (aucun fichier de licence au-dessus) |

## Tranche 7, constaté

- Onglets 3D 176 / 2D 383 / Sons 110 ; pagination par 24 ; « Tout le projet » : 469 et 116.
- Image : dimensions, transparence, damier, rendu sans lissage, zoom x8.
- `enemy_flyer_fly_sheet` : 6 x 1, six images vues de 112 x 80 ; 99 images refusé ; réglage relu après rechargement.
- Son : durée affichée, lecture qui avance, sans erreur (rien écouté).
- Route d'aperçu : 404 pour identifiant inconnu, chemin, autre projet, projet inconnu, fichier 3D.
- Réglage 3D réel : enregistré depuis la page, relu, transmis à la visionneuse ; bouton de la visionneuse : fichier écrit.
- Projets : 0 créé, 0 supprimé, 4 caches `.godot` de Nuit modifiés (lancement et tests). Serveur 4199 arrêté, aucun jeu ni Godot restant.
