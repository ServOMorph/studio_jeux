class_name Decors
extends RefCounted

const GRANDS := ["arbre", "arche_mousse", "portique", "arche_brisee", "pic", "grand_cristal"]

static func decor(genre: String, alea: RandomNumberGenerator, theme: Dictionary) -> Node3D:
	var accent := Color(String(theme.get("accent", "#ffffff")))
	var mur := Color(String(theme.get("mur", "#555555")))
	var racine := Node3D.new()
	match genre:
		"arbre":
			var ecorce := Fabrique.materiau_roche(Color("#6a4a2c"), Color("#3a2816"), 0.7)
			var h := alea.randf_range(6.0, 10.0)
			racine.add_child(Fabrique.piece("k", Vector3(0, h * 0.5, 0), Vector3(2.4, h, 2.4), ecorce))
			for i in 4:
				var angle := TAU * float(i) / 4.0 + alea.randf()
				racine.add_child(Fabrique.piece("k", Vector3(cos(angle) * 1.1, 0.5, sin(angle) * 1.1), Vector3(0.9, 2.2, 0.9), ecorce, Vector3(sin(angle) * 55.0, 0, -cos(angle) * 55.0)))
			for i in 3:
				var t := alea.randf_range(3.0, 4.6)
				var feuillage := Fabrique.materiau(Color("#2c6e2e").lerp(accent, alea.randf() * 0.15), 0.9)
				racine.add_child(Fabrique.piece("b", Vector3(alea.randf_range(-1.6, 1.6), h * 0.72 + float(i) * 1.1, alea.randf_range(-1.6, 1.6)), Vector3(t, t * 0.5, t * 0.9), feuillage, Vector3(alea.randf_range(-12, 12), alea.randf() * 90.0, alea.randf_range(-12, 12))))
		"arche_mousse":
			var pierre := Fabrique.materiau_roche(mur.lightened(0.15), mur.darkened(0.3), 0.3)
			var mousse := Fabrique.materiau(Color("#3f8a34"), 0.9)
			var h := alea.randf_range(4.0, 5.6)
			for cote: float in [-1.0, 1.0]:
				racine.add_child(Fabrique.piece("b", Vector3(cote * 2.6, h * 0.5, 0), Vector3(1.5, h, 1.6), pierre, Vector3(0, alea.randf_range(-10, 10), cote * -5.0)))
			racine.add_child(Fabrique.piece("b", Vector3(0, h + 0.5, 0), Vector3(7.4, 1.3, 1.9), pierre, Vector3(0, 0, alea.randf_range(-4, 4))))
			racine.add_child(Fabrique.piece("b", Vector3(0, h + 1.2, 0), Vector3(7.0, 0.3, 2.1), mousse))
		"mousse":
			var vert := Fabrique.materiau(Color("#4a9a3a"), 0.9)
			var t := alea.randf_range(1.6, 3.4)
			racine.add_child(Fabrique.piece("c", Vector3(0, 0.03, 0), Vector3(t, 0.06, t * alea.randf_range(0.6, 1.0)), vert))
		"portique":
			var bois := Fabrique.materiau_roche(Color("#7a5230"), Color("#3e2814"), 1.0)
			for cote: float in [-1.0, 1.0]:
				racine.add_child(Fabrique.piece("b", Vector3(cote * 2.4, 2.3, 0), Vector3(0.7, 4.6, 0.7), bois, Vector3(0, 0, cote * 4.0)))
				racine.add_child(Fabrique.piece("b", Vector3(cote * 1.6, 4.0, 0), Vector3(0.4, 2.0, 0.4), bois, Vector3(0, 0, cote * 45.0)))
			racine.add_child(Fabrique.piece("b", Vector3(0, 4.8, 0), Vector3(6.4, 0.7, 0.8), bois))
			racine.add_child(Fabrique.piece("b", Vector3(1.0, 4.0, 0), Vector3(0.05, 0.9, 0.05), Fabrique.materiau(Color("#2a2622"), 0.5, 0.0, 0.8)))
			racine.add_child(Fabrique.piece("b", Vector3(1.0, 3.4, 0), Vector3(0.4, 0.5, 0.4), Fabrique.materiau(Color("#ffb84a"), 0.4, 3.5)))
			var l := Fabrique.lueur(Color("#ffb060"), 10.0, 1.6)
			l.position = Vector3(1.0, 3.2, 0)
			racine.add_child(l)
		"eboulis":
			var roche := Fabrique.materiau_roche(mur.lightened(0.2), mur.darkened(0.2), 0.3)
			for i in alea.randi_range(2, 4):
				var t := alea.randf_range(0.7, 1.8)
				racine.add_child(Fabrique.piece("b", Vector3(alea.randf_range(-0.9, 0.9), t * 0.35, alea.randf_range(-0.9, 0.9)), Vector3(t, t * 0.8, t * 0.9), roche, Vector3(alea.randf_range(-25, 25), alea.randf() * 90.0, alea.randf_range(-25, 25))))
		"arche_brisee":
			var marbre := Fabrique.materiau_roche(Color("#c8d0e2"), Color("#8a94ac"), 0.4)
			var h := alea.randf_range(5.0, 7.5)
			racine.add_child(Fabrique.piece("b", Vector3(-2.4, h * 0.5, 0), Vector3(1.3, h, 1.3), marbre))
			racine.add_child(Fabrique.piece("b", Vector3(2.4, h * 0.32, 0), Vector3(1.3, h * 0.64, 1.3), marbre, Vector3(0, 12, 3)))
			racine.add_child(Fabrique.piece("b", Vector3(-2.4, h + 0.3, 0), Vector3(1.8, 0.6, 1.8), marbre))
			racine.add_child(Fabrique.piece("b", Vector3(-1.1, h + 0.9, 0), Vector3(3.2, 0.9, 1.3), marbre, Vector3(0, 0, -14)))
			racine.add_child(Fabrique.piece("b", Vector3(3.4, 0.4, 1.2), Vector3(1.6, 0.8, 1.1), marbre, Vector3(10, 35, 20)))
		"pic":
			var roche := Fabrique.materiau_roche(Color("#5a1c1c"), Color("#200a0c"), 0.3)
			for i in alea.randi_range(2, 3):
				var h := alea.randf_range(4.0, 9.0)
				racine.add_child(Fabrique.piece("p", Vector3(alea.randf_range(-1.4, 1.4), h * 0.48, alea.randf_range(-1.0, 1.0)), Vector3(h * 0.34, h, h * 0.3), roche, Vector3(alea.randf_range(-10, 10), alea.randf() * 180.0, alea.randf_range(-10, 10))))
			racine.add_child(Fabrique.piece("c", Vector3(0, 0.03, 0), Vector3(3.6, 0.05, 2.8), Fabrique.materiau(accent, 0.4, 1.2)))
		"lave":
			var t := alea.randf_range(2.4, 4.6)
			racine.add_child(Fabrique.piece("c", Vector3(0, 0.03, 0), Vector3(t, 0.05, t * alea.randf_range(0.5, 0.9)), Fabrique.materiau(Color("#ff6a1a"), 0.3, 1.3)))
			racine.add_child(Fabrique.piece("c", Vector3(0, 0.05, 0), Vector3(t * 0.55, 0.05, t * 0.35), Fabrique.materiau(Color("#ffa030"), 0.3, 1.8)))
			var l := Fabrique.lueur(Color("#ff5a1a"), 9.0, 1.4)
			l.position.y = 1.0
			racine.add_child(l)
		"grand_cristal":
			var mat := Fabrique.materiau(accent, 0.12, 1.3, 0.2)
			var h := alea.randf_range(2.6, 3.8)
			racine.add_child(Fabrique.piece("k", Vector3(0, h * 0.5, 0), Vector3(h * 0.42, h, h * 0.42), mat))
			for i in 4:
				var angle := TAU * float(i) / 4.0 + alea.randf()
				var hh := h * alea.randf_range(0.35, 0.6)
				racine.add_child(Fabrique.piece("k", Vector3(cos(angle) * 0.7, hh * 0.42, sin(angle) * 0.7), Vector3(hh * 0.4, hh, hh * 0.4), mat, Vector3(sin(angle) * 32.0, 0, -cos(angle) * 32.0)))
			var l := Fabrique.lueur(accent, 12.0, 2.0)
			l.position.y = h * 0.6
			racine.add_child(l)
		_:
			racine.free()
			return Fabrique.decor(genre, alea, theme)
	return racine
