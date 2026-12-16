class_name ControleClavier
extends Node3D

const SENSIBILITE := 0.0028

var yaw := 0.0
var tangage := -0.25
var bras: SpringArm3D
var camera: Camera3D
var _avant := {}

func _ready() -> void:
	top_level = true
	bras = SpringArm3D.new()
	bras.spring_length = 4.4
	bras.margin = 0.2
	add_child(bras)
	camera = Camera3D.new()
	camera.fov = 70.0
	camera.position = Vector3(0.6, 0.0, 0.0)
	bras.add_child(camera)
	camera.current = true

func capturer(actif: bool) -> void:
	if DisplayServer.get_name() == "headless":
		return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if actif else Input.MOUSE_MODE_VISIBLE

func _unhandled_input(evenement: InputEvent) -> void:
	if evenement is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= evenement.relative.x * SENSIBILITE
		tangage = clampf(tangage - evenement.relative.y * SENSIBILITE, -1.2, 0.6)
	elif evenement is InputEventKey and evenement.pressed and evenement.physical_keycode == KEY_ESCAPE:
		capturer(Input.mouse_mode != Input.MOUSE_MODE_CAPTURED)
	elif evenement is InputEventMouseButton and evenement.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		capturer(true)

func _front(nom: String, valeur: bool) -> bool:
	var avant: bool = _avant.get(nom, false)
	_avant[nom] = valeur
	return valeur and not avant

func lire(joueur: Joueur, delta: float) -> Dictionary:
	global_position = joueur.global_position + Vector3(0.0, 1.55, 0.0)
	rotation = Vector3(tangage, yaw, 0.0)
	bras.spring_length = lerpf(bras.spring_length, 2.6 if joueur.arc_bande else 4.4, minf(1.0, 8.0 * delta))
	var capture := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or DisplayServer.get_name() == "headless"
	var x := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
	var z := float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))
	var direction := Vector3(x, 0.0, z).rotated(Vector3.UP, yaw)
	var origine := joueur.global_position + Vector3(0.0, 1.4, 0.0)
	var point := camera.global_position - camera.global_basis.z * 60.0
	return {
		"dir": direction,
		"course": Input.is_physical_key_pressed(KEY_SHIFT),
		"saut": _front("saut", Input.is_physical_key_pressed(KEY_SPACE)),
		"poing": _front("poing", capture and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)),
		"arc_maintenu": capture and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT),
		"parade": Input.is_physical_key_pressed(KEY_CTRL) or Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE),
		"esquive": _front("esquive", Input.is_physical_key_pressed(KEY_Q)),
		"ulti": _front("ulti", Input.is_physical_key_pressed(KEY_E)),
		"yaw": yaw,
		"visee": (point - origine).normalized(),
	}
