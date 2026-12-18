# Tâches délégables à un LLM local à qualité égale — 2026-12-17

Règle de l'utilisateur : déléguer au local tout ce qui atteint la qualité de Claude, Codex ou opencode ;
la lenteur n'est pas un critère sauf cas particulier. Aucun essai lancé à ce jour.

## Ce que cela change à `llm_local_permanent.md`
Le « pas de LLM permanent sur GPU » tient (partage des 8 Gio avec VertIA). Mais la délégation n'a pas
besoin d'un modèle permanent : elle se fait par lots, avec un jeton GPU par lot ou sur CPU.

## Candidates (ordre d'essai)
| # | Tâche | Cas réels (entrées) | Critères bloquants | Cas |
|---|---|---|---|---|
| 1 | Message de commit | diffs de commits passés (`git show`) | aucun fait inventé, type et portée justes, français correct | 10 |
| 2 | Tri d'une demande (quelle zone, urgence) | demandes réelles des `file.md`, journaux, chat | même zone et même urgence que la décision retenue | 20 |
| 3 | Digest de journal de tests ou d'erreurs | sorties pytest / Godot conservées | aucune erreur omise, aucune inventée | 10 |
| 4 | Résumé de rapport d'agent | rapports de `_codex/runs/` | échecs et points non faits tous cités | 10 |
| 5 | Données de test (JSON) | schémas existants | JSON valide, schéma respecté, valeurs plausibles | 10 |
| 6 | Changelog d'une série de commits | `git log` | rien d'omis d'important, rien d'inventé | 5 |
| 7 | Brouillon de fiche d'asset à partir d'un texte de licence | pages déjà lues par R&D | citation exacte de la licence, aucun champ inventé | 10 |

Écartées sans essai (avis, non mesuré) : code de jeu, revue de code, recherche web, arbitrages, lecture de
licence qui engage une vente.

## Protocole commun
1. Figer les cas dans `RECHERCHE/essais_llm/<tache>/cas/` avant tout essai ; la référence est le résultat déjà
   produit par Claude, Codex ou opencode, vérifié.
2. Modèles : `gemma4:12b-32k`, `qwen2.5:7b` ; `qwen2.5-coder:7b` pour 5 ; petit modèle (`gemma3:4b`) pour 2.
3. Appel par `ollama_call.py` (`OLLAMA_MODEL`, `OLLAMA_TIMEOUT` élevé). Invite identique pour les modèles.
4. Jugement à l'aveugle (référence et sortie mélangées) par une autre main que le modèle testé ; chaque critère
   bloquant noté oui/non.
5. Adoption : tous les critères bloquants sur tous les cas (tri : 19/20). Sinon la tâche reste où elle est.
6. Après adoption : contrôle d'un cas sur dix ; retour arrière au premier écart bloquant.

## Avant de lancer
- 20 appels ou plus : un seul jeton `vram_lock.py` pour le lot. `studio_jeux` n'est pas une session déclarée
  (`design_studio_jeux` et `jeux_claude` le sont) : déclaration à faire chez VertIA, sinon CPU seul.
- Portail signalé saturé ce soir (`_contexte/reprise_equipe.md`, 2026-12-17).
- Prévenir « Studio Jeux » avant le premier essai.
- Coût Claude du jugement : à compter ; inutile de déléguer une tâche dont le contrôle coûte autant qu'elle.
