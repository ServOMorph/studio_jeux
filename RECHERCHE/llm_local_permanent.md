# LLM local permanent (tri, relais, chat de C-Studio) — 2026-12-17

## Recommandation
Ne pas installer de LLM permanent sur le GPU. Écrire le tri et le relais en code (règles), garder Haiku pour le chat.
Si l'on veut vérifier : essai borné d'un petit modèle sur CPU, pour le tri seul, avec 20 demandes réelles
étiquetées ; adopter si au moins 19/20 et réponse sous 3 s. Avant le 23 : ne rien changer.

## Mesuré ou lu
- GPU : RTX 4060, 8188 Mio ; 6405 Mio occupés (87 %) au moment du relevé, aucun modèle Ollama chargé.
- Chat actuel (Haiku, 5 dernières mesures de `donnees/`) : premier mot 8 à 33 s ; par échange, 1 200 à 11 300 jetons
  écrits en cache, 2 900 à 32 200 lus en cache, 360 à 1 840 en sortie.
- Ollama installés (utiles) : gemma3:1b (0,8 Go), llama3.2:3b (2,0), gemma3:4b (3,3), qwen2.5:7b (4,7), gemma4:12b (7,6).
- llama3.2:3b sur GPU partagé : 0,64 s par appel court en direct, 5,6 s par le portail (`benchmark_texte_methodes.md`, 2026-11-21).
- LFM3 1.7b (VertIA) : 2 297 Mio de VRAM, environ 145 jetons/s ; 2,5 à 10 s sur les cas lus (réflexion incluse).
- gemma4:12b en dialogue : 77 à 126 s par tour (`conception_retouche_dialoguee.md`).

## Gain attendu
- Tri : quasi nul en jetons s'il reste dans le chat ; réel seulement s'il évite de réveiller une session Claude
  (volume de ces réveils non mesuré).
- Relais : nul. Acheminer un message vers une session ne demande pas de modèle.
- Chat : un modèle local n'a pas la lecture des fichiers (Read, Grep) du chat actuel sans outillage à écrire ;
  qualité et latence avec contexte d'écran non mesurées.

## Partage du GPU
Toute charge GPU passe par le jeton `vram_lock.py`. Un modèle permanent le garderait ou le contournerait,
et prendrait 2 à 8 Gio sur 8 : images, vidéo et 3D de VertIA bloquées ou en échec mémoire.
Prise du jeton à la demande : 120 à 300 s d'attente, incompatible avec un chat.
CPU seul (`num_gpu: 0`) : pas de conflit VRAM ; vitesse non mesurée ici.

## Risques
- Mauvais tri silencieux : demande perdue ou envoyée à la mauvaise session.
- Demandes d'autres sessions traitées comme des ordres par un petit modèle : ne lui donner aucun droit d'action.
- Ollama ouvert en local : RAM et CPU pris pendant les jeux et les rendus.
