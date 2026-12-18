# Contrôle de la correction des licences et de la tranche 8 (eb93ea7), 13h16

Instance isolée 4199, APPDATA temporaire.

## Licences

- Les 15 images de titres ne sont plus « libre ». Nuit Cendrée : libre 16, restreint 9, à vérifier 595, inconnue 141 (comptes confirmés).
- `voitures/LICENCE.txt` (CC0) couvre les 8 `.glb`, nommés un à un. Les 8 `_0.png` ne sont pas nommés : ce sont les textures sorties des `.glb` (« texture embarquée », même pack). Couverture juste.
- Autres projets, aucun autre faux « libre » repéré : Nino 1 (`addons/gut/icon.png`, licence MIT de son dossier) ; CoreDive 39 (ligne par fichier dans `LICENCES.md`, mention CC0) ; IA_Life 6 (`License.txt` du dossier). PixelArt 0. Les pages d'origine citées n'ont pas été consultées.

## Défauts

1. **Fichiers sensibles qui passent** : `githubtoken.txt`, `api_keys.txt`, `mots_de_passe.txt` sont listés et cherchables. Le brief demandait d'exclure tout nom contenant `token`, `password`… ; `documents.py` ne teste que des mots entiers avec préfixes prévus, et ignore `api_key` et « mot de passe ». Aucun nom de ce genre vu dans les projets réels.
2. **Case « Tout le projet » (Documents)** : décochée, elle s'affiche en carré sombre, comme cochée (`captures/t8_1280.png`).
3. **Onglets sur deux lignes entre 1501 et 1600 de large au moins** (une ligne à 1920 et à 1500 ou moins).

## Constaté conforme

- Faux projet : `.env*`, `api_token.txt`, `secret.md`, `passwords.txt`, `credentials.md`, `jeton.txt`, dossier `secrets/`, jonction vers l'extérieur : absents ; `tokenizer.md` présent.
- 404 pour identifiant inconnu, `..\`, `../`, chemin absolu, `.env`, image demandée sur un texte ; liens vers l'extérieur ou un fichier exclu non résolus. Hôte étranger et `Origin: null` : 403.
- Fiches Nuit et Nino : sections de tests manuels et renvois « réf: » ouvrent le bon document.
- Documents : groupes, masqués et « Tout le projet », recherche, tableau, cases, titres, lien relatif suivi, images.
- Maquette (`sandbox allow-scripts`) : rendue ; `fetch`, `sendBeacon`, formulaire, `window.open`, accès au parent et au cadre principal sans effet. Cadre renvoyé volontairement vers l'application : il charge la page, mais toute requête d'API par script est refusée (403), aucune donnée affichée.
- Projets : voir la sortie de `etat_projets.py` ; aucune écriture de l'application.

## Non essayé

Grands fichiers de plus de 1 Mo, dossiers de plus de 2000 fichiers, jeu à la main du lecteur.
