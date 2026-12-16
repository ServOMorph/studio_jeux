class_name Boss
extends CharacterBody3D

signal vaincu(boss: Boss)

var id := ""
var config := {}
var nom := ""
var pv := 1
var pv_max := 1
var rayon := 1.2
var hauteur_cible := 1.5
var voile := false
var multiplicateur := 1.0
var limites := Vector3(18, 0, 18)
var centre_arene := Vector3.ZERO
var invocateur: Callable
var skin: SkinMixamo
var visuel: Node3D
var _attaques: Array = []
var _indice := 0
var _etat := "entree"
var _temps := 0.0
var _etapes: Array = []
var _etape := {}
var _etape_temps := 0.0
var _recul_contact := 0.0
var _degats_contact := 1
var _charge := false
var _direction := Vector3.FORWARD
var _phase2 := false
var _rage := false
var _vitesse_mult := 1.0
var _pause_mult := 1.0
var _mort := false
var _flash := 0.0
var _anim := "idle"
var _relance := false
var _sbires: Array = []
var _horloge := 0.0
var _foret: Node3D

func preparer(identifiant: String, configuration: Dictionary, escalade: float = 1.0) -> void:
	id = identifiant
	config = configuration.duplicate(true)
	multiplicateur = escalade
	nom = String(config.get("nom", identifiant))
	pv_max = int(round(float(config.get("pv", 50)) * multiplicateur))
	pv = pv_max
	rayon = float(config.get("rayon", 1.2))
	voile = bool(config.get("voile", false))
	_degats_contact = _degats(int(config.get("contact", 2)))
	_attaques = (config.get("attaques", []) as Array).duplicate(true)

func _degats(base: int) -> int:
	return maxi(1, int(round(float(base) * multiplicateur * float(config.get("degats_mult", 1.0)))))

func _ready() -> void:
	add_to_group("cibles")
	add_to_group("boss")
	collision_layer = Fabrique.COUCHE_ENNEMI
	collision_mask = Fabrique.COUCHE_MONDE
	var taille := float(config.get("taille", 3.0))
	var forme := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = rayon * 0.8
	capsule.height = maxf(taille, rayon * 1.7)
	forme.shape = capsule
	forme.position.y = capsule.height * 0.5
	add_child(forme)
	hauteur_cible = taille * 0.5
	var teinte := Donnees.couleur(config.get("teinte", "#ffffff"))
	var spectral := bool(config.get("spectral", false))
	if config.has("modele"):
		skin = SkinMixamo.new()
		add_child(skin)
		if skin.construire(String(config["modele"]), taille):
			Fabrique.teinter(skin, teinte, spectral)
			visuel = skin
		else:
			skin.queue_free()
			skin = null
	if visuel == null:
		visuel = _forme(String(config.get("forme", "bloc")), taille, teinte)
		add_child(visuel)
	var l := Fabrique.lueur(teinte, taille * 3.0, 1.6)
	l.position.y = taille * 0.6
	add_child(l)
	if bool(config.get("vol", 0.0)):
		global_position.y += float(config["vol"])
	_temps = 1.4
	Son.jouer("boss_rugit", global_position)
	Flux.boss_actif = self
	Flux.emettre("boss_debut", {"id": id, "nom": nom, "pv": pv_max})

func _forme(genre: String, taille: float, teinte: Color) -> Node3D:
	var racine := Node3D.new()
	if genre == "foreur":
		var acier := Fabrique.materiau_roche(Color("#6a5a48"), Color("#2e2620"), 0.6)
		var sombre := Fabrique.materiau(Color("#1e1c1c"), 0.6, 0.0, 0.7)
		racine.add_child(Fabrique.piece("b", Vector3(0, taille * 0.45, 0.3), Vector3(taille * 0.9, taille * 0.6, taille * 1.2), acier))
		racine.add_child(Fabrique.piece("b", Vector3(0, taille * 0.85, 0.6), Vector3(taille * 0.5, taille * 0.3, taille * 0.5), acier))
		for cote: float in [-1.0, 1.0]:
			racine.add_child(Fabrique.piece("b", Vector3(cote * taille * 0.52, taille * 0.16, 0.3), Vector3(taille * 0.22, taille * 0.32, taille * 1.35), sombre))
			racine.add_child(Fabrique.piece("s", Vector3(cote * taille * 0.2, taille * 0.86, 0.33), Vector3.ONE * 0.26, Fabrique.materiau(teinte, 0.3, 5.0)))
		_foret = Node3D.new()
		_foret.position = Vector3(0, taille * 0.42, -taille * 0.62)
		_foret.add_child(Fabrique.piece("k", Vector3(0, 0, -taille * 0.3), Vector3(taille * 0.6, taille * 0.9, taille * 0.6), Fabrique.materiau(Color("#b9bcc6"), 0.3, 0.0, 0.9), Vector3(-90, 0, 0)))
		for i in 4:
			_foret.add_child(Fabrique.piece("b", Vector3(0, 0, -taille * (0.1 + 0.12 * float(i))), Vector3(taille * (0.62 - 0.13 * float(i)), 0.08, 0.08), Fabrique.materiau(teinte, 0.4, 2.0), Vector3(0, 0, 45.0 * float(i))))
		racine.add_child(_foret)
		racine.add_child(Fabrique.piece("c", Vector3(taille * 0.25, taille * 1.1, 0.8), Vector3(0.3, taille * 0.5, 0.3), sombre))
	elif genre == "orage":
		var nuage := Fabrique.materiau(Color("#2a3348"), 1.0, 0.0)
		for i in 7:
			var angle := TAU * float(i) / 7.0
			racine.add_child(Fabrique.piece("s", Vector3(cos(angle) * taille * 0.42, taille * 0.5 + sin(angle * 2.0) * 0.3, sin(angle) * taille * 0.42), Vector3.ONE * taille * 0.55, nuage))
		racine.add_child(Fabrique.piece("s", Vector3(0, taille * 0.55, 0), Vector3.ONE * taille * 0.7, nuage))
		racine.add_child(Fabrique.piece("p", Vector3(0, taille * 0.5, 0), Vector3(taille * 0.28, taille * 0.8, taille * 0.28), Fabrique.materiau(teinte, 0.1, 6.0)))
		for i in 3:
			var angle := TAU * float(i) / 3.0
			racine.add_child(Fabrique.piece("p", Vector3(cos(angle) * taille * 0.7, taille * 0.2, sin(angle) * taille * 0.7), Vector3(0.3, 0.9, 0.3), Fabrique.materiau(teinte, 0.1, 4.0), Vector3(20, 0, 20)))
	else:
		racine.add_child(Fabrique.piece("b", Vector3(0, taille * 0.5, 0), Vector3(taille * 0.6, taille, taille * 0.6), Fabrique.materiau(teinte, 0.6, 0.6)))
	return racine

func _joueur() -> Joueur:
	for j in get_tree().get_nodes_in_group("joueur"):
		if j is Joueur and (j as Joueur).etat != "mort":
			return j
	return null

func _jouer(nom_anim: String, relancer: bool = false, vitesse: float = 1.0) -> void:
	if skin != null:
		skin.jouer(nom_anim, relancer, vitesse)

func _physics_process(delta: float) -> void:
	if _mort:
		return
	_horloge += delta
	_flash = maxf(0.0, _flash - delta)
	_recul_contact = maxf(0.0, _recul_contact - delta)
	if _foret != null:
		_foret.rotate_z(delta * (18.0 if _charge else 5.0))
	if visuel != null and skin == null:
		visuel.position.y = sin(_horloge * 2.0) * 0.12
	var joueur := _joueur()
	if joueur == null:
		velocity = Vector3.ZERO
		_jouer("idle")
		return
	var vers := joueur.global_position - global_position
	var plat := Vector3(vers.x, 0, vers.z)
	_verifier_phases()
	match _etat:
		"entree":
			_temps -= delta
			_jouer("rugir")
			_orienter(plat, delta)
			_deplacer(Vector3.ZERO, delta)
			if _temps <= 0.0:
				_etat = "repos"
				_temps = float(config.get("pause", 1.0))
		"repos":
			_temps -= delta
			_orienter(plat, delta)
			var direction := plat.normalized() if plat.length() > rayon + 2.2 else Vector3.ZERO
			_deplacer(direction * float(config.get("vitesse", 3.0)) * _vitesse_mult, delta)
			_jouer("marche" if direction != Vector3.ZERO else "idle")
			if _temps <= 0.0:
				_lancer_attaque(joueur)
		"attaque":
			_executer(joueur, delta)
	_contact(joueur)
	_sbires = _sbires.filter(func(s: Variant) -> bool: return is_instance_valid(s))

func _orienter(plat: Vector3, delta: float) -> void:
	if plat.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, atan2(-plat.x, -plat.z), minf(1.0, 6.0 * delta))

func _deplacer(vitesse: Vector3, delta: float) -> void:
	if config.has("vol"):
		var cible_y := centre_arene.y + float(config["vol"]) + sin(_horloge * 1.3) * 0.6
		velocity = Vector3(vitesse.x, (cible_y - global_position.y) * 2.0, vitesse.z)
	else:
		velocity.x = move_toward(velocity.x, vitesse.x, 40.0 * delta)
		velocity.z = move_toward(velocity.z, vitesse.z, 40.0 * delta)
		velocity.y -= 30.0 * delta
	move_and_slide()
	var local := global_position - centre_arene
	local.x = clampf(local.x, -limites.x, limites.x)
	local.z = clampf(local.z, -limites.z, limites.z)
	global_position = centre_arene + local
	if global_position.y < centre_arene.y - 6.0:
		global_position = centre_arene + Vector3(0, 1.0, 0)

func _verifier_phases() -> void:
	var ratio := float(pv) / float(maxi(pv_max, 1))
	if config.has("rage") and not _rage and ratio <= float(config["rage"]["seuil"]):
		_rage = true
		_vitesse_mult *= float(config["rage"].get("vitesse_mult", 1.4))
		_pause_mult *= float(config["rage"].get("pause_mult", 0.7))
		Son.jouer("boss_rugit", global_position)
		Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Color("#ff4020"), 40, 9.0, 0.8)
		Flux.emettre("boss_phase", {"id": id, "phase": "rage"})
	if config.has("phase2") and not _phase2 and ratio <= float(config["phase2"]["seuil"]):
		_phase2 = true
		_attaques.append((config["phase2"]["attaque"] as Dictionary).duplicate(true))
		_indice = _attaques.size() - 1
		Son.jouer("boss_rugit", global_position)
		Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Color("#ffb040"), 40, 9.0, 0.8)
		Flux.emettre("boss_phase", {"id": id, "phase": "phase2"})

func _etape_ajouter(duree: float, debut: Callable = Callable(), boucle: Callable = Callable()) -> void:
	_etapes.append({"t": duree, "debut": debut, "boucle": boucle})

func _lancer_attaque(joueur: Joueur) -> void:
	if _attaques.is_empty():
		_etat = "repos"
		_temps = 1.0
		return
	var a: Dictionary = _attaques[_indice % _attaques.size()]
	_indice += 1
	_etapes.clear()
	_etape = {}
	_etat = "attaque"
	var anim := String(a.get("anim", "rugir"))
	match String(a.get("type", "")):
		"charge":
			_etape_ajouter(0.55, func() -> void:
				_flash = 0.55
				_jouer("rugir", true, 1.6)
				Son.jouer("boss_rugit", global_position, -6.0))
			_etape_ajouter(float(a["duree"]), _charge_debut.bind(a, anim), _charge_boucle.bind(a))
			_etape_ajouter(0.35, func() -> void:
				_charge = false
				_degats_contact = _degats(int(config.get("contact", 2)))
				_jouer("idle"))
		"salve":
			_etape_ajouter(0.45, func() -> void:
				_flash = 0.45
				_jouer(anim, true, 1.4))
			_etape_ajouter(0.5, func() -> void: _tirer_salve(a))
		"frappe":
			_etape_ajouter(float(a["delai"]) + 0.35, func() -> void:
				_jouer(anim, true, 1.0)
				var position_zone := global_position
				var cible := _joueur()
				if bool(a.get("a_distance", false)) and cible != null:
					position_zone = cible.global_position
				_zone(position_zone, float(a["rayon"]), float(a["delai"]), int(a["degats"]), {}))
		"racines":
			_etape_ajouter(float(a["delai"]) + 0.3, func() -> void:
				_jouer(anim, true, 1.0)
				var cible := _joueur()
				if cible != null:
					_zone(cible.global_position, float(a["rayon"]), float(a["delai"]), int(a["degats"]), {"immobilise": float(a.get("immobilise", 1.0))}, Color("#5ad64a")))
		"mines":
			_etape_ajouter(0.9, func() -> void:
				_jouer(anim, true, 1.0)
				var cible := _joueur()
				for i in int(a["nombre"]):
					var base := global_position
					if cible != null:
						base = cible.global_position
						if i > 0:
							var angle := randf() * TAU
							base += Vector3(cos(angle), 0, sin(angle)) * randf_range(2.5, 7.0)
					_zone(base, float(a["rayon"]), float(a["delai"]) + 0.25 * float(i), int(a["degats"]), {}, Color("#ffb03a")))
		"eclairs":
			for i in int(a["nombre"]):
				_etape_ajouter(float(a["intervalle"]), func() -> void:
					_jouer(anim, i == 0, 1.2)
					var cible := _joueur()
					if cible != null:
						var avance := Vector3(cible.velocity.x, 0, cible.velocity.z) * 0.35
						_zone(cible.global_position + avance, float(a["rayon"]), float(a["delai"]), int(a["degats"]), {}, Color("#8fe0ff")))
			_etape_ajouter(float(a["delai"]) * 0.6)
		"teleport":
			_etape_ajouter(0.3, func() -> void:
				Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Donnees.couleur(config.get("teinte", "#ffffff")), 24, 7.0, 0.5))
			_etape_ajouter(0.45, func() -> void:
				var cible := _joueur()
				var angle := randf() * TAU
				var base := cible.global_position if cible != null else centre_arene
				var p := base + Vector3(cos(angle), 0, sin(angle)) * float(a["distance"]) - centre_arene
				p.x = clampf(p.x, -limites.x, limites.x)
				p.z = clampf(p.z, -limites.z, limites.z)
				global_position = Vector3(centre_arene.x + p.x, global_position.y, centre_arene.z + p.z)
				Son.jouer("portail", global_position)
				Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Donnees.couleur(config.get("teinte", "#ffffff")), 24, 7.0, 0.5))
		"invocation":
			_etape_ajouter(1.0, func() -> void:
				_jouer(anim, true, 1.0)
				Son.jouer("boss_rugit", global_position, -4.0)
				if not invocateur.is_valid():
					return
				for i in int(a["nombre"]):
					if _sbires.size() >= int(a.get("max", 4)):
						break
					var angle := randf() * TAU
					var p := global_position + Vector3(cos(angle), 0, sin(angle)) * randf_range(3.0, 6.0) - centre_arene
					p.x = clampf(p.x, -limites.x, limites.x)
					p.z = clampf(p.z, -limites.z, limites.z)
					var sbire: Variant = invocateur.call(String(a["ennemi"]), centre_arene + Vector3(p.x, 0.3, p.z))
					if sbire != null:
						_sbires.append(sbire))
		"onde":
			for i in int(a.get("repetitions", 1)):
				_etape_ajouter(1.3, func() -> void:
					_jouer(anim, true, 1.0)
					var zone := ZoneDanger.new()
					zone.onde = true
					zone.vitesse_onde = float(a["vitesse"])
					zone.preparer(Vector3(global_position.x, centre_arene.y, global_position.z), float(a["rayon"]), 0.0, _degats(int(a["degats"])), "joueur", Color("#ff5a2a"))
					get_parent().add_child(zone)
					Son.jouer("explosion", global_position, -4.0))
		_:
			_etape_ajouter(0.5)

func _charge_debut(a: Dictionary, anim: String) -> void:
	var cible := _joueur()
	var d := (cible.global_position - global_position) if cible != null else -global_basis.z
	d.y = 0.0
	_direction = d.normalized()
	_charge = true
	_degats_contact = _degats(int(a["degats"]))
	_jouer(anim, true, 1.5)

func _charge_boucle(delta: float, a: Dictionary) -> void:
	rotation.y = atan2(-_direction.x, -_direction.z)
	_deplacer(_direction * float(a["vitesse"]) * _vitesse_mult, delta)

func _zone(position_zone: Vector3, rayon_zone: float, delai: float, degats: int, effets: Dictionary, couleur: Color = Color("#ff3a2a")) -> void:
	var zone := ZoneDanger.new()
	zone.preparer(Vector3(position_zone.x, maxf(position_zone.y, centre_arene.y) , position_zone.z), rayon_zone, delai, _degats(degats), "joueur", couleur)
	zone.effets = effets.duplicate()
	if config.has("saignement"):
		zone.effets["saignement"] = config["saignement"]
	get_parent().add_child(zone)

func _tirer_salve(a: Dictionary) -> void:
	var cible := _joueur()
	var origine := global_position + Vector3(0, hauteur_cible, 0)
	var base := (cible.centre() - origine) if cible != null else -global_basis.z
	var nombre := int(a["nombre"])
	var ecart := deg_to_rad(float(a["ecart_deg"]))
	for i in nombre:
		var direction := base.normalized()
		if bool(a.get("cercle", false)):
			direction = Vector3(cos(TAU * float(i) / float(nombre)), -0.12, sin(TAU * float(i) / float(nombre)))
		else:
			var decalage := (float(i) - float(nombre - 1) * 0.5) * ecart
			direction = direction.rotated(Vector3.UP, decalage)
		var p := Projectile.new()
		p.preparer("ennemi", origine + direction * (rayon + 0.4), direction, float(a["vitesse"]), _degats(int(a["degats"])), 60.0, Donnees.couleur(a.get("couleur", "#ffffff")))
		if config.has("saignement"):
			p.effets["saignement"] = config["saignement"]
		get_parent().add_child(p)
	Son.jouer("tir_ennemi", global_position)

func _executer(joueur: Joueur, delta: float) -> void:
	if _etape.is_empty():
		if _etapes.is_empty():
			_etat = "repos"
			_temps = float(config.get("pause", 1.0)) * _pause_mult
			_charge = false
			return
		_etape = _etapes.pop_front()
		_etape_temps = float(_etape["t"])
		var debut: Callable = _etape["debut"]
		if debut.is_valid():
			debut.call()
	var boucle: Callable = _etape["boucle"]
	if boucle.is_valid():
		boucle.call(delta)
	else:
		var vers := joueur.global_position - global_position
		_orienter(Vector3(vers.x, 0, vers.z), delta)
		_deplacer(Vector3.ZERO, delta)
	_etape_temps -= delta
	if _etape_temps <= 0.0:
		_etape = {}

func _contact(joueur: Joueur) -> void:
	if _recul_contact > 0.0:
		return
	var ecart := joueur.global_position - global_position
	var plat := Vector2(ecart.x, ecart.z).length()
	var limite_haute := float(config.get("taille", 3.0)) + 0.4
	if plat < rayon + 0.5 and ecart.y > -1.6 and ecart.y < limite_haute:
		var avant := joueur.run.pv
		joueur.subir(_degats_contact, global_position)
		_recul_contact = 0.7
		if joueur.run.pv < avant:
			if config.has("drain"):
				pv = mini(pv_max, pv + int(config["drain"]))
			if config.has("saignement"):
				joueur.faire_saigner(config["saignement"])

func subir(valeur: int, _origine: Vector3, _source: Variant = null) -> void:
	if _mort or _etat == "entree":
		return
	var net := maxi(1, valeur - int(config.get("reduction", 0)))
	pv -= net
	_flash = 0.12
	Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Color("#ffe0b0"), 10, 5.0, 0.3)
	Flux.emettre("boss_touche", {"id": id, "pv": pv})
	if pv <= 0:
		_mourir()

func _mourir() -> void:
	_mort = true
	pv = 0
	for s in _sbires:
		if is_instance_valid(s):
			(s as Node).queue_free()
	for z in get_tree().get_nodes_in_group("boss_zones"):
		(z as Node).queue_free()
	_jouer("mort", true)
	Son.jouer("victoire_boss")
	Fabrique.eclat(get_parent(), global_position + Vector3(0, hauteur_cible, 0), Donnees.couleur(config.get("teinte", "#ffffff")), 60, 12.0, 1.2)
	if Flux.boss_actif == self:
		Flux.boss_actif = null
	Flux.emettre("boss_vaincu", {"id": id})
	vaincu.emit(self)
	var minuteur := get_tree().create_timer(2.2, false)
	minuteur.timeout.connect(queue_free)
