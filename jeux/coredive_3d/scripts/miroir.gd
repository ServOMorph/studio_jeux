class_name Miroir
extends RefCounted

static func composer(run: EtatRun) -> Dictionary:
	var source := Donnees.dico("miroir")
	var config: Dictionary = (source["base"] as Dictionary).duplicate(true)
	var attaques: Array = config["attaques"]
	var modules: Array[String] = []
	var mutations: Array[String] = []
	var corps := "humanoide"
	var meilleur := 0
	var pv := float(config["pv"])
	var reduction := 0
	var vitesse_mult := 1.0
	var pause_mult := 1.0
	var degats_mult := 1.0
	var biomes: Dictionary = source["biomes"]
	for id in Donnees.BIOMES:
		var visites := int(run.biomes_visites.get(id, 0))
		if visites <= 0 or not biomes.has(id):
			continue
		var module: Dictionary = biomes[id]
		modules.append(String(module["pouvoir"]))
		pv += float(source["pv_par_biome"])
		reduction += int(module.get("reduction", 0))
		var liste: Array = module["attaques"]
		var nombre := liste.size() if visites >= 2 or liste.size() == 1 else liste.size() - 1
		if run.boss_vaincu(String(Donnees.biome(id).get("boss", ""))):
			nombre = liste.size()
		for i in nombre:
			attaques.append((liste[i] as Dictionary).duplicate(true))
		if visites > meilleur:
			meilleur = visites
			corps = String(module["corps"])
	var comptes := {}
	for c in run.cicatrices:
		comptes[c] = int(comptes.get(c, 0)) + 1
	var table: Dictionary = source["cicatrices"]
	for c in comptes:
		if not table.has(c):
			continue
		var m: Dictionary = table[c]
		mutations.append(String(m["mutation"]))
		reduction += int(m.get("reduction", 0))
		vitesse_mult *= float(m.get("vitesse_mult", 1.0))
		pause_mult *= float(m.get("pause_mult", 1.0))
		degats_mult *= float(m.get("degats_mult", 1.0))
		if m.has("saignement"):
			config["saignement"] = m["saignement"]
		if m.has("drain"):
			config["drain"] = int(m["drain"])
		if m.has("soin_joueur_mult"):
			config["soin_joueur_mult"] = float(m["soin_joueur_mult"])
	var styles: Dictionary = source["style"]
	var dominant := ""
	var maximum := 0
	for cle in ["lourde", "distance", "explosifs"]:
		if int(run.style.get(cle, 0)) > maximum:
			maximum = int(run.style[cle])
			dominant = cle
	if dominant != "" and maximum >= 10 and maximum > int(run.style.get("melee", 0)) / 2:
		var s: Dictionary = styles[dominant]
		vitesse_mult *= float(s.get("vitesse_mult", 1.0))
		pause_mult *= float(s.get("pause_mult", 1.0))
		config["style"] = dominant
	config["pv"] = int(round(pv))
	config["reduction"] = mini(reduction, 3)
	config["vitesse"] = float(config["vitesse"]) * vitesse_mult
	config["pause"] = maxf(0.35, float(config["pause"]) * pause_mult)
	config["degats_mult"] = degats_mult
	config["corps"] = corps
	config["modules"] = modules
	config["mutations"] = mutations
	config["attaques"] = attaques
	return config
