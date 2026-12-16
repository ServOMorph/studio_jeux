extends SceneTree

var reussis := 0
var echecs := 0

func verifier(condition: bool, nom: String) -> void:
	if condition:
		reussis += 1
	else:
		echecs += 1
		print("ECHEC : ", nom)

func proche(a: float, b: float) -> bool:
	return absf(a - b) < 0.001

func _init() -> void:
	test_donnees()
	test_meta()
	test_equipement()
	test_cicatrices()
	test_artisanat()
	test_consommables()
	test_progression()
	test_generateur()
	test_gabarits()
	test_miroir()
	print("TESTS reussis=", reussis, " echecs=", echecs)
	quit(1 if echecs > 0 else 0)

func _meta() -> EtatMeta:
	var m := EtatMeta.new()
	m.persistant = false
	return m

func test_donnees() -> void:
	verifier(Donnees.recettes().size() == 27, "27 recettes")
	var materiaux := Donnees.dico("materiaux")
	for r in Donnees.recettes():
		for mat in r["materiaux"]:
			verifier(materiaux.has(mat), "materiau connu : " + String(mat))
		var id := String(r["id"])
		var emplacement := String(r["emplacement"])
		var table := {"arme": "armes", "armure": "armures", "accessoire": "accessoires", "outil": "outils", "utilitaire": "utilitaires", "consommable": "consommables"}
		verifier(Donnees.dico(table[emplacement]).has(id), "objet defini : " + id)
	var ennemis := Donnees.dico("ennemis")
	var boss := Donnees.dico("boss")
	for id in Donnees.BIOMES:
		var b := Donnees.biome(id)
		verifier(not b.is_empty(), "biome present : " + id)
		for e in b["ennemis"]:
			verifier(ennemis.has(e), "ennemi connu : " + String(e))
		for p in b["porteurs"]:
			verifier(ennemis.has(p) and ennemis[p].has("porteur"), "porteur connu : " + String(p))
		for g in b["gisements"]:
			verifier(materiaux.has(g) and materiaux[g].has("gisement"), "gisement connu : " + String(g))
		verifier(boss.has(b["boss"]), "boss connu : " + String(b["boss"]))
		for g in b["gabarits"]:
			verifier(String(g) in Gabarits.NOMS, "gabarit connu : " + String(g))
	for id in ennemis:
		for mat in ennemis[id].get("butin", {}):
			verifier(materiaux.has(mat), "butin connu : " + String(mat))
	verifier(boss.has("veilleur_cendres"), "gardien du voile present")
	verifier(Donnees.dico("cicatrices")["types"].size() == 5, "cinq cicatrices")

func test_meta() -> void:
	var m := _meta()
	verifier(m.maitrisee("epee_bois") and m.maitrisee("corde"), "recettes de depart maitrisees")
	verifier(m.etat_recette("epee_fer") == "inconnue", "recette inconnue au depart")
	verifier(not m.maitriser("epee_fer"), "maitrise refusee sans decouverte")
	verifier(m.decouvrir("epee_fer"), "decouverte")
	verifier(not m.decouvrir("epee_fer"), "pas de double decouverte")
	verifier(not m.maitriser("epee_fer"), "maitrise refusee sans PC")
	m.gagner_pc(5)
	verifier(m.maitriser("epee_fer") and m.pc == 3, "maitrise depense les PC")
	var alea := RandomNumberGenerator.new()
	alea.seed = 3
	var trouvee := m.decouvrir_par_source("Salle B1", alea)
	verifier(trouvee != "" and m.etat_recette(trouvee) == "decouverte", "decouverte par source")
	for i in 5:
		m.decouvrir_par_source("Salle B1", alea)
	verifier(m.decouvrir_par_source("Salle B1", alea) == "", "source epuisee")
	var copie := _meta()
	copie.depuis_dico(JSON.parse_string(JSON.stringify(m.vers_dico())))
	verifier(copie.pc == m.pc and copie.maitrisee("epee_fer") and copie.etat_recette(trouvee) == "decouverte", "aller-retour de sauvegarde")

func test_equipement() -> void:
	var r := EtatRun.new()
	verifier(r.pv_max() == 6 and r.pv == 6, "pv de base")
	verifier(r.degats() == 2, "degats a mains nues")
	r.acquerir("epee_bois")
	verifier(String(r.equipement["arme"]) == "epee_bois" and r.degats() == 3, "premiere arme equipee")
	r.acquerir("epee_fer")
	verifier(r.degats() == 3, "pas d'auto-equipement d'une meilleure arme")
	verifier(r.equiper("arme", "epee_fer") and r.degats() == 5, "equipement manuel")
	verifier(not r.equiper("arme", "lame_noyau"), "objet non possede refuse")
	verifier(not r.equiper("armure", "epee_fer"), "mauvais emplacement refuse")
	r.acquerir("armure_bois")
	verifier(r.pv_max() == 8 and r.reduction() == 1, "armure")
	verifier(r.subir(3) == 2 and r.pv == 4, "reduction de degats")
	verifier(r.subir(1) == 1, "degat minimal de 1")
	verifier(r.niveau_pioche() == 3, "niveau de pioche par objets possedes")
	verifier(not r.a_grappin(), "pas de grappin sans corde")
	r.acquerir("corde")
	verifier(r.a_grappin(), "grappin avec la corde")
	r.acquerir("torche")
	verifier(r.a_torche(), "torche equipee dans l'emplacement outil")
	r.acquerir("lame_spectrale")
	r.equiper("arme", "lame_spectrale")
	verifier(r.degats(true) == 12 and r.degats(false) == 8, "bonus contre le Voile")
	r.acquerir("bottes_vent")
	verifier(r.vitesse_mult() > 1.0 and r.saut_mult() > 1.0, "bottes du vent")

func test_cicatrices() -> void:
	var r := EtatRun.new()
	r.cicatrices.append("sang")
	verifier(r.pv_max() == 5, "cicatrice du sang : -10 % arrondi")
	r.cicatrices.append("noyau")
	verifier(proche(r.modificateur("degats_mult"), 1.2), "cicatrice du noyau : +20 % degats")
	verifier(r.pv_max() == 4, "cumul sang + noyau")
	var extreme := EtatRun.new()
	for i in 50:
		extreme.cicatrices.append("sang")
		extreme.cicatrices.append("os")
		extreme.cicatrices.append("ame")
		extreme.cicatrices.append("peur")
		extreme.cicatrices.append("noyau")
	var planchers: Dictionary = Donnees.dico("cicatrices")["planchers"]
	verifier(extreme.pv_max() == int(planchers["pv_max"]), "plancher de pv max")
	verifier(proche(extreme.vitesse_mult(), float(planchers["vitesse_mult"])), "plancher de vitesse")
	verifier(proche(extreme.soin_mult(), float(planchers["soin_mult"])), "plancher de soin")
	verifier(extreme.detection_mult() <= 3.0, "plafond de detection")
	verifier(extreme.degats() >= 1, "degats jamais nuls")
	var a := EtatRun.new()
	a.cicatrices.append("os")
	var sans := a.vitesse_mult()
	a.acquerir("anneau_revenants")
	verifier(a.vitesse_mult() > sans and a.vitesse_mult() < 1.0, "anneau des revenants attenue les malus")
	var alea := RandomNumberGenerator.new()
	alea.seed = 11
	var t := EtatRun.new()
	var vus := {}
	for i in 5:
		vus[t.tirer_cicatrice(alea)] = true
	verifier(vus.size() == 5, "cinq tirages donnent cinq cicatrices differentes")
	t.tirer_cicatrice(alea)
	verifier(t.cicatrices.size() == 6, "doublon autorise apres les cinq")
	t.morts = 1
	verifier(proche(t.multiplicateur_gardien(), 1.0), "escalade palier 1")
	t.morts = 3
	verifier(proche(t.multiplicateur_gardien(), 1.6), "escalade palier 3")
	t.morts = 40
	verifier(proche(t.multiplicateur_gardien(), 2.5), "escalade plafonnee")

func test_artisanat() -> void:
	var m := _meta()
	var r := EtatRun.new()
	verifier(not Artisanat.peut_fabriquer("epee_bois", r, m, 1), "pas de fabrication sans materiaux")
	r.ajouter_materiau("bois", 2)
	verifier(Artisanat.fabriquer("epee_bois", r, m, 1), "fabrication")
	verifier(r.quantite("bois") == 0 and r.possede("epee_bois"), "materiaux consommes")
	r.ajouter_materiau("bois", 5)
	verifier(not Artisanat.peut_fabriquer("epee_bois", r, m, 1), "equipement fabrique une seule fois")
	r.ajouter_materiau("fer", 3)
	r.ajouter_materiau("charbon", 1)
	verifier(Artisanat.raison_refus("epee_fer", r, m, 3) == "Recette non maîtrisée", "recette non maitrisee refusee")
	m.decouvrir("epee_fer")
	m.gagner_pc(2)
	m.maitriser("epee_fer")
	verifier(not Artisanat.peut_fabriquer("epee_fer", r, m, 1), "niveau d'etabli insuffisant")
	verifier(Artisanat.fabriquer("epee_fer", r, m, 2), "fabrication a l'etabli de niveau 2")
	r.ajouter_materiau("cuir", 2)
	verifier(Artisanat.fabriquer("potion_petite", r, m, 1) and Artisanat.fabriquer("potion_petite", r, m, 1), "consommable fabricable plusieurs fois")
	verifier(int(r.consommables["potion_petite"]) == 2, "deux potions")

func test_consommables() -> void:
	var r := EtatRun.new()
	r.acquerir("potion_petite")
	verifier(r.utiliser_consommable().is_empty(), "potion refusee a pleine vie")
	r.subir(4)
	var effet := r.utiliser_consommable()
	verifier(not effet.is_empty() and r.pv == 5, "potion soigne 3")
	verifier(String(r.equipement["consommable"]) == "", "emplacement vide apres la derniere potion")
	r.cicatrices.append("ame")
	r.acquerir("potion_petite")
	r.subir(3)
	r.utiliser_consommable()
	verifier(r.pv == 4, "cicatrice de l'ame reduit le soin")
	r.acquerir("elixir_resurgence")
	r.equiper("consommable", "elixir_resurgence")
	var avant := r.degats()
	r.utiliser_consommable()
	verifier(r.pv == r.pv_max() and r.degats() > avant, "elixir : soin complet et bonus")
	r.avancer(60.0)
	verifier(r.degats() == avant, "bonus de l'elixir temporaire")
	r.acquerir("bombe_instable")
	r.equiper("consommable", "bombe_instable")
	verifier(r.utiliser_consommable().has("explosion") and int(r.style["explosifs"]) == 1, "bombe utilisee")

func test_progression() -> void:
	var r := EtatRun.new()
	r.visiter_biome("biome1")
	r.visiter_biome("biome1")
	r.visiter_biome("biome2")
	r.vaincre_boss("gardien_racines")
	r.salles_secretes = 1
	r.elites = 2
	r.resurrections = 1
	var echec := r.pc_run(false)
	verifier(int(echec["total"]) == 4, "PC d'un run rate : moitie arrondie en dessous")
	var victoire := r.pc_run(true)
	verifier(int(victoire["total"]) == 11, "PC d'un run reussi avec bonus")
	verifier(not r.miroir_ouvert(), "miroir ferme sans le Gardien du Noyau")
	r.vaincre_boss("gardien_noyau")
	verifier(r.miroir_ouvert(), "miroir ouvert apres le Gardien du Noyau")

func test_generateur() -> void:
	for id in Donnees.BIOMES:
		var config := Donnees.biome(id)
		var bornes: Array = config["salles"]
		for graine in [1, 2, 3, 77, 4242]:
			var g := Generateur.generer(id, graine)
			var salles: Array = g["salles"]
			var principales := int(g["boss"]) + 1
			verifier(principales >= int(bornes[0]) and principales <= int(bornes[1]), id + " : nombre de salles")
			verifier(Generateur.atteignables(g) == salles.size(), id + " : toutes les salles atteignables")
			verifier(String(salles[int(g["boss"])]["type"]) == "boss", id + " : salle de boss en fin de chemin")
			var total := Generateur.total_gisements(g)
			for mat in config["gisements"]:
				verifier(int(total.get(mat, 0)) == int(config["gisements"][mat]), id + " : gisements garantis " + String(mat))
			var secretes := 0
			var etablis := 0
			for s in salles:
				if String(s["type"]) == "secrete":
					secretes += 1
				if String(s["type"]) == "etabli":
					etablis += 1
				for slot in s["portes"]:
					var lien: Dictionary = s["portes"][slot]
					var retour: Dictionary = salles[int(lien["vers"])]["portes"][String(lien["slot"])]
					verifier(int(retour["vers"]) == int(s["id"]), id + " : porte reciproque")
			verifier(secretes == 1, id + " : une salle secrete")
			verifier(etablis == (1 if int(config.get("etabli", 0)) > 0 else 0), id + " : etabli de biome")
	var a := Generateur.generer("biome1", 5)
	var b := Generateur.generer("biome1", 5)
	var c := Generateur.generer("biome1", 6)
	verifier(JSON.stringify(a) == JSON.stringify(b), "meme graine, meme biome")
	verifier(JSON.stringify(a) != JSON.stringify(c), "graines differentes, biomes differents")

func test_gabarits() -> void:
	for nom in Gabarits.NOMS:
		for graine in [1, 9, 123]:
			var portes := ["ouest", "est", "nord", "sud", "haut", "bas"]
			var plan := Gabarits.construire(nom, graine, portes, false, false)
			verifier((plan["portes"] as Dictionary).size() == 6, nom + " : six portes placees")
			verifier((plan["blocs"] as Array).size() > 0, nom + " : des blocs")
			verifier((plan["sol"] as Array).size() >= 3, nom + " : points d'apparition")
			for slot in portes:
				var chemin: Array = plan["chemins"][slot]
				verifier(chemin.size() >= 2 and (chemin[chemin.size() - 1] as Vector3).distance_to(plan["portes"][slot]) < 0.01, nom + " : chemin vers " + slot)
			var haut: Array = plan["chemins"]["haut"]
			for i in range(2, haut.size()):
				var ecart := (haut[i] as Vector3).y - (haut[i - 1] as Vector3).y
				verifier(ecart <= 1.45, nom + " : marche franchissable d'un saut")
	var x := Gabarits.construire("piliers", 4, ["est"], false, false)
	var y := Gabarits.construire("piliers", 4, ["est"], false, false)
	verifier(var_to_str(x) == var_to_str(y), "gabarit deterministe")

func test_miroir() -> void:
	var r := EtatRun.new()
	r.visiter_biome("biome4")
	var faible := Miroir.composer(r)
	verifier((faible["modules"] as Array).size() == 1 and (faible["mutations"] as Array).is_empty(), "miroir minimal valide")
	verifier((faible["attaques"] as Array).size() >= 3, "miroir minimal : attaques de base + biome")
	var riche := EtatRun.new()
	for id in Donnees.BIOMES:
		riche.visiter_biome(id)
		riche.visiter_biome(id)
	riche.cicatrices.append("sang")
	riche.cicatrices.append("os")
	riche.cicatrices.append("peur")
	var fort := Miroir.composer(riche)
	verifier((fort["modules"] as Array).size() == 4, "quatre modules de biome")
	verifier((fort["mutations"] as Array).size() == 3, "trois mutations")
	verifier(int(fort["pv"]) > int(faible["pv"]), "plus de biomes, plus de pv")
	verifier(float(fort["vitesse"]) > float(faible["vitesse"]), "cicatrice de la peur accelere le miroir")
	verifier(int(fort["reduction"]) >= 1 and fort.has("saignement"), "mutations appliquees")
	verifier((fort["attaques"] as Array).size() > (faible["attaques"] as Array).size(), "plus d'attaques")
