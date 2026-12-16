class_name ZoneDanger
extends Node3D

var rayon := 3.0
var delai := 1.0
var degats := 1
var cible := "joueur"
var couleur := Color("#ff3a2a")
var onde := false
var vitesse_onde := 8.0
var effets := {}
var _temps := 0.0
var _materiau: ShaderMaterial
var _disque: MeshInstance3D
var _position := Vector3.ZERO
var _touche := false
var _rayon_courant := 0.0

func preparer(position_monde: Vector3, rayon_zone: float, delai_zone: float, degats_zone: int, camp_cible: String, teinte: Color) -> void:
	_position = position_monde
	rayon = rayon_zone
	delai = delai_zone
	degats = degats_zone
	cible = camp_cible
	couleur = teinte

func _ready() -> void:
	add_to_group("zones_danger")
	global_position = _position + Vector3(0, 0.08, 0)
	_disque = MeshInstance3D.new()
	var quad := PlaneMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_disque.mesh = quad
	_materiau = Fabrique.materiau_shader(Fabrique.SHADER_ZONE, {"couleur": couleur, "progression": 0.0, "anneau": 1.0 if onde else 0.0})
	_disque.material_override = _materiau
	_disque.scale = Vector3(rayon, 1.0, rayon) if not onde else Vector3(0.5, 1.0, 0.5)
	add_child(_disque)
	if not onde:
		Son.jouer("alerte_zone", global_position, -6.0)

func _physics_process(delta: float) -> void:
	_temps += delta
	if onde:
		_rayon_courant += vitesse_onde * delta
		_disque.scale = Vector3(_rayon_courant, 1.0, _rayon_courant)
		if not _touche:
			for j in get_tree().get_nodes_in_group("joueur"):
				var joueur := j as Joueur
				if joueur == null:
					continue
				var d := Vector2(joueur.global_position.x - global_position.x, joueur.global_position.z - global_position.z).length()
				if absf(d - _rayon_courant * 0.95) < 0.7 and joueur.global_position.y - global_position.y < 0.9:
					joueur.subir(degats, global_position)
					_touche = true
		if _rayon_courant >= rayon:
			queue_free()
		return
	_materiau.set_shader_parameter("progression", clampf(_temps / maxf(delai, 0.01), 0.0, 1.0))
	if _temps >= delai:
		_exploser()

func _exploser() -> void:
	Son.jouer("explosion", global_position, -3.0)
	Fabrique.eclat(get_parent(), global_position + Vector3(0, 0.4, 0), couleur, 28, 8.0, 0.6)
	if cible == "joueur":
		for j in get_tree().get_nodes_in_group("joueur"):
			var joueur := j as Joueur
			if joueur == null:
				continue
			var d := Vector2(joueur.global_position.x - global_position.x, joueur.global_position.z - global_position.z).length()
			if d <= rayon and absf(joueur.global_position.y - global_position.y) < 2.6:
				joueur.subir(degats, global_position)
				if effets.has("immobilise"):
					joueur.immobiliser(float(effets["immobilise"]))
				if effets.has("saignement"):
					joueur.faire_saigner(effets["saignement"])
	else:
		for c in get_tree().get_nodes_in_group("cibles"):
			if not is_instance_valid(c) or not c is Node3D:
				continue
			var noeud := c as Node3D
			if noeud.global_position.distance_to(global_position) <= rayon + 0.6:
				noeud.call("subir", degats, global_position, self)
	Flux.secousse(0.35)
	queue_free()
