# Tranche 24 — onglet « Consoles » (agent autonome d'aide à la connexion des consoles)

## Contraintes opencode
- Travailler uniquement dans `CODEUR/atelier_consoles/studio/` (copie de `outils/studio`). Ne rien écrire ailleurs.
- Aucun accès web, aucun dossier externe, aucun secret, aucune dépendance nouvelle. Aucun code qui se connecte à une console ou au réseau : cet onglet guide l'utilisateur, il ne pilote rien.
- Commandes permises : `python -m pytest`, `python -m py_compile`, `node --check`, `git status`, `git diff`.
- Pas d'emoji dans le code, pas de commentaire décoratif, textes d'interface en français avec accents.
- Suivre les habitudes de l'appli : lire d'abord un onglet existant (`rd.py` + `web/rd.js`, `vitesses.py`) et faire pareil (module Python avec `brancher_xxx(app, donnees)`, fichier JS séparé, sections pliables, aucun défilement de page, tout atteignable au clavier et à la manette).

## Demande de l'utilisateur
« Nouvel agent autonome : une fonctionnalité qui va me permettre de me connecter à des consoles. J'aimerais essayer de me connecter à ma PS3 pour pouvoir jouer à un jeu Call of Duty mode zombies à deux sur écran partagé, pour le moment on n'y arrive pas. Dans l'UI crée l'onglet et je vais suivre les directives de cet agent, il faudra faire des schémas explicatifs dans l'appli si besoin. »

## À livrer
1. `consoles.py` + `donnees/consoles.json` : liste de consoles `{id, nom, etat}` ; pour chacune des parcours `{id, titre, objectif, etapes[]}` ; une étape = `{id, titre, consigne, schema (facultatif), resultat: "a_faire" | "ok" | "bloque", note}`.
   Routes : `GET /api/consoles` ; `POST /api/consoles/etape` (`console`, `parcours`, `etape`, `resultat`, `note` ≤ 500 caractères) ; `POST /api/consoles/parcours` (ajout ou remplacement d'un parcours entier, pour que l'agent écrive ses directives). Écriture atomique, entrées validées, identifiants inconnus refusés en 404, corps invalide en 400.
2. Commande pour l'agent : `python chat_session.py consoles lire` (rend le JSON) et `python chat_session.py consoles ecrire <fichier.json>` (dépose un parcours par la route POST).
3. Schémas : champ `schema` = `{boites: [{id, texte, x, y}], fleches: [{de, vers, texte}]}` sur une grille 12 × 6 ; `web/consoles.js` les dessine en SVG (boîtes arrondies, flèches avec libellé, texte lisible à 2 m). Aucun HTML venu des données n'est injecté tel quel : tout passe par `textContent` ou des attributs SVG.
4. Onglet « Consoles » dans `web/index.html` et `web/app.js` : à gauche les consoles, au centre le parcours en cours, une étape à la fois en grand (consigne, schéma, deux gros boutons « Ça marche » / « Ça bloque », champ note court), barre de progression, bouton « Étape précédente ». Une étape « bloque » est marquée en rouge et visible de l'agent par `consoles lire`. Le chat de l'écran reste celui de l'appli (agent d'alias `consoles` ; ajouter l'alias là où `rd` est déclaré).
5. Données de départ : une console « PlayStation 3 », un parcours « Zombies à deux en écran partagé » avec ces étapes de diagnostic, marquées « à confirmer par l'agent » dans la consigne : nom exact du jeu et version (disque ou téléchargée) ; deux manettes allumées et numérotées 1 et 2 (schéma : console, manette 1, manette 2, téléviseur) ; second joueur connecté à un profil local de la console ; mode choisi dans le menu (hors ligne / écran partagé) ; moment où la seconde manette doit appuyer pour rejoindre ; ce qui s'affiche quand ça échoue (note libre).
6. Tests `tests/test_consoles.py` : lecture par défaut, résultat d'étape enregistré et relu, note trop longue refusée, identifiant inconnu en 404, dépôt d'un parcours, schéma invalide refusé. La suite entière reste verte, sauf `test_version` (attendu hors git).

## Rapport attendu
Fichiers créés et modifiés, résultat de pytest (nombres), `node --check` sur les JS touchés, points ouverts.
