# Tranche 11 : chat économe et rapide

Décision de l'utilisateur du 2026-12-17 (« ok go »). À faire après la livraison de la tranche 10, dans `CODEUR/atelier/studio/`, port 4198.

But : moins de tokens par message et un premier mot affiché plus vite.

## 1. Claude permanent
- Le serveur garde un processus `claude -p --input-format stream-json --output-format stream-json --include-partial-messages` par conversation active (une par écran), au lieu d'un processus par message.
- Modèle par défaut : `haiku`, réglable dans un fichier de configuration de l'appli (pas de secret).
- Outils : `Read,Glob,Grep` seulement, comme aujourd'hui (`--strict-mcp-config`, aucune écriture).
- Consignes réduites par `--system-prompt` : rôle (assistant de C-Studio, réponses courtes, en français), ce qu'il peut lire, et renvoi vers « Demander à la session » pour toute modification. Essayer `--exclude-dynamic-system-prompt-sections` et `--setting-sources` et garder ce qui réduit réellement les tokens d'entrée (mesure à l'appui).
- Processus démarré au premier message de l'écran, arrêté après 10 minutes sans message et à l'arrêt du serveur (même suivi par « job object » que les tâches) ; relancé avec `--resume` s'il meurt. Trois conversations vivantes au plus, la plus ancienne est arrêtée.

## 2. Affichage progressif
- Le texte s'affiche au fil de l'eau (interrogation courte de l'état partiel ou flux d'événements, au choix, sans bibliothèque nouvelle).
- La lecture vocale ne démarre qu'à la fin de la réponse.

## 3. Contexte fourni par le serveur
- Chaque message est précédé d'un bloc court : écran courant, et pour un projet affiché sa fiche (`fiche()` : état git, modes, dernière tâche). 1500 caractères au plus. Le modèle ne doit pas avoir à chercher ce qui est à l'écran.

## 4. Aiguillage
- Par défaut : le Claude permanent répond, même si la session Claude Code écoute.
- Bouton « Demander à la session » (à côté d'Envoyer) : le message part vers la session (`via: session`, mécanisme actuel). Désactivé avec une explication si la session n'écoute pas.
- Libellés distincts dans l'historique : « Claude » et « Claude (session) ».

## 5. Mesures
- Enregistrer par réponse : délai du premier mot, durée totale, tokens d'entrée, de cache et de sortie (champs `usage` du flux). Route GET de lecture, et affichage discret sous la réponse (durée seulement).
- Livrer un tableau avant/après sur 5 messages identiques : ancien `claude -p` Sonnet, nouveau chemin Haiku.

## Contraintes
- Aucune installation. Aucune clé d'API : abonnement de l'utilisateur seulement.
- Faux processus pour les tests pytest (comme `faux_claude`), dont : mort du processus, délai dépassé, arrêt propre.
- Lancements d'essai sur l'écran 3 ou sans fenêtre.

## Livraison
Fichiers modifiés, résultat de pytest, tableau de mesures, ce qui n'a pas été constaté.
