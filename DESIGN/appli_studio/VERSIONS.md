# Garder des versions de la maquette et les améliorer

La maquette sur laquelle on travaille est toujours dans `maquette/`. Les versions enregistrées sont
des copies figées dans `versions/`.

## Le cycle habituel

1. Demander des changements sur la maquette (ou les faire).
2. Regarder le résultat : `python run_versions.py ouvrir copie`
3. Enregistrer : `python run_versions.py enregistrer "boutons plus grands"`
4. Si cette version vous plaît, la garder : `python run_versions.py garder v002`
5. Si un essai ne vous plaît pas, revenir à la version gardée : `python run_versions.py repartir`

Les commandes se tapent dans un terminal ouvert dans `DESIGN/appli_studio`.
Vous pouvez aussi simplement demander à Claude : « enregistre cette version », « repars de la v002 ».

## Commandes

| Commande | Effet |
|---|---|
| `enregistrer "note"` | Nouvelle version (v001, v002, ...) |
| `lister` | Liste des versions |
| `ouvrir` | Galerie de toutes les versions |
| `ouvrir v002` | Ouvre une version |
| `ouvrir copie` | Ouvre la maquette en cours |
| `garder v002` | Désigne la version de base |
| `repartir` ou `repartir v002` | Recopie cette version dans `maquette/` |
| `aide` | Rappel des commandes |

La galerie peut aussi s'ouvrir par un double-clic sur `versions/index.html`.

## Ce qui est protégé

- Le programme ne modifie ni ne supprime jamais une version enregistrée.
- Avant de repartir, un travail non enregistré est sauvegardé automatiquement dans une nouvelle version.
- Une version retouchée à la main est signalée et ne peut plus servir de point de départ.
- L'application réelle lit directement `maquette/` : `repartir` écrase ou ajoute des fichiers mais
  n'en supprime ni n'en renomme aucun, donc les fichiers ajoutés depuis (nouvelles captures par
  exemple) y restent.

Chaque version pèse environ 15 Mo (copie complète avec les images).
