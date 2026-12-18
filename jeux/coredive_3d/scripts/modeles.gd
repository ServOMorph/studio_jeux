class_name Modeles
extends RefCounted

const ARCHE := "res://assets/modeles/arch_gate.glb"
const ETABLI := "res://assets/modeles/etabli.glb"
const HAUTEUR_ARCHE := 4.0
const OUVERTURE := Vector2(3.3, 3.7)
const GRILLES := ["arch_gate_left", "arch_gate_right"]

static func _instance(chemin: String) -> Node3D:
	if not ResourceLoader.exists(chemin):
		return null
	var scene := load(chemin) as PackedScene
	if scene == null:
		return null
	return scene.instantiate() as Node3D

static func portail(couleur: Color, hauteur: float = 3.4, discret: bool = false) -> Node3D:
	var arche := _instance(ARCHE)
	if arche == null:
		return Fabrique.portail(couleur, hauteur, discret)
	var echelle := hauteur / HAUTEUR_ARCHE
	for nom: String in GRILLES:
		var grille := arche.find_child(nom, true, false)
		if grille != null:
			grille.get_parent().remove_child(grille)
			grille.free()
	arche.scale = Vector3.ONE * echelle
	var racine := Node3D.new()
	racine.add_child(arche)
	var disque := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = OUVERTURE * echelle
	disque.mesh = quad
	disque.position = Vector3(0, OUVERTURE.y * 0.5 * echelle, 0)
	disque.material_override = Fabrique.materiau_shader(Fabrique.SHADER_PORTAIL, {"couleur": couleur, "intensite": 0.5 if discret else 2.2})
	racine.add_child(disque)
	if not discret:
		var l := Fabrique.lueur(couleur, 9.0, 1.6)
		l.position = Vector3(0, hauteur * 0.5, 0.6)
		racine.add_child(l)
	return racine

static func etabli(couleur: Color) -> Node3D:
	var modele := _instance(ETABLI)
	if modele == null:
		return null
	var cristal := Fabrique.materiau(couleur, 0.2, 3.0)
	for noeud: Node in modele.find_children("Cristal*", "MeshInstance3D", true, false):
		(noeud as MeshInstance3D).material_override = cristal
	var l := Fabrique.lueur(couleur, 7.0, 1.4)
	l.position.y = 1.8
	modele.add_child(l)
	return modele
