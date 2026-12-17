# Briefs à confier à des IA du cloud (roadmap du 23 décembre)

Chaque brief est autonome : colle-le tel quel. Aucun ne contient de nom de personne ni de donnée privée ; n'en ajoute pas. Les pièces à joindre sont indiquées.

---

## 1. Déroulé de la présentation et plan de secours (roadmap E6 et E12)
**À qui : Claude (claude.ai), conversation avec réflexion étendue.** Joindre : la planche des 12 écrans `_docs/moodboard_animations/moodboard_animations.png`.

```
Je prépare une démonstration de 10 à 15 minutes d'un logiciel que j'ai construit, « C-Studio », devant une seule personne : un étudiant de deuxième année d'école d'ingénieur en informatique, joueur (Elden Ring, Valheim, Project Zomboid), qui développe des jeux sur Roblox. C'est une surprise pour lui : le studio et les jeux lui sont offerts. Je veux qu'il soit impressionné, puis qu'il ait envie de s'en servir le soir même.

C-Studio est le tableau de bord d'un studio de création de jeux vidéo piloté par des agents IA, sur un PC, pilotable à la manette. La planche jointe montre ses 12 écrans : Studio (phases et métiers), Jeux (8 jeux, lançables d'un clic), Design, Assets (éditeur 3D et 2D), Vidéos (clip promo), Orchestrateur (monde animé des agents, vitesses, quotas, agents permanents), Équipe, Tests, R&D (file de recherche), Consoles (guides pas à pas avec schémas), Titrage (répertoire de polices générées), Manette, et un chat par écran qui parle à l'agent concerné. Les jeux montrables : un jeu de tir en vue subjective contre des zombies (le plus abouti), un jeu d'exploration 3D, un casse-briques, un jeu 2D.

Travaille avec moi en trois temps.
1. Pose-moi, une à la fois, 5 questions au plus (lieu, écran, qui tient la manette, ce que je veux qu'il retienne, ce qui risque de tomber en panne).
2. Propose un déroulé minuté : une accroche de 30 secondes (le clip promo), puis les étapes, avec pour chacune ce que je montre, ce que je dis (2 phrases, à l'oral, sans jargon inutile), ce qu'il fait lui-même (au moins trois moments où il a la manette ou le clavier), et la transition. Prévois un moment fort : une demande passée en direct à un agent, dont on voit le résultat arriver.
3. Écris le plan de secours : pour chaque étape, quoi faire si ça échoue (voix, génération d'image, jeu qui ne se lance pas, agent qui ne répond pas), en une ligne.

Livrable final, quand je dis « validé » : un document Markdown d'une page pour le déroulé (tableau : minute, écran, je montre, je dis, il fait) et d'une demi-page pour le secours, plus une liste de vérifications à faire une heure avant.
```

---

## 2. Musique du clip promo (roadmap E4 et E13)
**À qui : Suno ou Udio (génération musicale).** Rien à joindre. La génération locale est en file d'attente : ce brief sert de voie rapide ; vérifie les droits d'usage de ton abonnement.

```
Instrumental only, no vocals. Hard rock / heavy metal, 150 BPM, drop-D distorted guitars, tight palm-muted riff, aggressive live drums with double kick, punchy bass, modern loud production. Starts instantly at full energy with a snare hit and the main riff — no intro, no fade-in. Structure for a 30-second trailer: 0-8 s main riff, 8-16 s riff with lead guitar hook, 16-24 s half-time breakdown building tension, 24-28 s fastest section with fills, 28-30 s one final hard stop on a single chord, clean cut, no reverb tail. Mood: video game studio trailer, epic, dark fantasy meets arcade, confident and fun.
```

---

## 3. Mots et rythme du clip promo (roadmap E4 et E13)
**À qui : ChatGPT ou Claude.** Rien à joindre.

```
J'ai un clip promotionnel vertical (9:16, 25 secondes, format Shorts) pour « C-Studio », un studio de création de jeux vidéo piloté par des agents IA, avec de vraies images des jeux et de l'application. Musique : rock dur, 150 BPM. Cible : un étudiant ingénieur en informatique, joueur (Elden Ring, Valheim, Roblox), qui développe déjà des jeux.

Écris-moi le texte à l'écran : 12 à 16 cartons très courts (1 à 3 mots, 5 au plus pour le dernier), en français, percutants, sans anglicisme gratuit, sans point d'exclamation en série, sans promesse fausse. Ils doivent raconter : tu as des idées de jeux, des agents IA font le travail avec toi, tu pilotes tout, à la manette, les jeux existent déjà, à toi de jouer. Le dernier carton est le nom « C-Studio » suivi d'une signature de 3 à 5 mots.

Donne 3 versions de ton différent (épique, complice, sec et technique). Pour chacune : la liste des cartons numérotés avec la durée conseillée de chacun en temps de musique (à 150 BPM, un temps = 0,4 s), et l'endroit du grand changement de rythme.
```

---

## 4. Icônes manquantes de l'application (roadmap E8)
**À qui : ChatGPT (génération d'images) ou Gemini.** Joindre : une capture d'écran de l'appli où la barre d'icônes de gauche est bien visible.

```
L'image jointe est une capture de mon application « C-Studio ». Regarde la colonne d'icônes à gauche : elles sont dessinées dans un style précis (trait, couleurs or et bleu nuit, léger relief, aspect peint). Il me manque des icônes dans ce même style, pour ces entrées : Manette (une manette de jeu), Vidéos (un clap ou une pellicule), Orchestrateur (une baguette de chef d'orchestre ou un nœud de réseau), Consoles (une console de salon), Titrage (une lettrine ou une plume), Prompts (une bulle avec un curseur), R&D (une loupe sur une fiole).

Génère UNE image : une planche de 7 icônes alignées sur une grille, chacune dans un carré de même taille, fond uni magenta pur #FF00FF (pour détourage), sans texte, sans ombre portée sur le fond, sans cadre. Même épaisseur de trait, même palette et même niveau de détail que les icônes existantes de la capture ; elles doivent rester lisibles à 40 pixels de côté. Aucune teinte magenta dans les icônes.

Ensuite, je te dirai lesquelles refaire : tu régénéreras seulement celles-là, sur la même grille.
```

---

## 5. Jouer à deux en écran partagé au mode zombies sur PS3 (onglet Consoles)
**À qui : Perplexity, ou Gemini avec la recherche approfondie (Deep Research).** Rien à joindre.

```
Question : sur PlayStation 3, quels jeux Call of Duty permettent de jouer au mode Zombies à deux joueurs en écran partagé sur la même console, hors ligne ?

Ce que je sais déjà, d'après la page d'assistance d'Activision : la version PS3 de Call of Duty: Black Ops III n'a pas d'écran partagé (réservé aux versions PS4, Xbox One et PC). Je cherche donc une solution de remplacement sur PS3.

Pour chaque jeu de la série sorti sur PS3 qui a un mode Zombies ou équivalent (World at War, Black Ops, Black Ops II, Advanced Warfare avec Exo Zombies, et tout autre), dis-moi : écran partagé en Zombies possible ou non, hors ligne et en ligne ; nombre de joueurs ; conditions exactes (second profil local, compte invité, contenu téléchargeable requis, mise à jour requise, cartes disponibles sans achat) ; la manipulation précise pour faire entrer le second joueur ; et les causes d'échec connues. Précise aussi si l'achat de contenus est encore possible aujourd'hui sur la boutique PS3.

Exigences : cite une source pour chaque affirmation, de préférence l'éditeur, le constructeur ou une documentation de jeu ; sépare clairement ce qui est confirmé par une source officielle de ce qui vient de forums ; signale les contradictions entre sources. Termine par un tableau comparatif et une recommandation : le jeu le plus sûr à acheter d'occasion pour jouer à deux sur une seule PS3.
```

---

## 6. Quelles tâches confier à un modèle de langage local (règle « à qualité égale, on délègue au local »)
**À qui : ChatGPT ou Gemini, recherche approfondie.** Rien à joindre. Après le 23.

```
Je fais tourner un studio de développement de jeux assisté par des agents IA du cloud (assistants de code). Je veux déléguer à un modèle de langage local tout ce qu'il fait aussi bien qu'eux ; le temps de génération ne compte pas, seule la qualité compte. Ma machine : un PC Windows avec une carte graphique de 8 Go de mémoire vidéo, déjà partagée avec de la génération d'images, et 48 Go de mémoire vive. Le modèle local peut donc tourner sur le processeur, lentement.

Fais une recherche à jour et réponds à ceci :
1. Quels modèles ouverts tiennent sur cette machine (processeur seul, ou 8 Go de mémoire vidéo), avec quelle quantification, et que valent-ils réellement en français et en code d'après des évaluations publiques récentes ?
2. Pour chacune de ces tâches, un modèle local de cette taille atteint-il la qualité d'un grand modèle du cloud : messages de commit, résumés de journaux, tri et classement de demandes courtes, reformulation, extraction de données structurées, génération de données de test, relecture de documentation, génération de tests unitaires simples, revue de code, écriture de code sur plusieurs fichiers ? Classe-les en « oui », « oui avec vérification », « non ».
3. Propose un protocole de comparaison simple que je peux appliquer moi-même : combien de cas, comment noter à l'aveugle, quel seuil pour dire « qualité égale ».
4. Quels outils pour servir le modèle localement et l'appeler depuis des scripts, avec leurs limites.

Exigences : sources citées et datées, faits séparés des opinions, et dis clairement ce qui n'est pas établi. Termine par une liste de 5 tâches à essayer en premier.
```
