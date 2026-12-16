class_name ScoreMatch
extends RefCounted

var manches := {}
var manche_courante := 0

func inscrire(joueur: int) -> void:
	if not manches.has(joueur):
		manches[joueur] = 0

func remettre_a_zero() -> void:
	for j in manches:
		manches[j] = 0
	manche_courante = 0

func manche_gagnee(gagnant: int) -> void:
	inscrire(gagnant)
	manches[gagnant] += 1
	manche_courante += 1

func vainqueur() -> int:
	for j in manches:
		if manches[j] >= Regles.MANCHES_POUR_GAGNER:
			return j
	return 0

func adversaire(joueur: int) -> int:
	for j in manches:
		if j != joueur:
			return j
	return 0
