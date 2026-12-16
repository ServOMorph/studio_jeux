class_name EtatRun
extends RefCounted

signal change

const EMPLACEMENTS: Array[String] = ["arme", "armure", "accessoire", "outil", "consommable"]
const MODS_NEGATIFS_BAS: Array[String] = ["pv_max_mult", "vitesse_mult", "soin_mult"]
const MODS_NEGATIFS_HAUT: Array[String] = ["detection_mult"]

var materiaux := {}
var possedes := {}
var consommables := {}
var equipement := {"arme": "", "armure": "", "accessoire": "", "outil": "", "consommable": ""}
var cicatrices: Array[String] = []
var morts := 0
var resurrections := 0
var biomes_visites := {}
var boss_vaincus := {}
var salles_secretes := 0
var elites := 0
var style := {"melee": 0, "lourde": 0, "distance": 0, "explosifs": 0}
var pv := 6
var bonus_degats := 1.0
var bonus_restant := 0.0
var etabli_max := 1
var graine := 0
var termine := false

func _init() -> void:
	pv = pv_max()

func _notifier() -> void:
	change.emit()

func ajouter_materiau(id: String, quantite: int = 1) -> void:
	materiaux[id] = int(materiaux.get(id, 0)) + quantite
	_notifier()

func quantite(id: String) -> int:
	return int(materiaux.get(id, 0))

func possede(id: String) -> bool:
	return possedes.has(id) or int(consommables.get(id, 0)) > 0

func acquerir(id: String) -> void:
	var r := Donnees.recette(id)
	var emplacement := String(r.get("emplacement", ""))
	if emplacement == "consommable":
		consommables[id] = int(consommables.get(id, 0)) + 1
		if String(equipement["consommable"]) == "":
			equipement["consommable"] = id
	else:
		possedes[id] = true
		if emplacement in EMPLACEMENTS and String(equipement[emplacement]) == "":
			equipement[emplacement] = id
	pv = mini(pv, pv_max())
	_notifier()

func equiper(emplacement: String, id: String) -> bool:
	if not emplacement in EMPLACEMENTS:
		return false
	if id != "":
		var r := Donnees.recette(id)
		if String(r.get("emplacement", "")) != emplacement or not possede(id):
			return false
	equipement[emplacement] = id
	pv = mini(pv, pv_max())
	_notifier()
	return true

func objets_pour(emplacement: String) -> Array[String]:
	var liste: Array[String] = []
	for r in Donnees.recettes():
		var id := String(r["id"])
		if String(r["emplacement"]) == emplacement and possede(id):
			liste.append(id)
	return liste

func arme() -> Dictionary:
	var id := String(equipement["arme"])
	var armes := Donnees.dico("armes")
	if id != "" and armes.has(id):
		return armes[id]
	var c: Dictionary = Donnees.dico("joueur")["combat"]
	return {"type": "melee", "degats": int(c["degats"]), "portee": float(c["portee"])}

func accessoire() -> Dictionary:
	var id := String(equipement["accessoire"])
	return Donnees.dico("accessoires").get(id, {})

func modificateur(cle: String) -> float:
	var types: Dictionary = Donnees.dico("cicatrices")["types"]
	var attenuation := float(accessoire().get("attenuation_cicatrices", 0.0))
	var valeur := 1.0
	for c in cicatrices:
		var mods: Dictionary = types.get(c, {}).get("mods", {})
		if not mods.has(cle):
			continue
		var m := float(mods[cle])
		if attenuation > 0.0:
			if cle in MODS_NEGATIFS_BAS and m < 1.0:
				m = 1.0 - (1.0 - m) * (1.0 - attenuation)
			elif cle in MODS_NEGATIFS_HAUT and m > 1.0:
				m = 1.0 + (m - 1.0) * (1.0 - attenuation)
		valeur *= m
	var planchers: Dictionary = Donnees.dico("cicatrices").get("planchers", {})
	var plafonds: Dictionary = Donnees.dico("cicatrices").get("plafonds", {})
	if planchers.has(cle):
		valeur = maxf(valeur, float(planchers[cle]))
	if plafonds.has(cle):
		valeur = minf(valeur, float(plafonds[cle]))
	return valeur

func pv_max() -> int:
	var base := int(Donnees.dico("joueur")["combat"]["pv_max"])
	var armure: Dictionary = Donnees.dico("armures").get(String(equipement["armure"]), {})
	if armure.has("pv_max"):
		base = int(armure["pv_max"])
	var plancher := int(Donnees.dico("cicatrices").get("planchers", {}).get("pv_max", 1))
	return maxi(plancher, int(round(float(base) * modificateur("pv_max_mult"))))

func reduction() -> int:
	var armure: Dictionary = Donnees.dico("armures").get(String(equipement["armure"]), {})
	return int(armure.get("reduction", 0))

func degats(cible_voile: bool = false) -> int:
	var a := arme()
	var valeur := float(a.get("degats", 2)) * modificateur("degats_mult") * float(accessoire().get("degats_mult", 1.0))
	if bonus_restant > 0.0:
		valeur *= bonus_degats
	if cible_voile:
		valeur *= float(a.get("bonus_voile", 1.0))
	return maxi(1, int(round(valeur)))

func vitesse_mult() -> float:
	return modificateur("vitesse_mult") * float(accessoire().get("vitesse_mult", 1.0))

func saut_mult() -> float:
	return float(accessoire().get("saut_mult", 1.0))

func soin_mult() -> float:
	return modificateur("soin_mult")

func detection_mult() -> float:
	return modificateur("detection_mult")

func niveau_pioche() -> int:
	var niveau := int(Donnees.dico("joueur")["minage"]["niveau_base"])
	var utilitaires := Donnees.dico("utilitaires")
	var armes := Donnees.dico("armes")
	for id in possedes:
		if utilitaires.has(id):
			niveau = maxi(niveau, int(utilitaires[id].get("niveau_pioche", 0)))
		if armes.has(id):
			niveau = maxi(niveau, int(armes[id].get("niveau_pioche", 0)))
	return niveau

func a_grappin() -> bool:
	return possedes.has("corde")

func a_etabli_portable() -> bool:
	return possedes.has("etabli_portable")

func a_torche() -> bool:
	return String(equipement["outil"]) == "torche"

func subir(brut: int) -> int:
	var net := maxi(1, brut - reduction())
	pv = maxi(0, pv - net)
	_notifier()
	return net

func soigner(points: int) -> int:
	var avant := pv
	var net := maxi(1, int(round(float(points) * soin_mult())))
	pv = mini(pv_max(), pv + net)
	_notifier()
	return pv - avant

func soin_complet() -> void:
	pv = pv_max()
	_notifier()

func utiliser_consommable() -> Dictionary:
	var id := String(equipement["consommable"])
	if id == "" or int(consommables.get(id, 0)) <= 0:
		return {}
	var effet: Dictionary = Donnees.dico("consommables").get(id, {})
	if effet.has("soin") and pv >= pv_max():
		return {}
	consommables[id] = int(consommables[id]) - 1
	if effet.has("soin"):
		soigner(int(effet["soin"]))
	if bool(effet.get("soin_complet", false)):
		soin_complet()
	if effet.has("bonus_degats"):
		bonus_degats = float(effet["bonus_degats"])
		bonus_restant = float(effet.get("duree_bonus", 10.0))
	if effet.has("explosion"):
		style["explosifs"] = int(style["explosifs"]) + 1
	if int(consommables[id]) <= 0:
		equipement["consommable"] = ""
		for autre in consommables:
			if int(consommables[autre]) > 0:
				equipement["consommable"] = autre
				break
	_notifier()
	var resultat := effet.duplicate(true)
	resultat["id"] = id
	return resultat

func avancer(delta: float) -> void:
	if bonus_restant > 0.0:
		bonus_restant = maxf(0.0, bonus_restant - delta)

func compter_attaque() -> void:
	var a := arme()
	if String(a.get("type", "melee")) == "distance":
		style["distance"] = int(style["distance"]) + 1
	elif bool(a.get("lourde", false)):
		style["lourde"] = int(style["lourde"]) + 1
	else:
		style["melee"] = int(style["melee"]) + 1

func visiter_biome(id: String) -> bool:
	var premiere := not biomes_visites.has(id)
	biomes_visites[id] = int(biomes_visites.get(id, 0)) + 1
	return premiere

func vaincre_boss(id: String) -> void:
	boss_vaincus[id] = true
	_notifier()

func boss_vaincu(id: String) -> bool:
	return boss_vaincus.has(id)

func miroir_ouvert() -> bool:
	return boss_vaincus.has("gardien_noyau")

func tirer_cicatrice(alea: RandomNumberGenerator) -> String:
	var types: Dictionary = Donnees.dico("cicatrices")["types"]
	var libres: Array[String] = []
	for id in types:
		if not String(id) in cicatrices:
			libres.append(String(id))
	if libres.is_empty():
		for id in types:
			libres.append(String(id))
	var choix := libres[alea.randi_range(0, libres.size() - 1)]
	cicatrices.append(choix)
	pv = mini(pv, pv_max())
	_notifier()
	return choix

func multiplicateur_gardien() -> float:
	var table: Array = Donnees.dico("cicatrices")["escalade_gardien"]
	var indice := clampi(morts - 1, 0, table.size() - 1)
	return float(table[indice])

func pc_run(victoire: bool) -> Dictionary:
	var p := Donnees.dico("progression")
	var detail := {
		"biomes": biomes_visites.size() * int(p["biome_visite"]),
		"secretes": salles_secretes * int(p["salle_secrete"]),
		"elites": elites * int(p["elite_vaincu"]),
		"boss": boss_vaincus.size() * int(p["boss_vaincu"]),
		"resurrections": resurrections * int(p["resurrection"]),
		"victoire": int(p["bonus_victoire"]) if victoire else 0,
	}
	var total := 0
	for cle in detail:
		total += int(detail[cle])
	if not victoire:
		total = int(floor(float(total) * float(p["multiplicateur_echec"])))
	detail["total"] = total
	return detail
