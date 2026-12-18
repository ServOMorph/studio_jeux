# Bilan tranche 14 (fdda3ae), 2026-12-17

Instance d'essai sur 4199, navigateur sans fenêtre, fausse manette. outils/promo lu seulement.

## Défaut

- **Mineur : erreur de lecture de la liste affichée « Aucune vidéo »** (videos.js, chargerVideos) : une réponse 500 ne se distingue pas d'un dossier vide.

## Conforme

- Liste du brouillon réel (nom, date, 26 s pour 25,6 s lus par le navigateur) ; lecture et saut à 60 % ; « Actualiser » ne relance pas la lecture.
- Portrait 1080x1920 entier, aucun défilement de page à 1280x720 et 1920x1040, manette active ou non ; aucun texte sous 11 px.
- Routes : noms hors liste, traversée (encodée ou non), lecteur C:, autre casse, dossier nommé .mp4 : 404 ; hôte et origine étrangers 403 ; POST et DELETE 405.
- Range : 206 (début, milieu, suffixe), 416 hors limites, invalide ou plages multiples.
- Dossier absent ou vide : liste vide, lecteur masqué ; MP4 abîmé ou vide : « durée inconnue » ; nom avec balise affiché en texte.
- Manette : tout atteignable, A lit et met en pause, A choisit un clip, LB/RB, B vers la barre.

## Non constaté

- Son (brouillon muet), plein écran, manette réelle, plusieurs clips dans le dossier réel, fichier en cours d'écriture pendant la lecture.

Scripts : controle_tranche14_routes.py, parcours_tranche14.py. Captures : captures/t14_videos_*.png.
