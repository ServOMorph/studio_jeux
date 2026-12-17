# Tranche 10 : chat par écran et captures de zone

Demande de l'utilisateur, reçue par le chat de l'appli le 2026-12-17 13:35.

Travail dans `CODEUR/atelier/studio/`, essais sur le port 4198. Base : commit 5d13620.

## 1. Écran courant
- Chaque message porte `ecran` : `{"id": "<onglet>[/<projet ou élément ouvert>]", "titre": "<libellé lisible>"}`.
- Le panneau de chat affiche le titre de l'écran courant.

## 2. Une conversation par écran
- Le panneau n'affiche que les messages de l'écran courant et se redessine au changement d'écran. Le texte en cours de saisie et les captures jointes restent attachés à leur écran.
- `claude -p` (repli) : un `session_id` par écran.
- « Nouvelle conversation » archive seulement l'écran courant.
- Une réponse en attente sur un écran ne bloque pas l'envoi sur un autre.
- Une réponse arrivée sur un autre écran est signalée (pastille sur l'icône de l'onglet dans la barre de gauche).
- Les messages déjà enregistrés sans écran restent visibles sur l'écran d'accueil. Aucune perte d'historique.
- La lecture vocale (`chat:messages`) ne doit pas relire les anciens messages au changement d'écran.

## 3. Captures de zone
- Bouton « Capture » près du champ : le serveur ouvre la sélection de zone de Windows (`os.startfile("ms-screenclip:")`, route POST) ; au retour sur la fenêtre, l'image du presse-papiers est jointe (`navigator.clipboard.read`), et Ctrl+V dans le champ fait la même chose (repli si la lecture est refusée, avec message clair).
- Vignettes avant envoi, retirables ; plusieurs captures par message (4 au plus) ; message possible avec capture seule.
- Stockage `donnees/captures/<uuid>.png` (hors git). PNG seulement (signature vérifiée), 10 Mo au plus. La limite générale de 64 Ko reste en place sur les autres routes. Nom de fichier choisi par le serveur ; service en lecture limité à ce dossier.
- Vignettes visibles dans l'historique.
- `/api/chat/attente` renvoie pour chaque message `ecran` et `captures` (chemins absolus). Le repli `claude -p` reçoit l'écran et les chemins en tête du message.

## Contraintes
- Aucune installation ni bibliothèque tierce nouvelle.
- Mêmes contrôles Host/Origin sur les nouvelles routes.
- Page sans défilement à 1920x1040 et 1280x720.
- Tests pytest (dont route de capture : faux PNG refusé, taille, ouverture de `ms-screenclip` simulée).

## Livraison
Liste des fichiers modifiés, résultat de pytest, et ce qui n'a pas pu être constaté (la sélection de zone réelle demande un geste de l'utilisateur).
