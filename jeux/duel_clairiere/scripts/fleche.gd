class_name Fleche
extends Node3D

var vitesse := Vector3.ZERO
var degats := 0.0
var tireur := 0
var genre := "fleche"
var reelle := false
var arene: Node
var _age := 0.0
var _plantee := false

func _ready() -> void:
	var tige := MeshInstance3D.new()
	var boite := BoxMesh.new()
	boite.size = Vector3(0.04, 0.04, 0.9)
	var matiere := StandardMaterial3D.new()
	matiere.albedo_color = Color(0.85, 0.75, 0.5)
	matiere.emission_enabled = true
	matiere.emission = Color(0.9, 0.7, 0.3)
	matiere.emission_energy_multiplier = 0.6
	boite.material = matiere
	tige.mesh = boite
	add_child(tige)
	_orienter()

func _orienter() -> void:
	if vitesse.length() > 0.1 and absf(vitesse.normalized().dot(Vector3.UP)) < 0.99:
		look_at(global_position + vitesse.normalized(), Vector3.UP)

func _physics_process(delta: float) -> void:
	_age += delta
	if _age > Regles.FLECHE_DUREE + (3.0 if _plantee else 0.0):
		queue_free()
		return
	if _plantee:
		return
	var depart := global_position
	vitesse.y -= Regles.FLECHE_GRAVITE * delta
	var arrivee := depart + vitesse * delta
	if arrivee.y <= 0.02:
		arrivee.y = 0.02
		_plantee = true
	if arene != null:
		var obstacle: int = arene.call("arbre_sur_segment", depart, arrivee)
		if obstacle >= 0:
			_plantee = true
		if reelle and not _plantee:
			if arene.call("fleche_touche_joueur", self, depart, arrivee):
				queue_free()
				return
			if arene.call("fleche_touche_lapin", self, depart, arrivee):
				queue_free()
				return
	global_position = arrivee
	_orienter()
