# Mémoire projet
<!-- Fichier géré via /create_memory. Ne pas modifier manuellement sauf pour supprimer des entrées. -->

## 2026-12-17 — Plier/déplier par défaut
Dans les écrans des applications, l'utilisateur veut toujours un système plier/déplier (sections repliables), par défaut, sans avoir à le redemander. Demande faite le 2026-12-17 dans le chat de C-Studio.

## 2026-12-17 — Messages très synthétiques
L'utilisateur veut des messages très courts et synthétiques, partout (chat de C-Studio, session, agents). Demande faite le 2026-12-17 dans le chat de C-Studio.

## 2026-12-17 — Pas de défilement dans les applications
L'utilisateur ne veut aucun défilement (scroll) dans ses applications : chaque écran affiche tout sur la page, de façon générale. Demande faite le 2026-12-17 dans le chat de C-Studio.

## 2026-12-17 — Délégation au LLM local
Si une tâche peut être déléguée à un LLM local avec la même qualité que Claude, Codex ou opencode, la déléguer au LLM local, quel que soit le type de tâche. Le temps de génération n'est pas un critère, sauf cas particulier (demande de l'utilisateur du 2026-12-17 dans le chat de C-Studio). Le LLM local passe toujours par le portail VertIA.

## 2026-12-17 — Overlay à chaque copie presse-papiers
À chaque fois qu'une session copie quelque chose dans le presse-papiers pour l'utilisateur, elle affiche un overlay à valider par l'utilisateur, qui dit ce qui vient d'être copié (demande de l'utilisateur du 2026-12-17). Passer par la file commune `python outils/bureau/overlays.py demander`.

## 2026-12-17 — Quotas Claude et réinitialisation Fable
L'utilisateur dispose de 3 « Réinitialisations Fable », valables jusqu'au 9 mars 2027 (capture fournie le 2026-12-17 ; l'échéance n'est pas la fin décembre). Une réinitialisation recharge la limite de 5 heures et le quota Fable, et rend à la limite hebdomadaire l'utilisation de Fable ; elle ne remet pas à zéro le reste de la semaine (Sonnet, Opus, Haiku restent décomptés). Conséquences : le travail fait en Fable est récupérable, celui fait en Sonnet, Opus ou Haiku ne l'est pas. Quand la jauge semaine est haute : mettre en pause les sessions Sonnet, Opus et Haiku, faire le travail Claude en Fable (session principale et agents Fable) et déléguer le reste à opencode (abonnement OpenCode Go : le modèle gratuit a un plafond qui fige les agents sans prévenir) et à Codex ; aller jusqu'à la limite avec des sauvegardes de reprise en continu (`outils/bureau/reprise.py`), `/close` après la réinitialisation. La décision d'utiliser une réinitialisation appartient à l'utilisateur seul.
