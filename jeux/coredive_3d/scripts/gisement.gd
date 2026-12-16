class_name Gisement
extends StaticBody3D

signal epuise(gisement: Gisement)

var materiau := ""
var pv := 2
var niveau := 1
var rayon := 0.8
var hauteur_cible := 0.5
var indice := -1
var _visuel: Node3D
var _secousse := 0.0

func preparer(id_materiau: String, graine: int) -> void:
	materiau = id_materiau
	var m: Dictionary = Donnees.dico("materiaux").get(materiau, {})
	var g: Dictionary = m.get("gisement", {})
	pv = int(g.get("pv", 2))
	niveau = int(m.get("niveau", 1))
	var alea := RandomNumberGenerator.new()
	alea.seed = graine
	_visuel = Fabrique.gisement(String(g.get("forme", "roche")), Donnees.couleur(g.get("couleur", "#888888")), alea)
	_visuel.rotation.y = alea.randf() * TAU

func _ready() -> void:
	add_to_group("cibles")
	add_to_group("gisements")
	collision_layer = Fabrique.COUCHE_MONDE
	collision_mask = 0
	var forme := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.6
	forme.shape = sphere
	forme.position.y = 0.45
	add_child(forme)
	add_child(_visuel)

func _process(delta: float) -> void:
	if _secousse > 0.0:
		_secousse -= delta
		_visuel.position = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 0.05 if _secousse > 0.0 else Vector3.ZERO

func subir(_valeur: int, _origine: Vector3, source: Variant = null) -> void:
	if source is Projectile or source is ZoneDanger:
		return
	var run: EtatRun = Flux.run
	if run.niveau_pioche() < niveau:
		Son.jouer("menu_refus", global_position, -6.0)
		Flux.message("Pioche trop faible pour : %s (niveau %d requis)" % [Donnees.nom_objet(materiau), niveau])
		Flux.emettre("minage_refuse", {"materiau": materiau})
		return
	pv -= 1
	_secousse = 0.15
	Son.jouer("minage", global_position)
	Fabrique.eclat(get_parent(), global_position + Vector3(0, 0.6, 0), Donnees.couleur(Donnees.dico("materiaux")[materiau].get("gisement", {}).get("couleur", "#aaaaaa")), 8, 4.0, 0.4)
	if pv <= 0:
		run.ajouter_materiau(materiau, 1)
		Son.jouer("minerai_casse", global_position)
		Flux.emettre("minage", {"materiau": materiau})
		Flux.message("+1 %s" % Donnees.nom_objet(materiau))
		epuise.emit(self)
		queue_free()
