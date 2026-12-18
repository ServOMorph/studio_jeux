class_name Gabarits
extends RefCounted

const LONGUEUR := 46.0
const LARGEUR := 30.0
const MARCHE := 1.3
const NOMS: Array[String] = ["plaine", "terrasses", "piliers", "pont", "fosse", "colonnade", "balcons", "ilots", "spirale", "arene"]

static func _bloc(liste: Array, centre: Vector3, taille: Vector3, genre: String) -> void:
	liste.append({"p": centre, "s": taille, "g": genre})

static func _dessus(liste: Array, x: float, z: float, hauteur: float, taille_x: float, taille_z: float, genre: String) -> Vector3:
	_bloc(liste, Vector3(x, hauteur * 0.5, z), Vector3(taille_x, hauteur, taille_z), genre)
	return Vector3(x, hauteur, z)

static func _flottant(liste: Array, x: float, y: float, z: float, taille_x: float, taille_z: float, genre: String) -> Vector3:
	_bloc(liste, Vector3(x, y - 0.4, z), Vector3(taille_x, 0.8, taille_z), genre)
	return Vector3(x, y, z)

static func _libre(p: Vector3, l: float) -> bool:
	if absf(p.z) < 3.2:
		return false
	if absf(p.x + l * 0.3) < 3.2:
		return false
	if absf(p.x - l * 0.25) < 8.0 and absf(p.z + LARGEUR * 0.2) < 8.0:
		return false
	return true

static func construire(gabarit: String, graine: int, portes: Array, vide: bool, lave: bool) -> Dictionary:
	var alea := RandomNumberGenerator.new()
	alea.seed = graine
	var l := LONGUEUR
	var w := LARGEUR
	if gabarit == "arene":
		l = 42.0
		w = 42.0
	var blocs: Array = []
	var sol: Array = []
	var hauts: Array = []
	var ancres: Array = []
	var fosses: Array = []
	var sans_sol := gabarit == "ilots"
	var x_colonne := -l * 0.3
	if gabarit == "pont":
		var trou := 12.0
		_bloc(blocs, Vector3(-(l + trou) * 0.25 - 0.0, -1.0, 0), Vector3((l - trou) * 0.5, 2.0, w), "sol")
		_bloc(blocs, Vector3((l + trou) * 0.25, -1.0, 0), Vector3((l - trou) * 0.5, 2.0, w), "sol")
		_bloc(blocs, Vector3(0, -0.4, 0), Vector3(trou + 0.4, 0.8, 4.2), "pont")
		fosses.append({"p": Vector3(0, -6.0, 0), "s": Vector3(trou, 1.0, w)})
		for cote: float in [-1.0, 1.0]:
			var y := 1.3 + alea.randf() * 1.4
			hauts.append(_flottant(blocs, 0.0, y, cote * (6.5 + alea.randf() * 3.0), 3.6, 3.6, "plateforme"))
		for i in 10:
			var p := Vector3(alea.randf_range(8.0, l * 0.5 - 4.0) * (1.0 if i % 2 == 0 else -1.0), 0, alea.randf_range(-w * 0.5 + 3.0, w * 0.5 - 3.0))
			if _libre(p, l):
				sol.append(p)
	elif sans_sol:
		var x := -l * 0.5 + 4.0
		_flottant(blocs, x, 0.0, 0, 8.0, 8.0, "ile")
		sol.append(Vector3(x + 1.5, 0, 2.0))
		while x < l * 0.5 - 10.0:
			var pas := alea.randf_range(5.6, 6.6)
			x += pas
			var taille := alea.randf_range(3.6, 5.2)
			_flottant(blocs, x, 0.0, 0, taille, taille, "ile")
			if absf(x - x_colonne) >= 6.6 and alea.randf() < 0.75:
				var cote := 1.0 if alea.randf() < 0.5 else -1.0
				var y := alea.randf_range(0.6, 2.4)
				var p := _flottant(blocs, x + alea.randf_range(-1.0, 1.0), y, cote * alea.randf_range(5.4, 7.2), 4.2, 4.2, "ile")
				hauts.append(p)
				sol.append(p + Vector3(0.8, 0, 0.5))
				if alea.randf() < 0.5:
					var q := _flottant(blocs, p.x + alea.randf_range(-2.0, 2.0), y + alea.randf_range(1.0, 1.3), cote * alea.randf_range(11.0, 12.5), 4.0, 4.0, "ile")
					hauts.append(q)
					sol.append(q)
		_flottant(blocs, l * 0.5 - 4.0, 0.0, 0, 8.0, 8.0, "ile")
		_flottant(blocs, 0.0, 0.0, 0, 6.0, 6.0, "ile")
		_flottant(blocs, x_colonne, 0.0, 0, 6.0, 6.0, "ile")
		for cote: float in [-1.0, 1.0]:
			_flottant(blocs, x_colonne, 0.0, cote * 5.4, 4.6, 4.2, "ile")
			_flottant(blocs, x_colonne, 0.0, cote * (w * 0.5 - 3.6), 7.0, 6.4, "ile")
			_flottant(blocs, x_colonne, 0.0, cote * (w * 0.25 + 0.6), 5.0, 4.6, "ile")
		sol.append(Vector3(l * 0.5 - 5.0, 0, -2.0))
	elif gabarit == "fosse":
		var x1 := -7.0
		var x2 := 11.0
		_bloc(blocs, Vector3((-l * 0.5 + x1) * 0.5, -1.0, 0), Vector3(x1 + l * 0.5, 2.0, w), "sol")
		_bloc(blocs, Vector3((l * 0.5 + x2) * 0.5, -1.0, 0), Vector3(l * 0.5 - x2, 2.0, w), "sol")
		_bloc(blocs, Vector3((x1 + x2) * 0.5, -1.0, 0), Vector3(x2 - x1, 2.0, 7.0), "sol")
		for cote: float in [-1.0, 1.0]:
			var profondeur := (w - 7.0) * 0.5
			var zc := cote * (3.5 + profondeur * 0.5)
			_bloc(blocs, Vector3((x1 + x2) * 0.5, -3.5, zc), Vector3(x2 - x1, 1.0, profondeur), "sol")
			_bloc(blocs, Vector3(x1 + 1.5, -2.25, zc), Vector3(3.0, 1.5, 4.0), "plateforme")
			_bloc(blocs, Vector3(x2 - 1.5, -2.25, zc), Vector3(3.0, 1.5, 4.0), "plateforme")
			for i in 3:
				var p := Vector3(alea.randf_range(x1 + 4.0, x2 - 4.0), -3.0, cote * alea.randf_range(5.5, w * 0.5 - 2.5))
				hauts.append(p)
				sol.append(p)
		for i in 6:
			var p := Vector3(alea.randf_range(13.0, l * 0.5 - 4.0), 0, alea.randf_range(-w * 0.5 + 3.0, w * 0.5 - 3.0))
			if _libre(p, l):
				sol.append(p)
	else:
		_bloc(blocs, Vector3(0, -1.0, 0), Vector3(l, 2.0, w), "sol")
	if gabarit == "plaine" or gabarit == "spirale" or gabarit == "arene":
		var nombre := 4 if gabarit == "arene" else alea.randi_range(5, 8)
		for i in nombre:
			var p := Vector3(alea.randf_range(-l * 0.5 + 5.0, l * 0.5 - 5.0), 0, alea.randf_range(-w * 0.5 + 4.0, w * 0.5 - 4.0))
			if gabarit == "arene":
				var angle := TAU * (float(i) + 0.5) / 4.0
				p = Vector3(cos(angle) * 12.0, 0, sin(angle) * 12.0)
				hauts.append(_dessus(blocs, p.x, p.z, 1.3, 2.6, 2.6, "pilier"))
				continue
			if not _libre(p, l):
				continue
			var h := MARCHE * float(alea.randi_range(1, 2))
			hauts.append(_dessus(blocs, p.x, p.z, h, alea.randf_range(2.2, 3.6), alea.randf_range(2.2, 3.6), "rocher"))
	if gabarit == "terrasses":
		for i in 4:
			var h := MARCHE * float(i + 1)
			var profondeur := 3.2
			var zc := -w * 0.5 + 1.0 + profondeur * (3.5 - float(i)) + 0.2
			var debut := -l * 0.5 + 16.0
			_bloc(blocs, Vector3((debut + l * 0.5) * 0.5, h * 0.5, zc - 1.0), Vector3(l * 0.5 - debut, h, profondeur), "plateforme")
			hauts.append(Vector3(alea.randf_range(debut + 2.0, l * 0.5 - 12.0), h, zc - 1.0))
			if i >= 2:
				sol.append(Vector3(alea.randf_range(debut + 2.0, l * 0.5 - 12.0), h, zc - 1.0))
	if gabarit == "piliers":
		for i in 12:
			var p := Vector3(alea.randf_range(-l * 0.5 + 5.0, l * 0.5 - 5.0), 0, alea.randf_range(-w * 0.5 + 4.0, w * 0.5 - 4.0))
			if not _libre(p, l):
				continue
			var h := MARCHE * float(alea.randi_range(1, 4))
			hauts.append(_dessus(blocs, p.x, p.z, h, 2.8, 2.8, "pilier"))
			ancres.append(Vector3(p.x, h + 0.2, p.z))
	if gabarit == "colonnade":
		for i in 7:
			var x := -l * 0.5 + 6.0 + float(i) * 5.6
			for cote: float in [-1.0, 1.0]:
				if absf(x - x_colonne) < 2.5:
					continue
				_dessus(blocs, x, cote * 6.5, 6.5, 1.3, 1.3, "colonne")
		_bloc(blocs, Vector3(6.0, MARCHE, w * 0.5 - 3.5), Vector3(l * 0.5, MARCHE * 2.0, 4.0), "plateforme")
		_bloc(blocs, Vector3(-7.0, MARCHE * 0.5, w * 0.5 - 3.5), Vector3(3.0, MARCHE, 4.0), "plateforme")
		for i in 3:
			hauts.append(Vector3(alea.randf_range(-3.0, 15.0), MARCHE * 2.0, w * 0.5 - 3.5))
	if gabarit == "balcons":
		for cote: float in [-1.0, 1.0]:
			var zc := cote * (w * 0.5 - 2.5)
			_bloc(blocs, Vector3(8.0, MARCHE * 4.0 - 0.4, zc), Vector3(l * 0.5, 0.8, 4.0), "plateforme")
			_dessus(blocs, 2.0, cote * (w * 0.5 - 7.5), MARCHE, 3.0, 3.0, "pilier")
			_dessus(blocs, 6.0, cote * (w * 0.5 - 7.0), MARCHE * 2.0, 3.0, 3.0, "pilier")
			_dessus(blocs, 10.0, cote * (w * 0.5 - 6.5), MARCHE * 3.0, 3.0, 3.0, "pilier")
			for i in 2:
				hauts.append(Vector3(alea.randf_range(0.0, 18.0), MARCHE * 4.0, zc))
			ancres.append(Vector3(8.0, MARCHE * 4.0 + 0.3, zc - cote * 1.9))
	if not sans_sol and gabarit != "pont" and gabarit != "fosse":
		for i in 60:
			if sol.size() >= 12:
				break
			var p := Vector3(alea.randf_range(-l * 0.5 + 4.0, l * 0.5 - 4.0), 0, alea.randf_range(-w * 0.5 + 3.5, w * 0.5 - 3.5))
			var bloque := false
			for b in blocs:
				if String(b["g"]) == "sol":
					continue
				var c: Vector3 = b["p"]
				var t: Vector3 = b["s"]
				if absf(p.x - c.x) < t.x * 0.5 + 1.0 and absf(p.z - c.z) < t.z * 0.5 + 1.0:
					bloque = true
					break
			if not bloque and (_libre(p, l) or gabarit == "arene"):
				sol.append(p)
	var centre := Vector3.ZERO
	var positions := {
		"ouest": Vector3(-l * 0.5 + 2.0, 0, 0),
		"est": Vector3(l * 0.5 - 2.0, 0, 0),
		"nord": Vector3(x_colonne, 0, -w * 0.5 + 2.0),
		"sud": Vector3(x_colonne, 0, w * 0.5 - 2.0),
		"bas": Vector3(x_colonne, 0, w * 0.25 + 0.6),
	}
	var chemins := {
		"ouest": [centre, positions["ouest"]],
		"est": [centre, positions["est"]],
		"nord": [centre, Vector3(x_colonne, 0, 0), positions["nord"]],
		"sud": [centre, Vector3(x_colonne, 0, 0), positions["sud"]],
		"bas": [centre, Vector3(x_colonne, 0, 0), positions["bas"]],
	}
	if "haut" in portes:
		var base := Vector3(l * 0.25, 0, -w * 0.2)
		var rayon := 5.0
		var marches := 7
		var chemin: Array = [centre, Vector3(l * 0.25, 0, base.z + rayon + 2.1)]
		if sans_sol:
			_flottant(blocs, base.x, 0.0, base.z + rayon + 0.6, 5.0, 6.2, "ile")
			_flottant(blocs, base.x, 0.0, (base.z + rayon) * 0.5, 4.4, 4.4, "ile")
		var dernier := Vector3.ZERO
		for i in marches:
			var angle := PI * 0.5 + float(i) * deg_to_rad(42.0)
			var y := MARCHE * float(i + 1)
			dernier = _flottant(blocs, base.x + cos(angle) * rayon, y, base.z + sin(angle) * rayon, 2.8, 2.8, "marche")
			chemin.append(dernier)
		var angle_fin := PI * 0.5 + float(marches) * deg_to_rad(42.0)
		var sommet := Vector3(base.x + cos(angle_fin) * (rayon - 1.2), MARCHE * float(marches + 1), base.z + sin(angle_fin) * (rayon - 1.2))
		_flottant(blocs, sommet.x, sommet.y, sommet.z, 5.0, 5.0, "plateforme_haute")
		chemin.append(sommet)
		positions["haut"] = sommet
		chemins["haut"] = chemin
		ancres.append(sommet + Vector3(0, 0.3, 0))
	var portes_utiles := {}
	var chemins_utiles := {}
	for slot in portes:
		if positions.has(slot):
			portes_utiles[slot] = positions[slot]
			chemins_utiles[slot] = chemins[slot]
	return {
		"gabarit": gabarit, "dim": Vector3(l, 16.0, w), "blocs": blocs, "portes": portes_utiles, "chemins": chemins_utiles,
		"sol": sol, "hauts": hauts, "ancres": ancres, "fosses": fosses, "centre": centre,
		"vide": vide or sans_sol, "murs": not vide and not sans_sol, "lave": lave,
	}
