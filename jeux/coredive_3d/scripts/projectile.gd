class_name Projectile
extends Node3D

var camp := "ennemi"
var direction := Vector3.FORWARD
var vitesse := 12.0
var degats := 1
var portee := 30.0
var couleur := Color.WHITE
var run: EtatRun
var effets := {}
var _parcouru := 0.0
var _depart := Vector3.ZERO

func preparer(camp_tireur: String, origine: Vector3, sens: Vector3, vitesse_tir: float, degats_tir: int, portee_tir: float, teinte: Color) -> void:
	camp = camp_tireur
	_depart = origine
	direction = sens.normalized()
	vitesse = vitesse_tir
	degats = degats_tir
	portee = portee_tir
	couleur = teinte

func _ready() -> void:
	global_position = _depart
	var taille := 0.22 if camp == "joueur" else 0.34
	add_child(Fabrique.piece("s", Vector3.ZERO, Vector3.ONE * taille, Fabrique.materiau(couleur, 0.3, 4.0)))
	if camp == "joueur":
		var rayon_visuel := Fabrique.piece("b", Vector3(0, 0, 0.35), Vector3(0.05, 0.05, 0.8), Fabrique.materiau(couleur, 0.3, 2.0))
		add_child(rayon_visuel)
		look_at(global_position + direction, Vector3.UP if absf(direction.y) < 0.98 else Vector3.RIGHT)
	else:
		add_child(Fabrique.lueur(couleur, 4.0, 0.8))

func _physics_process(delta: float) -> void:
	var pas := direction * vitesse * delta
	var espace := get_world_3d().direct_space_state
	var requete := PhysicsRayQueryParameters3D.create(global_position, global_position + pas, Fabrique.COUCHE_MONDE)
	if not espace.intersect_ray(requete).is_empty():
		_finir()
		return
	global_position += pas
	_parcouru += pas.length()
	if _parcouru > portee:
		queue_free()
		return
	if camp == "joueur":
		for cible in get_tree().get_nodes_in_group("cibles"):
			if not is_instance_valid(cible) or not cible is Node3D:
				continue
			var noeud := cible as Node3D
			var rayon := float(noeud.get("rayon")) if noeud.get("rayon") != null else 0.5
			var hauteur := float(noeud.get("hauteur_cible")) if noeud.get("hauteur_cible") != null else 0.8
			if (noeud.global_position + Vector3(0, hauteur, 0)).distance_to(global_position) < rayon + 0.55:
				var valeur := degats
				if run != null and noeud.get("voile") != null and bool(noeud.get("voile")):
					valeur = run.degats(true)
				noeud.call("subir", valeur, global_position - direction, self)
				Son.jouer("impact", global_position)
				_finir()
				return
	else:
		for j in get_tree().get_nodes_in_group("joueur"):
			var joueur := j as Joueur
			if joueur != null and joueur.centre().distance_to(global_position) < 0.75:
				joueur.subir(degats, global_position - direction)
				if effets.has("saignement"):
					joueur.faire_saigner(effets["saignement"])
				_finir()
				return

func _finir() -> void:
	Fabrique.eclat(get_parent(), global_position, couleur, 8, 3.0, 0.35)
	queue_free()
