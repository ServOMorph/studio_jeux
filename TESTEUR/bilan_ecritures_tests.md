# Les trois boutons « Tester » restants écrivent-ils chez l'utilisateur ? (2026-12-17, 12:44-12:49)

Essais sur copies, `APPDATA` isolé, avec fichiers témoins à la place des sauvegardes (contenu comparé avant et après).

| Projet | Sauvegarde ou fichier utilisateur écrasé ou supprimé | Fichier suivi par git modifié | Ce qui est créé chez l'utilisateur | Verdict |
|--------|------|------|------|------|
| Nuit Cendrée (`check.py`, 477 tests, 0 échec) | non | non (917 fichiers suivis comparés, hors `build`, `cinematique`, `_codex_localappdata`) | 4 petits `.cfg` de score et de carrière de test, et 1 journal Godot, à chaque passage | bouton à garder ; accumulation à nettoyer |
| CoreDive 3D (1243 + 79, 0 échec) | non | non | 2 journaux Godot | sans risque constaté |
| Ponganoid_v6 (pytest) | non | non | rien (aucune écriture dans le code ni les tests ; copie identique après essai) | sans risque constaté |

Ponganoid n'a pas été rejoué avec `APPDATA` redirigé : conclusion par lecture et par comparaison de la copie.

## Nuit Cendrée : rien n'a été écrasé aujourd'hui
Dans `%APPDATA%\Godot\app_userdata\Nuit Cendrée`, les vraies sauvegardes sont toutes antérieures à aujourd'hui : `best_score.cfg` et `career.cfg` (13/12), `settings.cfg`, `manette_profil_j2.json`, `nouveautes_vues.cfg` (16/12). Les seuls fichiers d'aujourd'hui sont des fichiers de test et des journaux ; leurs heures correspondent aux passages de test (dont 12:19 et 12:32, les miens) et aux lancements (12:21, 12:31).

Deux réserves :
- Godot ne garde que cinq journaux : les cinq présents datent d'aujourd'hui, les journaux de parties plus anciennes ont été remplacés.
- Le dossier compte 5270 fichiers, pour l'essentiel des `.cfg` laissés par les tests au fil du temps.
