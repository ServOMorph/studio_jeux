class_name Regles
extends RefCounted

const PORT := 24555
const MANCHES_POUR_GAGNER := 2

const PV_MAX := 100.0
const ENDURANCE_BASE := 100.0
const ENDURANCE_PLAFOND := 200.0
const ENDURANCE_REGEN := 18.0
const ENDURANCE_DELAI_REGEN := 1.0
const METRES_PAR_POINT_ENDURANCE := 12.0

const VITESSE_MARCHE := 3.2
const VITESSE_COURSE := 6.8
const COURSE_COUT_PAR_SECONDE := 10.0
const COURSE_FACTEUR_MIN := 0.75
const COURSE_PERTE_PAR_ARBRE := 0.02
const SAUT_VITESSE := 6.5
const SAUT_COUT := 8.0
const GRAVITE := 18.0

const POING_BASE := 8.0
const POING_GAIN_PAR_ARBRE := 0.5
const POING_PLAFOND := 20.0
const POING_COUT := 5.0
const POING_PORTEE := 2.1
const POING_ANGLE := 0.95
const POING_DELAI_IMPACT := 0.28
const POING_DUREE := 0.62
const ARBRE_COUT_ENDURANCE := 10.0

const ARC_BASE := 10.0
const ARC_GAIN_PAR_LAPIN := 1.0
const ARC_GAIN_PAR_JOUEUR := 0.5
const ARC_PLAFOND := 25.0
const ARC_COUT := 8.0
const ARC_TEMPS_CHARGE := 0.8
const ARC_CHARGE_MIN := 0.25
const FLECHE_VITESSE := 34.0
const FLECHE_GRAVITE := 9.0
const FLECHE_DUREE := 3.0

const PARADE_REDUCTION := 0.75
const PARADE_COUT_PAR_DEGAT := 1.0
const ESQUIVE_COUT := 22.0
const ESQUIVE_DUREE := 0.7
const ESQUIVE_INVULNERABLE := 0.45
const ESQUIVE_VITESSE := 8.5

const JAUGE_MAX := 100.0
const JAUGE_PAR_COUP := 12.5

const ARENE_RAYON := 26.0
const NB_ARBRES := 9
const NB_LAPINS := 5
const LAPIN_REAPPARITION := 6.0

const PERSONNAGES := [
	{"id": "erika", "nom": "Erika", "role": "Archere", "ulti": "Pluie de fleches", "anim_ulti": "arc_tir"},
	{"id": "paladin", "nom": "Paladin", "role": "Chevalier", "ulti": "Jugement", "anim_ulti": "ulti_epee"},
	{"id": "maria", "nom": "Maria", "role": "Guerriere", "ulti": "Tourbillon", "anim_ulti": "ulti_tourbillon"},
	{"id": "warrok", "nom": "Warrok", "role": "Brute", "ulti": "Rugissement", "anim_ulti": "ulti_rugissement"},
	{"id": "akai", "nom": "Akai", "role": "Combattant agile", "ulti": "Coup volant", "anim_ulti": "ulti_coup_volant"},
]

const ULTIS := {
	"erika": {"type": "salve", "fleches": 7, "ouverture": 0.5, "facteur": 0.6, "delai": 0.35, "duree": 0.9},
	"paladin": {"type": "zone", "rayon": 3.6, "angle": 1.2, "degats": 35.0, "coups": 1, "intervalle": 0.0, "delai": 0.7, "duree": 1.6, "recul": 6.0, "etourdi": 0.0},
	"maria": {"type": "zone", "rayon": 3.0, "angle": 3.2, "degats": 12.0, "coups": 3, "intervalle": 0.3, "delai": 0.3, "duree": 1.3, "recul": 3.0, "etourdi": 0.0},
	"warrok": {"type": "zone", "rayon": 6.0, "angle": 3.2, "degats": 15.0, "coups": 1, "intervalle": 0.0, "delai": 0.6, "duree": 1.6, "recul": 9.0, "etourdi": 1.5},
	"akai": {"type": "ruee", "distance": 8.0, "vitesse": 16.0, "rayon": 1.6, "degats": 30.0, "delai": 0.25, "duree": 0.9, "recul": 7.0, "etourdi": 0.0},
}

static func index_personnage(id: String) -> int:
	for i in PERSONNAGES.size():
		if PERSONNAGES[i]["id"] == id:
			return i
	return -1

static func degats_recus(degats: float, en_parade: bool, invulnerable: bool, endurance: float, parable: bool = true) -> Dictionary:
	if invulnerable:
		return {"pv": 0.0, "endurance": 0.0, "pare": false, "esquive": true}
	if en_parade and parable and endurance > 0.0:
		var absorbe := degats * PARADE_REDUCTION
		var cout := minf(endurance, absorbe * PARADE_COUT_PAR_DEGAT)
		var reellement_absorbe := cout / PARADE_COUT_PAR_DEGAT
		return {"pv": degats - reellement_absorbe, "endurance": cout, "pare": true, "esquive": false}
	return {"pv": degats, "endurance": 0.0, "pare": false, "esquive": false}

static func position_depart(indice: int) -> Vector3:
	return Vector3(-9.0, 0.0, 0.0) if indice == 0 else Vector3(9.0, 0.0, 0.0)

static func disposition(graine: int) -> Dictionary:
	var alea := RandomNumberGenerator.new()
	alea.seed = graine
	var arbres: Array = []
	for i in NB_ARBRES:
		var angle := TAU * float(i) / float(NB_ARBRES) + alea.randf_range(-0.2, 0.2)
		var rayon := alea.randf_range(11.0, 19.0)
		arbres.append(Vector3(cos(angle) * rayon, 0.0, sin(angle) * rayon))
	var lisiere: Array = []
	var nb := 46
	for i in nb:
		var angle := TAU * float(i) / float(nb)
		for rang in 2:
			var rayon := ARENE_RAYON + 1.5 + float(rang) * 4.0 + alea.randf_range(-1.0, 1.0)
			lisiere.append({"position": Vector3(cos(angle + rang * 0.07) * rayon, 0.0, sin(angle + rang * 0.07) * rayon), "taille": alea.randf_range(0.9, 1.6)})
	var lapins: Array = []
	for i in NB_LAPINS:
		var angle := alea.randf_range(0.0, TAU)
		var rayon := alea.randf_range(4.0, 20.0)
		lapins.append(Vector3(cos(angle) * rayon, 0.0, sin(angle) * rayon))
	return {"arbres": arbres, "lisiere": lisiere, "lapins": lapins}
