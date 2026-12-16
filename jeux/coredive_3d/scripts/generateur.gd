class_name Generateur
extends RefCounted

const OPPOSE := {"est": "ouest", "ouest": "est", "haut": "bas", "bas": "haut", "nord": "sud", "sud": "nord"}

static func _tirer(poids: Dictionary, alea: RandomNumberGenerator) -> String:
	var total := 0.0
	for cle in poids:
		total += float(poids[cle])
	var tirage := alea.randf() * total
	for cle in poids:
		tirage -= float(poids[cle])
		if tirage <= 0.0:
			return String(cle)
	return String(poids.keys()[0])

static func _salle(id: int, genre: String, gabarit: String, alea: RandomNumberGenerator) -> Dictionary:
	return {"id": id, "type": genre, "gabarit": gabarit, "graine": int(alea.randi()), "portes": {}, "ennemis": [], "gisements": [], "morts": {}, "mines": {}, "visitee": false, "special": ""}

static func _relier(salles: Array, a: int, slot: String, b: int) -> void:
	salles[a]["portes"][slot] = {"vers": b, "slot": OPPOSE[slot]}
	salles[b]["portes"][OPPOSE[slot]] = {"vers": a, "slot": slot}

static func generer(id_biome: String, graine: int, boss_vaincu: bool = false) -> Dictionary:
	var config := Donnees.biome(id_biome)
	var alea := RandomNumberGenerator.new()
	alea.seed = graine
	var direction := String(config["direction"])
	var bornes: Array = config["salles"]
	var nombre := alea.randi_range(int(bornes[0]), int(bornes[1]))
	var salles: Array = []
	for i in nombre:
		var genre := "normale"
		var gabarit := _tirer(config["gabarits"], alea)
		if i == 0:
			genre = "depart"
			gabarit = "plaine" if not bool(config.get("vide", false)) else "spirale"
		elif i == nombre - 1:
			genre = "boss"
			gabarit = "arene"
		salles.append(_salle(i, genre, gabarit, alea))
		if i > 0:
			_relier(salles, i - 1, direction, i)
	var annexes: Array[String] = []
	if int(config.get("etabli", 0)) > 0:
		annexes.append("etabli")
	annexes.append("secrete")
	var porteurs: Dictionary = config.get("porteurs", {})
	for id_porteur in porteurs:
		if alea.randf() < float(porteurs[id_porteur]):
			annexes.append("porteur:" + String(id_porteur))
			break
	var bornes_branches: Array = config["branches"]
	var voulu := maxi(annexes.size(), alea.randi_range(int(bornes_branches[0]), int(bornes_branches[1])))
	while annexes.size() < voulu:
		annexes.append("tresor")
	var hotes: Array[int] = []
	for i in range(0, nombre - 1):
		hotes.append(i)
	for annexe in annexes:
		if hotes.is_empty():
			break
		var indice := alea.randi_range(0, hotes.size() - 1)
		var hote := hotes[indice]
		hotes.remove_at(indice)
		var genre := annexe.get_slice(":", 0)
		var salle := _salle(salles.size(), genre, "plaine" if genre != "tresor" else _tirer(config["gabarits"], alea), alea)
		if genre == "porteur":
			salle["special"] = annexe.get_slice(":", 1)
		salles.append(salle)
		_relier(salles, hote, "nord", salle["id"])
	var recolte: Array[int] = []
	for s in salles:
		if String(s["type"]) in ["normale", "depart", "tresor"]:
			recolte.append(int(s["id"]))
		if String(s["type"]) == "tresor":
			recolte.append(int(s["id"]))
	var gisements: Dictionary = config["gisements"]
	var curseur := alea.randi_range(0, 100)
	for materiau in gisements:
		for i in int(gisements[materiau]):
			var cible := recolte[curseur % recolte.size()]
			curseur += 1
			salles[cible]["gisements"].append(String(materiau))
	var bornes_ennemis: Array = config["ennemis_par_salle"]
	for s in salles:
		var genre := String(s["type"])
		var combien := alea.randi_range(int(bornes_ennemis[0]), int(bornes_ennemis[1]))
		if genre == "depart":
			combien = 1
		elif genre == "boss" or genre == "secrete" or genre == "etabli":
			combien = 0
		elif genre == "porteur":
			combien = 2
			s["ennemis"].append({"type": String(s["special"]), "elite": false})
		for i in combien:
			s["ennemis"].append({"type": _tirer(config["ennemis"], alea), "elite": alea.randf() < float(config.get("elite_proba", 0.0))})
	return {"biome": id_biome, "graine": graine, "salles": salles, "depart": 0, "boss": nombre - 1, "direction": direction, "boss_vaincu": boss_vaincu}

static func total_gisements(graphe: Dictionary) -> Dictionary:
	var total := {}
	for s in graphe["salles"]:
		for m in s["gisements"]:
			total[m] = int(total.get(m, 0)) + 1
	return total

static func atteignables(graphe: Dictionary) -> int:
	var vus := {int(graphe["depart"]): true}
	var file: Array[int] = [int(graphe["depart"])]
	while not file.is_empty():
		var courant: int = file.pop_back()
		var portes: Dictionary = graphe["salles"][courant]["portes"]
		for slot in portes:
			var voisin := int(portes[slot]["vers"])
			if not vus.has(voisin):
				vus[voisin] = true
				file.append(voisin)
	return vus.size()
