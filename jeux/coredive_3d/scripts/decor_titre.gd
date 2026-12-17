extends Node3D

var _pivot: Node3D
var _temps := 0.0

func _ready() -> void:
	var theme := {"sol": "#2a2430", "mur": "#2a2430", "accent": "#7fd6ff", "brouillard": "#141022", "densite": 0.03, "ambiante": "#5a5a80", "energie_ambiante": 0.5, "soleil": "#bfd6ff", "energie_soleil": 0.6, "ciel": "#241c52", "plafond": false}
	add_child(Fabrique.environnement(theme))
	_pivot = Node3D.new()
	add_child(_pivot)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 4.5, 15)
	camera.rotation_degrees = Vector3(-8, 0, 0)
	camera.fov = 60.0
	_pivot.add_child(camera)
	camera.current = true
	add_child(Fabrique.piece("c", Vector3(0, -0.5, 0), Vector3(26, 1, 26), Fabrique.materiau_roche(Color("#3a3444"), Color("#1a1620"), 0.2)))
	var coeur := Fabrique.piece("s", Vector3(0, 4.2, 0), Vector3.ONE * 3.0, Fabrique.materiau(Color("#ff8a3a"), 0.3, 5.0))
	add_child(coeur)
	var l := Fabrique.lueur(Color("#ff8a3a"), 30.0, 3.0, true)
	l.position = Vector3(0, 4.2, 0)
	add_child(l)
	var alea := RandomNumberGenerator.new()
	alea.seed = 12
	var couleurs := ["#7ad65a", "#ffb03a", "#6fe3ff", "#ff6a2a"]
	for i in 4:
		var angle := TAU * float(i) / 4.0 + 0.6
		var portail := Fabrique.portail(Color(couleurs[i]), 4.0)
		portail.position = Vector3(cos(angle) * 9.5, 0, sin(angle) * 9.5)
		portail.rotation.y = -angle + PI * 0.5
		add_child(portail)
	for i in 14:
		var angle := alea.randf() * TAU
		var d := Fabrique.decor("monolithe" if i % 3 == 0 else "cristal", alea, theme)
		d.position = Vector3(cos(angle), 0, sin(angle)) * alea.randf_range(11.0, 13.0)
		add_child(d)
	var particules := Fabrique.ambiance_particules(Color("#ffb070"), Vector3(24, 10, 24), 90, 0.4, 0.04)
	particules.position.y = 4.0
	add_child(particules)

func _process(delta: float) -> void:
	_temps += delta
	_pivot.rotation.y = _temps * 0.07
