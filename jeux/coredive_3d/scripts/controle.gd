class_name Controle
extends Node3D

const SENSIBILITE := 0.0028
const SENSIBILITE_MANETTE := 2.6
const DISTANCE_MIN := 1.5
const DISTANCE_MAX := 8.0
const PAS_ZOOM := 0.5
const VITESSE_ZOOM := 10.0
const HAUTEUR_PIVOT := 1.6

var yaw := 0.0
var tangage := -0.3
var bras: SpringArm3D
var camera: Camera3D
var distance := 4.0
var _avant := {}
var _secousse := 0.0

func _ready() -> void:
	top_level = true
	bras = SpringArm3D.new()
	bras.spring_length = distance
	bras.margin = 0.25
	bras.collision_mask = Fabrique.COUCHE_MONDE
	add_child(bras)
	camera = Camera3D.new()
	camera.fov = 65.0
	camera.far = 400.0
	bras.add_child(camera)
	camera.current = true
	capturer(true)

func capturer(actif: bool) -> void:
	if DisplayServer.get_name() == "headless" or Flux.options.has("robot"):
		return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if actif else Input.MOUSE_MODE_VISIBLE

func secouer(force: float) -> void:
	_secousse = maxf(_secousse, force)

func _unhandled_input(evenement: InputEvent) -> void:
	if Flux.menu_ouvert:
		return
	if evenement is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= evenement.relative.x * SENSIBILITE
		tangage = clampf(tangage - evenement.relative.y * SENSIBILITE, -1.25, 0.7)
	elif evenement is InputEventMouseButton and evenement.pressed and evenement.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		zoomer(-PAS_ZOOM if evenement.button_index == MOUSE_BUTTON_WHEEL_UP else PAS_ZOOM)
	elif evenement is InputEventMouseButton and evenement.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		capturer(true)

func zoomer(pas: float) -> void:
	distance = clampf(distance + pas, DISTANCE_MIN, DISTANCE_MAX)

func _front(nom: String, valeur: bool) -> bool:
	var avant: bool = _avant.get(nom, false)
	_avant[nom] = valeur
	return valeur and not avant

func _axe(manette: int, axe: JoyAxis) -> float:
	var v := Input.get_joy_axis(manette, axe)
	return v if absf(v) > 0.2 else 0.0

func lire(joueur: Joueur, delta: float) -> Dictionary:
	var manette := 0
	var droite_x := _axe(manette, JOY_AXIS_RIGHT_X)
	var droite_y := _axe(manette, JOY_AXIS_RIGHT_Y)
	yaw -= droite_x * SENSIBILITE_MANETTE * delta
	tangage = clampf(tangage - droite_y * SENSIBILITE_MANETTE * 0.7 * delta, -1.25, 0.7)
	_secousse = maxf(0.0, _secousse - delta * 1.6)
	var tremblement := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _secousse * 0.25
	bras.spring_length = move_toward(bras.spring_length, distance, VITESSE_ZOOM * delta)
	global_position = joueur.global_position + Vector3(0, HAUTEUR_PIVOT, 0) + tremblement
	rotation = Vector3(tangage, yaw, 0.0)
	var capture := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	var x := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)) + _axe(manette, JOY_AXIS_LEFT_X)
	var z := float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)) + _axe(manette, JOY_AXIS_LEFT_Y)
	var direction := Vector3(x, 0.0, z).limit_length(1.0).rotated(Vector3.UP, yaw)
	var origine := joueur.centre()
	var point := camera.global_position - camera.global_basis.z * 60.0
	var saut := Input.is_physical_key_pressed(KEY_SPACE) or Input.is_joy_button_pressed(manette, JOY_BUTTON_A)
	return {
		"dir": direction,
		"course": Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(manette, JOY_BUTTON_LEFT_STICK) or Input.get_joy_axis(manette, JOY_AXIS_TRIGGER_RIGHT) > 0.5,
		"saut": _front("saut", saut),
		"saut_maintenu": saut,
		"attaque": (capture and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)) or Input.is_joy_button_pressed(manette, JOY_BUTTON_RIGHT_SHOULDER) or Input.is_joy_button_pressed(manette, JOY_BUTTON_X),
		"grappin": _front("grappin", (capture and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)) or Input.is_physical_key_pressed(KEY_F) or Input.get_joy_axis(manette, JOY_AXIS_TRIGGER_LEFT) > 0.5),
		"interagir": _front("interagir", Input.is_physical_key_pressed(KEY_E) or Input.is_joy_button_pressed(manette, JOY_BUTTON_Y)),
		"consommable": _front("consommable", Input.is_physical_key_pressed(KEY_R) or Input.is_joy_button_pressed(manette, JOY_BUTTON_LEFT_SHOULDER)),
		"yaw": yaw,
		"visee": (point - origine).normalized(),
		"origine_visee": camera.global_position,
	}
