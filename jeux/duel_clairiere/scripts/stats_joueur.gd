class_name StatsJoueur
extends RefCounted

var pv := Regles.PV_MAX
var endurance := Regles.ENDURANCE_BASE
var endurance_max := Regles.ENDURANCE_BASE
var degats_poing := Regles.POING_BASE
var degats_arc := Regles.ARC_BASE
var facteur_course := 1.0
var jauge := 0.0
var arbres_frappes := 0
var lapins_touches := 0
var fleches_au_but := 0
var distance_courue := 0.0
var _reste_distance := 0.0
var _depuis_depense := 99.0

func vivant() -> bool:
	return pv > 0.0

func debut_manche() -> void:
	pv = Regles.PV_MAX
	endurance = endurance_max
	_depuis_depense = 99.0

func depenser(cout: float) -> bool:
	if endurance < cout:
		return false
	endurance -= cout
	_depuis_depense = 0.0
	return true

func vitesse_course() -> float:
	return Regles.VITESSE_COURSE * facteur_course

func avancer(delta: float, en_course: bool, distance: float) -> void:
	if en_course:
		endurance = maxf(0.0, endurance - Regles.COURSE_COUT_PAR_SECONDE * delta)
		_depuis_depense = 0.0
		distance_courue += distance
		_reste_distance += distance
		while _reste_distance >= Regles.METRES_PAR_POINT_ENDURANCE:
			_reste_distance -= Regles.METRES_PAR_POINT_ENDURANCE
			endurance_max = minf(Regles.ENDURANCE_PLAFOND, endurance_max + 1.0)
	else:
		_depuis_depense += delta
		if _depuis_depense >= Regles.ENDURANCE_DELAI_REGEN:
			endurance = minf(endurance_max, endurance + Regles.ENDURANCE_REGEN * delta)

func frapper_arbre() -> void:
	arbres_frappes += 1
	degats_poing = minf(Regles.POING_PLAFOND, degats_poing + Regles.POING_GAIN_PAR_ARBRE)
	endurance = maxf(0.0, endurance - Regles.ARBRE_COUT_ENDURANCE)
	facteur_course = maxf(Regles.COURSE_FACTEUR_MIN, facteur_course - Regles.COURSE_PERTE_PAR_ARBRE)
	_depuis_depense = 0.0

func toucher_lapin() -> void:
	lapins_touches += 1
	degats_arc = minf(Regles.ARC_PLAFOND, degats_arc + Regles.ARC_GAIN_PAR_LAPIN)

func fleche_sur_joueur() -> void:
	fleches_au_but += 1
	degats_arc = minf(Regles.ARC_PLAFOND, degats_arc + Regles.ARC_GAIN_PAR_JOUEUR)

func coup_porte() -> void:
	jauge = minf(Regles.JAUGE_MAX, jauge + Regles.JAUGE_PAR_COUP)

func ulti_pret() -> bool:
	return jauge >= Regles.JAUGE_MAX

func consommer_ulti() -> bool:
	if not ulti_pret():
		return false
	jauge = 0.0
	return true

func subir(degats: float, en_parade: bool, invulnerable: bool, parable: bool = true) -> Dictionary:
	var resultat := Regles.degats_recus(degats, en_parade, invulnerable, endurance, parable)
	pv = maxf(0.0, pv - float(resultat["pv"]))
	if float(resultat["endurance"]) > 0.0:
		endurance = maxf(0.0, endurance - float(resultat["endurance"]))
		_depuis_depense = 0.0
	return resultat

func vers_tableau() -> Array:
	return [pv, endurance, endurance_max, degats_poing, degats_arc, facteur_course, jauge]

func depuis_tableau(t: Array) -> void:
	if t.size() < 7:
		return
	pv = t[0]
	endurance = t[1]
	endurance_max = t[2]
	degats_poing = t[3]
	degats_arc = t[4]
	facteur_course = t[5]
	jauge = t[6]
