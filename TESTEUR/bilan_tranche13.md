# Bilan tranche 13 (f4e5bfa), 2026-12-17

Instance d'essai sur 4199, navigateur sans fenêtre, fausse manette injectée, serveur 4100 non touché. Envois à effet (Lancer, Capture, chat, import) interceptés dans le navigateur.

## Défauts

1. **Aide ouverte : la manette agit dessous.** Vue ouvre l'aide ; croix bas puis A a changé d'onglet (Jeux vers Tests), aide toujours affichée. Start enverrait aussi le message.
2. **Boutons « Voir le document » inatteignables vers le bas** (détails d'un agent et « Ce qui vous attend », 1280x720 et 1920x1040). La croix bas part vers la barre puis le chat ; le stick droit fait défiler, mais la sélection reste hors de vue et la croix bas repart vers la barre. Atteignables seulement en passant par un élément hors du cadre après défilement.
3. **Mineur : premier clic de souris perdu** après usage de la manette, si la souris n'a pas bougé : l'appui retire le bandeau, l'application se décale de 12 px (« Voir la fiche », haut de 18 px, à 1280x720).
4. **Mineur, routes** : erreur 500 sur POST /api/manette avec un JSON très imbriqué ou un identifiant contenant un substitut isolé ; sur GET avec un manette.json très imbriqué.

## Conforme

- Atteinte par la croix : tous les éléments des onglets, fiche, assets et orchestrateur, hors défaut 2 ; aucune sélection sans retour vers la barre.
- Sans focus : rien ne bouge, aucun envoi ; bouton tenu au retour du focus ignoré ; stick à 0,19 immobile.
- Premier geste sans déplacement ; LB/RB sur tous les onglets ; B (fiche, document, détail) ; A sur un bouton désactivé explique ; Y, saisie clavier, Start ; champ numérique (A, haut, B annule, A valide).
- Manette inconnue : 18 consignes, profil avec boutons permutés enregistré, navigation avec, relu après rechargement ; passer par maintien, Espace, bouton ; Échap ; débranchement.
- Routes : hôte et origine étrangers 403, contenus invalides 400, 70 Ko 413, 20 profils au plus ; manette.json tronqué, liste, binaire ou mal typé : ignoré.
- 1280x720 et 1920x1040 : aucun défilement de page, aucun texte sous 11 px, bandeau entier.
- Souris et clavier sans manette : clics et saisie inchangés, ni cadre ni bandeau.

## Non constaté

- Manette réelle (ajouté à tests_manuels.md), table PowerA NSW, dictée au bouton X (non pressé), lecture audio par A.
- La tranche 14 (fdda3ae, onglet Vidéos) a été commitée pendant ce contrôle : présente dans les derniers essais, non contrôlée.

Scripts : parcours_tranche13.py, controle_tranche13_gestes.py, controle_tranche13_apprentissage.py, controle_tranche13_routes.py. Captures : captures/t13_*.png.
