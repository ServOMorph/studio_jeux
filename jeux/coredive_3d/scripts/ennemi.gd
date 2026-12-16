class_name Ennemi
extends CharacterBody3D

signal vaincu(ennemi: Ennemi)

var id := ""
var config := {}
var pv := 1
var pv_max := 1
var degats := 1
var elite := false
var rayon := 0.6
var hauteur_cible := 0.7
var voile := false
var indice := -1
var eveille := false
var invoque := false
var biome := ""
var visuel: Node3D
var _barre: Sprite3D
var _temps := 0.0
var _recharge := 0.0
var _recharge_contact := 0.0
var _action := ""
var _temps_action := 0.0
var _direction_action := Vector3.ZERO
var _recul := Vector3.ZERO
var _flash := 0.0
var _bouclier_actif := 0.0
var _bouclier_recharge := 0.0
var _bouclier_visuel: MeshInstance3D
var _phase := 0.0
var _mort := false
var _origine := Vector3.ZERO

func preparer(type: String, est_elite: bool, multiplicateurs: Dictionary = {}) -> void:
	id = type
	config = Donnees.dico("ennemis").get(type, {})
	elite = est_elite
	pv_max = int(config.get("pv", 3))
	degats = int(config.get("degats", 1))
	if elite:
		pv_max = int(round(float(pv_max) * float(multiplicateurs.get("pv", 2.0))))
		degats = int(round(float(degats) * float(multiplicateurs.get("degats", 1.5))))
	pv = pv_max
	rayon = float(config.get("rayon", 0.6)) * float(config.get("echelle", 1.0)) * (1.2 if elite else 1.0)

func _ready() -> void:
	add_to_group("cibles")
	add_to_group("ennemis")
	collision_layer = Fabrique.COUCHE_ENNEMI
	collision_mask = Fabrique.COUCHE_MONDE
	var forme := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = maxf(0.35, rayon * 0.8)
	forme.shape = sphere
	forme.position.y = sphere.radius
	add_child(forme)
	var teinte := Color(1.5, 0.75, 0.75) if elite else Color.WHITE
	visuel = Fabrique.creature(config.get("visuel", []), bool(config.get("spectral", false)), teinte)
	var echelle := float(config.get("echelle", 1.0)) * (1.2 if elite else 1.0)
	visuel.scale = Vector3.ONE * echelle
	add_child(visuel)
	if elite:
		var l := Fabrique.lueur(Color("#ff4030"), 4.0, 1.0)
		l.position.y = 1.0
		add_child(l)
	if config.has("porteur"):
		var l := Fabrique.lueur(Color("#ffe08a"), 6.0, 1.4)
		l.position.y = 1.4
		add_child(l)
		var marque := Fabrique.etiquette("✦", Color("#ffe08a"), 96)
		marque.position.y = 3.0 * echelle
		add_child(marque)
	hauteur_cible = 0.7 * echelle
	if String(config.get("archetype", "sol")) == "volant":
		hauteur_cible = 0.0
	_barre = Sprite3D.new()
	_barre.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_barre.no_depth_test = true
	_barre.pixel_size = 0.02
	_barre.position.y = 2.6 * echelle if String(config.get("archetype", "sol")) != "volant" else 1.1
	_barre.visible = false
	add_child(_barre)
	_phase = randf() * TAU
	_recharge = randf_range(0.5, 1.5)
	_origine = global_position
	if config.has("bouclier"):
		_bouclier_recharge = float(config["bouclier"]["recharge"]) * 0.5
		_bouclier_visuel = Fabrique.piece("s", Vector3(0, 1.1, 0), Vector3.ONE * 3.0, Fabrique.materiau_shader(Fabrique.SHADER_SPECTRE, {"couleur": Color("#8fe8ff"), "force": 2.5}))
		_bouclier_visuel.visible = false
		add_child(_bouclier_visuel)

func _maj_barre() -> void:
	var image := Image.create(48, 6, false, Image.FORMAT_RGBA8)
	image.fill(Color(0, 0, 0, 0.75))
	var plein := int(round(46.0 * float(pv) / float(maxi(pv_max, 1))))
	if plein > 0:
		image.fill_rect(Rect2i(1, 1, plein, 4), Color("#ff5040") if not elite else Color("#ffb030"))
	_barre.texture = ImageTexture.create_from_image(image)
	_barre.visible = true

func _joueur() -> Joueur:
	for j in get_tree().get_nodes_in_group("joueur"):
		if j is Joueur and (j as Joueur).etat != "mort":
			return j
	return null

func _physics_process(delta: float) -> void:
	if _mort:
		return
	_temps += delta
	_recharge = maxf(0.0, _recharge - delta)
	_recharge_contact = maxf(0.0, _recharge_contact - delta)
	_flash = maxf(0.0, _flash - delta)
	var joueur := _joueur()
	var archetype := String(config.get("archetype", "sol"))
	if joueur == null:
		if archetype != "volant":
			velocity = Vector3(0, velocity.y - 30.0 * delta, 0)
			move_and_slide()
		return
	var vers := joueur.global_position - global_position
	var distance := vers.length()
	if not eveille and distance < float(config.get("detection", 10.0)) * joueur.run.detection_mult():
		eveille = true
		_maj_barre()
	_gerer_bouclier(delta)
	match archetype:
		"volant":
			_voler(joueur, vers, distance, delta)
		"enracine", "tourelle":
			_stationnaire(joueur, vers, distance, delta)
		"sauteur":
			_sauter(joueur, vers, distance, delta)
		"teleporteur":
			_teleporter(joueur, vers, distance, delta)
		_:
			_marcher(joueur, vers, distance, delta)
	_contact(joueur)
	_animer(delta, archetype)
	if global_position.y < -30.0:
		_mort = true
		vaincu.emit(self)
		queue_free()

func _orienter(vers: Vector3, delta: float) -> void:
	var plat := Vector3(vers.x, 0, vers.z)
	if plat.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, atan2(-plat.x, -plat.z), minf(1.0, 8.0 * delta))

func _sol_devant(direction: Vector3) -> bool:
	var espace := get_world_3d().direct_space_state
	var depart := global_position + direction * (rayon + 0.9) + Vector3(0, 0.6, 0)
	var requete := PhysicsRayQueryParameters3D.create(depart, depart + Vector3(0, -3.2, 0), Fabrique.COUCHE_MONDE)
	return not espace.intersect_ray(requete).is_empty()

func _appliquer_sol(direction: Vector3, vitesse: float, delta: float) -> void:
	var cible := direction * vitesse
	if direction != Vector3.ZERO and is_on_floor() and not _sol_devant(direction):
		cible = Vector3.ZERO
	velocity.x = move_toward(velocity.x, cible.x, 30.0 * delta)
	velocity.z = move_toward(velocity.z, cible.z, 30.0 * delta)
	velocity.y -= 30.0 * delta
	velocity += _recul
	_recul = _recul.move_toward(Vector3.ZERO, 50.0 * delta)
	move_and_slide()
	velocity -= _recul

func _marcher(joueur: Joueur, vers: Vector3, distance: float, delta: float) -> void:
	var plat := Vector3(vers.x, 0, vers.z)
	var direction := plat.normalized() if eveille and plat.length() > rayon + 0.5 else Vector3.ZERO
	var vitesse := float(config.get("vitesse", 2.0))
	if _action == "charge":
		_temps_action -= delta
		direction = _direction_action
		vitesse = float(config["charge"]["vitesse"])
		if _temps_action <= 0.0:
			_action = ""
	elif _action == "prepare":
		_temps_action -= delta
		direction = Vector3.ZERO
		_orienter(vers, delta * 2.0)
		if _temps_action <= 0.0:
			_action = "charge"
			_temps_action = float(config["charge"]["duree"])
			_direction_action = plat.normalized()
	elif eveille and config.has("charge") and _recharge <= 0.0 and distance < float(config["charge"]["distance"]) and absf(vers.y) < 2.0:
		_action = "prepare"
		_temps_action = 0.45
		_recharge = float(config["charge"]["recharge"])
		_flash = 0.45
	elif eveille and config.has("zone") and _recharge <= 0.0 and distance < float(config["zone"]["rayon"]):
		_poser_zone()
	if not eveille:
		direction = Vector3(cos(_temps * 0.5 + _phase), 0, sin(_temps * 0.5 + _phase)) * 0.4
		vitesse *= 0.5
		if _origine.distance_to(global_position) > 4.0:
			direction = (_origine - global_position).normalized()
			direction.y = 0.0
	_orienter(direction if direction != Vector3.ZERO else vers, delta)
	_appliquer_sol(direction, vitesse, delta)

func _voler(joueur: Joueur, vers: Vector3, distance: float, delta: float) -> void:
	var cible := joueur.centre() + Vector3(0, float(config.get("altitude", 2.0)) - 1.0, 0)
	var erratique := float(config.get("erratique", 0.0))
	if erratique > 0.0:
		cible += Vector3(sin(_temps * 2.3 + _phase), sin(_temps * 3.1 + _phase) * 0.6, cos(_temps * 1.9 + _phase)) * 2.2 * erratique
	var voulu := Vector3.ZERO
	if eveille:
		var distance_tir := float(config.get("distance_tir", 0.0))
		if distance_tir > 0.0:
			var plat := Vector3(vers.x, 0, vers.z)
			var ecart := plat.length() - distance_tir
			voulu = plat.normalized() * clampf(ecart, -1.0, 1.0) * float(config["vitesse"])
			voulu += Vector3(-plat.z, 0, plat.x).normalized() * sin(_temps * 0.7 + _phase) * 1.5
			voulu.y = clampf(cible.y - global_position.y, -1.0, 1.0) * 3.0
			_tirer(joueur)
		else:
			voulu = (cible - global_position).limit_length(1.0) * float(config["vitesse"])
			if distance < 2.2:
				voulu = (joueur.centre() - global_position).normalized() * float(config["vitesse"]) * 1.3
	else:
		voulu = Vector3(cos(_temps + _phase), sin(_temps * 1.7 + _phase) * 0.4, sin(_temps + _phase)) * 0.8
		if _origine.distance_to(global_position) > 5.0:
			voulu = (_origine - global_position).normalized() * 1.5
	velocity = velocity.move_toward(voulu, 14.0 * delta) + _recul
	_recul = _recul.move_toward(Vector3.ZERO, 40.0 * delta)
	move_and_slide()
	velocity -= _recul
	_orienter(vers, delta)

func _stationnaire(joueur: Joueur, vers: Vector3, distance: float, delta: float) -> void:
	velocity = Vector3(0, velocity.y - 30.0 * delta, 0)
	move_and_slide()
	if not eveille:
		return
	_orienter(vers, delta)
	if config.has("zone") and _recharge <= 0.0 and distance < float(config["zone"]["rayon"]) + 0.5:
		_poser_zone()
	elif config.has("tir"):
		_tirer(joueur)

func _sauter(joueur: Joueur, vers: Vector3, distance: float, delta: float) -> void:
	var plat := Vector3(vers.x, 0, vers.z)
	var s: Dictionary = config["saut"]
	if _action == "bond":
		velocity.y -= 30.0 * delta
		velocity += _recul
		_recul = _recul.move_toward(Vector3.ZERO, 50.0 * delta)
		move_and_slide()
		velocity -= _recul
		_temps_action += delta
		if is_on_floor() and _temps_action > 0.2:
			_action = ""
			velocity = Vector3.ZERO
		return
	if eveille and is_on_floor() and _recharge <= 0.0 and distance < float(s["distance"]):
		_action = "bond"
		_temps_action = 0.0
		_recharge = float(s["recharge"])
		var duree := 2.0 * float(s["hauteur"]) / 30.0
		velocity = plat / maxf(duree, 0.2)
		velocity = velocity.limit_length(float(s["vitesse"]))
		velocity.y = float(s["hauteur"])
		move_and_slide()
		return
	_marcher(joueur, vers, distance, delta)

func _teleporter(joueur: Joueur, vers: Vector3, distance: float, delta: float) -> void:
	var t: Dictionary = config["teleport"]
	if eveille and _recharge <= 0.0 and distance < float(config["detection"]):
		_recharge = float(t["recharge"])
		var angle := randf() * TAU
		var cible := joueur.global_position + Vector3(cos(angle), 0, sin(angle)) * float(t["distance"])
		var espace := get_world_3d().direct_space_state
		var requete := PhysicsRayQueryParameters3D.create(cible + Vector3(0, 3.0, 0), cible + Vector3(0, -4.0, 0), Fabrique.COUCHE_MONDE)
		var resultat := espace.intersect_ray(requete)
		if not resultat.is_empty():
			Fabrique.eclat(get_parent(), global_position + Vector3(0, 1, 0), Color("#b9a6ff"), 14, 4.0, 0.4)
			global_position = (resultat["position"] as Vector3) + Vector3(0, 0.1, 0)
			Fabrique.eclat(get_parent(), global_position + Vector3(0, 1, 0), Color("#e0d6ff"), 14, 4.0, 0.4)
			Son.jouer("portail", global_position, -8.0)
			_recharge_contact = 0.5
	_marcher(joueur, vers, distance, delta)

func _poser_zone() -> void:
	var z: Dictionary = config["zone"]
	_recharge = float(z["recharge"])
	var zone := ZoneDanger.new()
	zone.preparer(global_position, float(z["rayon"]), float(z["delai"]), degats, "joueur", Color("#ff5a3a"))
	get_parent().add_child(zone)
	_flash = float(z["delai"])

func _tirer(joueur: Joueur) -> void:
	if _recharge > 0.0 or not config.has("tir"):
		return
	var t: Dictionary = config["tir"]
	_recharge = float(t["recharge"])
	var origine := global_position + Vector3(0, hauteur_cible + 0.5, 0)
	var espace := get_world_3d().direct_space_state
	var requete := PhysicsRayQueryParameters3D.create(origine, joueur.centre(), Fabrique.COUCHE_MONDE)
	if not espace.intersect_ray(requete).is_empty():
		_recharge = 0.4
		return
	var p := Projectile.new()
	p.preparer("ennemi", origine, joueur.centre() - origine, float(t["vitesse"]), int(round(float(t["degats"]) * (1.5 if elite else 1.0))), 40.0, Donnees.couleur(t.get("couleur", "#ffffff")))
	get_parent().add_child(p)
	Son.jouer("tir_ennemi", global_position, -4.0)

func _gerer_bouclier(delta: float) -> void:
	if not config.has("bouclier") or not eveille:
		return
	var b: Dictionary = config["bouclier"]
	if _bouclier_actif > 0.0:
		_bouclier_actif -= delta
		if _bouclier_actif <= 0.0:
			_bouclier_visuel.visible = false
			_bouclier_recharge = float(b["recharge"])
	else:
		_bouclier_recharge -= delta
		if _bouclier_recharge <= 0.0:
			_bouclier_actif = float(b["duree"])
			_bouclier_visuel.visible = true

func _contact(joueur: Joueur) -> void:
	if _recharge_contact > 0.0:
		return
	var ecart := joueur.global_position - global_position
	var plat := Vector2(ecart.x, ecart.z).length()
	var hauteur := joueur.centre().y - (global_position.y + hauteur_cible)
	if plat < rayon + 0.55 and absf(hauteur) < 1.5 + rayon * 0.5:
		var avant := joueur.run.pv
		joueur.subir(degats, global_position)
		_recharge_contact = 0.6
		if config.has("repousse"):
			joueur.repousser(global_position, float(config["repousse"]))
		if config.has("drain") and joueur.run.pv < avant:
			pv = mini(pv_max, pv + int(config["drain"]))
			_maj_barre()

func _animer(delta: float, archetype: String) -> void:
	var rebond := sin(_temps * 6.0 + _phase) * 0.05
	if archetype == "volant":
		visuel.position.y = sin(_temps * 3.0 + _phase) * 0.18
		visuel.rotation.z = sin(_temps * 9.0 + _phase) * 0.12
	elif archetype == "sol" or archetype == "sauteur":
		var allure := Vector2(velocity.x, velocity.z).length()
		visuel.position.y = absf(sin(_temps * 8.0 + _phase)) * 0.12 * clampf(allure, 0.0, 1.5)
		visuel.rotation.z = sin(_temps * 8.0 + _phase) * 0.06 * clampf(allure, 0.0, 1.5)
	else:
		visuel.rotation.y += delta * 0.4
		visuel.position.y = rebond
	var facteur := 1.0 + (0.25 * sin(_temps * 40.0) if _flash > 0.0 else 0.0)
	var base := float(config.get("echelle", 1.0)) * (1.2 if elite else 1.0)
	visuel.scale = Vector3.ONE * base * facteur

func subir(valeur: int, origine: Vector3, _source: Variant = null) -> void:
	if _mort:
		return
	eveille = true
	if _bouclier_actif > 0.0:
		Fabrique.eclat(get_parent(), global_position + Vector3(0, 1, 0), Color("#8fe8ff"), 6, 3.0, 0.3)
		return
	pv -= valeur
	_flash = 0.15
	var sens := global_position - origine
	sens.y = 0.0
	if sens.length() > 0.05 and String(config.get("archetype", "sol")) in ["sol", "volant", "sauteur", "teleporteur"]:
		_recul = sens.normalized() * (5.0 / maxf(rayon, 0.5))
	Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible + 0.3, 0), Color("#ffd0a0"), 8, 4.0, 0.3)
	_maj_barre()
	if pv <= 0:
		_mourir()

func _mourir() -> void:
	_mort = true
	var run: EtatRun = Flux.run
	var butin: Dictionary = config.get("butin", {})
	var gagne: Array[String] = []
	for materiau in butin:
		if randf() < float(butin[materiau]) * (1.5 if elite else 1.0):
			run.ajouter_materiau(String(materiau), 1)
			gagne.append(String(materiau))
	if elite and not invoque:
		run.elites += 1
	var recette := ""
	if config.has("porteur"):
		recette = Flux.meta.decouvrir_par_source("Porteur (%s)" % String(config["porteur"]), Flux.alea)
		if recette == "" and biome != "":
			recette = Flux.meta.decouvrir_par_source(String(Donnees.biome(biome).get("decouvertes", "")), Flux.alea)
	Son.jouer("ennemi_mort", global_position)
	Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible + 0.3, 0), Color("#fff0c0"), 22, 6.0, 0.6)
	Flux.emettre("ennemi_mort", {"type": id, "elite": elite, "butin": gagne, "recette": recette, "porteur": config.has("porteur")})
	vaincu.emit(self)
	queue_free()
