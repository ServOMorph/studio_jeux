class_name Salle
extends RefCounted

static func creer_joueur(parent: Node, position_monde: Vector3, yaw: float = 0.0) -> Joueur:
	var joueur := Joueur.new()
	joueur.name = "Joueur"
	joueur.run = Flux.run
	parent.add_child(joueur)
	joueur.placer(position_monde, yaw)
	joueur.infini = bool(Flux.dev.get("infini", false))
	joueur.degats_dev = int(Flux.dev.get("degats", 0))
	joueur.est_mort.connect(Flux.mort_joueur)
	attacher_pilote(joueur)
	return joueur

static func attacher_pilote(joueur: Joueur) -> void:
	var controle := Controle.new()
	controle.name = "Controle"
	controle.add_to_group("controle")
	controle.yaw = joueur.rotation.y
	joueur.add_child(controle)
	if Flux.options.has("robot"):
		var robot := Robot.new()
		robot.name = "Robot"
		robot.controle = controle
		joueur.add_child(robot)
		joueur.pilote = robot
	else:
		joueur.pilote = controle

static func _materiau(genre: String, theme: Dictionary) -> Material:
	var sol := Color(String(theme.get("sol", "#555555")))
	var sol2 := Color(String(theme.get("sol2", "#333333")))
	var mur := Color(String(theme.get("mur", "#444444")))
	match genre:
		"sol", "ile":
			return Fabrique.materiau_roche(sol, sol2, 0.12)
		"pont":
			return Fabrique.materiau_roche(Color("#7a5a34"), Color("#3a2614"), 0.5)
		"colonne":
			return Fabrique.materiau_roche(mur.lightened(0.3), mur, 0.5)
		"marche", "plateforme_haute":
			return Fabrique.materiau_roche(mur.lightened(0.22), sol2, 0.3)
		"mur":
			return Fabrique.materiau_roche(mur, mur.darkened(0.5), 0.08, 1.6)
	return Fabrique.materiau_roche(mur.lightened(0.12), mur.darkened(0.3), 0.25)

static func _sur_sol(plan: Dictionary, p: Vector3) -> bool:
	for b in plan["blocs"]:
		var genre := String(b["g"])
		if genre != "sol" and genre != "ile" and genre != "pont":
			continue
		var c: Vector3 = b["p"]
		var t: Vector3 = b["s"]
		if absf(c.y + t.y * 0.5) > 0.05:
			continue
		if absf(p.x - c.x) < t.x * 0.5 - 0.6 and absf(p.z - c.z) < t.z * 0.5 - 0.6:
			return true
	return false

static func _encombre(plan: Dictionary, p: Vector3) -> bool:
	for b in plan["blocs"]:
		var genre := String(b["g"])
		if genre == "sol" or genre == "ile" or genre == "pont":
			continue
		var c: Vector3 = b["p"]
		var t: Vector3 = b["s"]
		if absf(p.x - c.x) < t.x * 0.5 + 0.5 and absf(p.z - c.z) < t.z * 0.5 + 0.5:
			return true
	return false

static func construire(plan: Dictionary, theme: Dictionary, graine: int, options: Dictionary = {}) -> Node3D:
	var racine := Node3D.new()
	racine.name = "Salle"
	var alea := RandomNumberGenerator.new()
	alea.seed = graine + 77
	var dim: Vector3 = plan["dim"]
	var accent := Color(String(theme.get("accent", "#ffffff")))
	for b in plan["blocs"]:
		racine.add_child(Fabrique.corps_statique(b["p"], b["s"], _materiau(String(b["g"]), theme)))
		if String(b["g"]) == "ile":
			var c: Vector3 = b["p"]
			var t: Vector3 = b["s"]
			var dessous := Fabrique.piece("k", c + Vector3(0, -t.y * 0.5 - t.x * 0.35, 0), Vector3(t.x * 1.05, t.x * 0.7, t.z * 1.05), _materiau("mur", theme), Vector3(180, alea.randf() * 90.0, 0))
			racine.add_child(dessous)
		elif String(b["g"]) == "marche" or String(b["g"]) == "plateforme_haute":
			var c: Vector3 = b["p"]
			var lumiere := Fabrique.piece("b", c + Vector3(0, -0.45, 0), Vector3((b["s"] as Vector3).x * 0.6, 0.08, (b["s"] as Vector3).z * 0.6), Fabrique.materiau(accent, 0.4, 2.5))
			racine.add_child(lumiere)
	if bool(plan["murs"]):
		var epaisseur := 3.0
		var hauteur := dim.y
		var mur := _materiau("mur", theme)
		racine.add_child(Fabrique.corps_statique(Vector3(0, hauteur * 0.5 - 2.0, -dim.z * 0.5 - epaisseur * 0.5), Vector3(dim.x + epaisseur * 2.0, hauteur + 4.0, epaisseur), mur))
		racine.add_child(Fabrique.corps_statique(Vector3(0, hauteur * 0.5 - 2.0, dim.z * 0.5 + epaisseur * 0.5), Vector3(dim.x + epaisseur * 2.0, hauteur + 4.0, epaisseur), mur))
		racine.add_child(Fabrique.corps_statique(Vector3(-dim.x * 0.5 - epaisseur * 0.5, hauteur * 0.5 - 2.0, 0), Vector3(epaisseur, hauteur + 4.0, dim.z), mur))
		racine.add_child(Fabrique.corps_statique(Vector3(dim.x * 0.5 + epaisseur * 0.5, hauteur * 0.5 - 2.0, 0), Vector3(epaisseur, hauteur + 4.0, dim.z), mur))
		for i in 26:
			var cote := i % 4
			var t := alea.randf_range(-0.5, 0.5)
			var p := Vector3.ZERO
			if cote == 0:
				p = Vector3(t * dim.x, 0, -dim.z * 0.5 + 0.3)
			elif cote == 1:
				p = Vector3(t * dim.x, 0, dim.z * 0.5 - 0.3)
			elif cote == 2:
				p = Vector3(-dim.x * 0.5 + 0.3, 0, t * dim.z)
			else:
				p = Vector3(dim.x * 0.5 - 0.3, 0, t * dim.z)
			var proche_porte := false
			for slot in plan["portes"]:
				if (plan["portes"][slot] as Vector3).distance_to(p) < 4.5:
					proche_porte = true
			if proche_porte:
				continue
			var h := alea.randf_range(2.0, 9.0)
			var bloc := Fabrique.piece("s", p + Vector3(0, h * 0.35, 0), Vector3(alea.randf_range(2.5, 5.0), h, alea.randf_range(2.5, 5.0)), mur, Vector3(alea.randf_range(-10, 10), alea.randf() * 180.0, alea.randf_range(-10, 10)))
			racine.add_child(bloc)
		if bool(options.get("toit", false)):
			racine.add_child(Fabrique.corps_statique(Vector3(0, hauteur + 1.0, 0), Vector3(dim.x + 6.0, 2.0, dim.z + 6.0), mur))
			for i in 16:
				var h := alea.randf_range(1.0, 4.5)
				racine.add_child(Fabrique.piece("k", Vector3(alea.randf_range(-0.5, 0.5) * dim.x, hauteur - h * 0.5, alea.randf_range(-0.5, 0.5) * dim.z), Vector3(alea.randf_range(0.6, 1.6), h, alea.randf_range(0.6, 1.6)), mur, Vector3(180, 0, 0)))
	for f in plan["fosses"]:
		var c: Vector3 = f["p"]
		var t: Vector3 = f["s"]
		if bool(plan["lave"]):
			var lave := Fabrique.piece("b", Vector3(c.x, -3.0, c.z), Vector3(t.x, 0.4, t.z), Fabrique.materiau_shader(Fabrique.SHADER_LAVE, {"bruit": Fabrique.bruit(0.02, 5, false)}))
			racine.add_child(lave)
			var l := Fabrique.lueur(Color("#ff6a1a"), 16.0, 2.4)
			l.position = Vector3(c.x, -1.0, c.z)
			racine.add_child(l)
		else:
			racine.add_child(Fabrique.piece("b", Vector3(c.x, -7.0, c.z), Vector3(t.x, 0.4, t.z), Fabrique.materiau(Color("#050608"), 1.0)))
	if bool(plan["lave"]) and bool(plan["murs"]):
		for i in 5:
			var p := Vector3(alea.randf_range(-0.45, 0.45) * dim.x, 0, alea.randf_range(-0.45, 0.45) * dim.z)
			if _sur_sol(plan, p) and not _encombre(plan, p) and absf(p.z) > 4.0:
				var d := Fabrique.decor("fissure", alea, theme)
				d.position = p
				racine.add_child(d)
	var genres: Array = theme.get("decor", [])
	var poses := 0
	var essais := 0
	var grands := 0
	var voulu := int(options.get("decors", 34))
	while poses < voulu and essais < 300 and not genres.is_empty():
		essais += 1
		var p := Vector3(alea.randf_range(-0.48, 0.48) * dim.x, 0, alea.randf_range(-0.48, 0.48) * dim.z)
		if not _sur_sol(plan, p) or _encombre(plan, p):
			continue
		var genre := String(genres[alea.randi_range(0, genres.size() - 1)])
		if genre == "nuage":
			continue
		if absf(p.z) < 2.5 and genre in ["etai", "monolithe", "ruine", "racine", "lanterne", "caisse"]:
			continue
		if genre in Decors.GRANDS and (absf(p.z) < 5.0 or grands >= 5):
			continue
		if genre in Decors.GRANDS:
			grands += 1
		var d := Decors.decor(genre, alea, theme)
		d.position = p
		d.rotation.y = alea.randf() * TAU
		racine.add_child(d)
		poses += 1
	if "nuage" in genres:
		for i in 12:
			var d := Fabrique.decor("nuage", alea, theme)
			d.position = Vector3(alea.randf_range(-70, 70), alea.randf_range(-22, -5), alea.randf_range(-60, 60))
			racine.add_child(d)
		for i in 9:
			var angle := alea.randf() * TAU
			var distance := alea.randf_range(45.0, 90.0)
			var taille := alea.randf_range(6.0, 16.0)
			var ile := Node3D.new()
			ile.position = Vector3(cos(angle) * distance, alea.randf_range(-12.0, 22.0), sin(angle) * distance)
			ile.add_child(Fabrique.piece("c", Vector3.ZERO, Vector3(taille, 1.2, taille), _materiau("sol", theme)))
			ile.add_child(Fabrique.piece("k", Vector3(0, -taille * 0.45, 0), Vector3(taille, taille * 0.9, taille), _materiau("mur", theme), Vector3(180, 0, 0)))
			var cristal := Fabrique.decor("cristal", alea, theme)
			cristal.scale = Vector3.ONE * 2.0
			ile.add_child(cristal)
			racine.add_child(ile)
	for a in plan["ancres"]:
		var marque := Fabrique.piece("s", a, Vector3.ONE * 0.22, Fabrique.materiau(Color("#ffe9a0"), 0.3, 3.0))
		racine.add_child(marque)
	var particules := Fabrique.ambiance_particules(accent, Vector3(dim.x, 9.0, dim.z), int(options.get("particules", 70)), 0.35, 0.035)
	particules.position.y = 4.0
	racine.add_child(particules)
	return racine
