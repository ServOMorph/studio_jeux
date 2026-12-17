class_name Joueur
extends CharacterBody3D

signal est_mort

var run: EtatRun
var pilote: Object
var skin: SkinMixamo
var config := {}
var etat := "libre"
var temps_etat := 0.0
var anim := "idle"
var seuil_chute := -14.0
var dernier_sol := Vector3.ZERO
var invulnerable := 0.0
var immobilise := 0.0
var recharge_attaque := 0.0
var recharge_grappin := 0.0
var cible_grappin := Vector3.ZERO
var sauts_restants := 1
var coyote := 0.0
var tampon_saut := 0.0
var infini := false
var degats_dev := 0
var multiplicateur_soin := 1.0
var _impact_fait := false
var _direction_attaque := Vector3.FORWARD
var _visee_attaque := Vector3.FORWARD
var _recul := Vector3.ZERO
var _saignement := {}
var _saignement_temps := 0.0
var _saignement_restant := 0
var _temps_sol := 0.0
var _lumiere: OmniLight3D
var _torche: OmniLight3D
var _aura: CPUParticles3D
var _corde: MeshInstance3D
var _arme_visuelle: Node3D
var _arme_id := "?"
var _pas := 0.0
var _relance_anim := false
var _paliers_vus := -1
var _fragments: Node3D

func _ready() -> void:
	config = Donnees.dico("joueur")
	if run == null:
		run = Flux.run
	add_to_group("joueur")
	collision_layer = Fabrique.COUCHE_JOUEUR
	collision_mask = Fabrique.COUCHE_MONDE
	var forme := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.38
	capsule.height = 1.8
	forme.shape = capsule
	forme.position.y = 0.9
	add_child(forme)
	floor_snap_length = 0.3
	skin = SkinMixamo.new()
	skin.name = "Skin"
	add_child(skin)
	if not skin.construire(String(config.get("modele", "paladin")), 1.8):
		skin.add_child(Fabrique.piece("c", Vector3(0, 0.9, 0), Vector3(0.76, 1.8, 0.76), Fabrique.materiau(Color("#c8ccd8"), 0.5)))
		skin.add_child(Fabrique.piece("b", Vector3(0, 1.5, -0.36), Vector3(0.4, 0.14, 0.1), Fabrique.materiau(Color("#52d6ff"), 0.3, 3.0)))
	_lumiere = Fabrique.lueur(Color("#fff0d8"), 9.0, 1.3)
	_lumiere.position = Vector3(0, 2.6, 1.2)
	add_child(_lumiere)
	_torche = Fabrique.lueur(Color("#ffb060"), float(Donnees.dico("outils")["torche"]["lumiere"]), 2.6, true)
	_torche.position = Vector3(0.4, 2.0, -0.3)
	add_child(_torche)
	_aura = Fabrique.ambiance_particules(Color("#9fe8ff"), Vector3(0.9, 1.8, 0.9), 12, 0.4, 0.035)
	_aura.position.y = 1.0
	_aura.lifetime = 1.6
	_aura.preprocess = 0.0
	_aura.emitting = false
	add_child(_aura)
	_corde = MeshInstance3D.new()
	var cylindre := CylinderMesh.new()
	cylindre.top_radius = 0.03
	cylindre.bottom_radius = 0.03
	cylindre.height = 1.0
	cylindre.radial_segments = 6
	_corde.mesh = cylindre
	_corde.material_override = Fabrique.materiau(Color("#d9c08a"), 0.8, 0.6)
	_corde.top_level = true
	_corde.visible = false
	add_child(_corde)
	_fragments = Node3D.new()
	_fragments.position.y = 1.1
	add_child(_fragments)
	dernier_sol = global_position
	run.change.connect(_sur_changement)
	_sur_changement()

func _exit_tree() -> void:
	if run != null and run.change.is_connected(_sur_changement):
		run.change.disconnect(_sur_changement)

func _enter_tree() -> void:
	if run != null and skin != null and not run.change.is_connected(_sur_changement):
		run.change.connect(_sur_changement)

func avant() -> Vector3:
	return -global_basis.z

func centre() -> Vector3:
	return global_position + Vector3(0, 1.0, 0)

func placer(position_monde: Vector3, yaw: float = 0.0) -> void:
	global_position = position_monde
	rotation.y = yaw
	velocity = Vector3.ZERO
	dernier_sol = position_monde
	_recul = Vector3.ZERO
	if etat != "mort":
		etat = "libre"

func ranimer() -> void:
	etat = "libre"
	invulnerable = 1.5
	immobilise = 0.0
	_saignement_restant = 0
	velocity = Vector3.ZERO
	anim = "idle"
	_relance_anim = true
	_sur_changement()

func _sur_changement() -> void:
	if _torche == null:
		return
	_torche.visible = run.a_torche()
	var id := String(run.equipement["arme"])
	if id != _arme_id:
		_arme_id = id
		_construire_arme(id)
	var paliers := mini(run.cicatrices.size(), 5)
	if paliers != _paliers_vus:
		_paliers_vus = paliers
		_appliquer_cicatrices(paliers)

func _construire_arme(id: String) -> void:
	if _arme_visuelle != null:
		_arme_visuelle.queue_free()
		_arme_visuelle = null
	if skin.squelette == null or id == "":
		return
	var os := -1
	for i in skin.squelette.get_bone_count():
		if skin.squelette.get_bone_name(i).ends_with("RightHand"):
			os = i
			break
	if os < 0:
		return
	var attache := BoneAttachment3D.new()
	attache.bone_idx = os
	skin.squelette.add_child(attache)
	var arme: Dictionary = Donnees.dico("armes").get(id, {})
	var couleurs := {"epee_bois": "#8a5a30", "epee_cuivre": "#d0773a", "epee_fer": "#c8ccd8", "lance_cristalline": "#6fe3ff", "marteau_magmatique": "#ff6a2a", "epee_tempete_noyau": "#9fd0ff", "lame_noyau": "#ffb04a", "lame_spectrale": "#c9b8ff", "arc_bois": "#8a5a30", "arbalete_fer": "#b0b4c0", "arc_celeste": "#f2e6a0"}
	var couleur := Color(String(couleurs.get(id, "#c8ccd8")))
	var emission := 0.0 if id in ["epee_bois", "epee_cuivre", "epee_fer", "arc_bois", "arbalete_fer"] else 1.8
	var mat := Fabrique.materiau(couleur, 0.35, emission, 0.6)
	var racine := Node3D.new()
	racine.scale = Vector3.ONE / maxf(skin.squelette.global_basis.get_scale().x, 0.0001)
	if String(arme.get("type", "melee")) == "distance":
		racine.add_child(Fabrique.piece("b", Vector3(0, 0, 0), Vector3(0.06, 1.3, 0.06), mat, Vector3(0, 0, 0)))
		racine.add_child(Fabrique.piece("b", Vector3(0, 0, 0.12), Vector3(0.02, 1.25, 0.02), Fabrique.materiau(Color("#e8e0d0"), 0.6)))
	elif id == "marteau_magmatique":
		racine.add_child(Fabrique.piece("b", Vector3(0, 0.6, 0), Vector3(0.07, 1.3, 0.07), Fabrique.materiau(Color("#3a2a20"), 0.8)))
		racine.add_child(Fabrique.piece("b", Vector3(0, 1.25, 0), Vector3(0.5, 0.36, 0.36), mat))
	elif id == "lance_cristalline":
		racine.add_child(Fabrique.piece("b", Vector3(0, 0.7, 0), Vector3(0.05, 1.9, 0.05), Fabrique.materiau(Color("#5a5a66"), 0.6)))
		racine.add_child(Fabrique.piece("p", Vector3(0, 1.85, 0), Vector3(0.16, 0.5, 0.16), mat))
	else:
		racine.add_child(Fabrique.piece("b", Vector3(0, 0.75, 0), Vector3(0.1, 1.15, 0.03), mat))
		racine.add_child(Fabrique.piece("b", Vector3(0, 0.16, 0), Vector3(0.36, 0.06, 0.08), Fabrique.materiau(Color("#3a2a20"), 0.8)))
	attache.add_child(racine)
	_arme_visuelle = attache

func _appliquer_cicatrices(paliers: int) -> void:
	_aura.emitting = paliers >= 1
	_aura.amount = maxi(8, paliers * 14)
	for enfant in _fragments.get_children():
		enfant.queue_free()
	if paliers >= 4:
		var cristal := Fabrique.materiau(Color("#b9e8ff"), 0.1, 2.5)
		for i in 3 + (paliers - 4) * 3:
			var angle := TAU * float(i) / float(3 + (paliers - 4) * 3)
			_fragments.add_child(Fabrique.piece("p", Vector3(cos(angle) * 0.8, sin(angle * 2.0) * 0.35, sin(angle) * 0.8), Vector3(0.1, 0.26, 0.1), cristal, Vector3(angle * 40.0, 0, 20)))
	for enfant in skin.find_children("*", "MeshInstance3D", true, false):
		var instance := enfant as MeshInstance3D
		if _arme_visuelle != null and _arme_visuelle.is_ancestor_of(instance):
			continue
		instance.transparency = 0.0 if paliers < 3 else 0.28
		for i in instance.get_surface_override_material_count():
			var source := instance.mesh.surface_get_material(i) if instance.mesh != null else null
			if not source is BaseMaterial3D:
				continue
			if paliers <= 0:
				instance.set_surface_override_material(i, null)
				continue
			var copie := (source as BaseMaterial3D).duplicate() as BaseMaterial3D
			copie.emission_enabled = true
			copie.emission = Color("#6fd6ff") if paliers < 5 else Color("#ffd27a")
			copie.emission_energy_multiplier = 0.12 * float(paliers)
			if paliers >= 2:
				copie.rim_enabled = true
				copie.rim = 0.4 + 0.12 * float(paliers)
				copie.rim_tint = 0.3
			instance.set_surface_override_material(i, copie)
	_lumiere.light_color = Color("#fff0d8") if paliers < 2 else Color("#bfe8ff")

func _entrer(nouvel_etat: String) -> void:
	etat = nouvel_etat
	temps_etat = 0.0

func _physics_process(delta: float) -> void:
	if run == null:
		return
	run.avancer(delta)
	temps_etat += delta
	invulnerable = maxf(0.0, invulnerable - delta)
	immobilise = maxf(0.0, immobilise - delta)
	recharge_attaque = maxf(0.0, recharge_attaque - delta)
	recharge_grappin = maxf(0.0, recharge_grappin - delta)
	_fragments.rotate_y(delta * 1.4)
	var i: Dictionary = {}
	if pilote != null and etat != "mort" and not Flux.menu_ouvert:
		i = pilote.call("lire", self, delta)
	if etat == "mort":
		velocity.x = move_toward(velocity.x, 0.0, 30.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 30.0 * delta)
		velocity.y -= 30.0 * delta
		move_and_slide()
		skin.jouer("mort")
		return
	_saigner(delta)
	if etat == "grappin":
		_simuler_grappin(i, delta)
	else:
		_simuler(i, delta)
	if is_on_floor():
		_temps_sol += delta
		if _temps_sol > 0.35 and etat != "grappin":
			dernier_sol = global_position
	else:
		_temps_sol = 0.0
	if global_position.y < seuil_chute:
		_tomber()
	_animer()

func _simuler(i: Dictionary, delta: float) -> void:
	var d: Dictionary = config["deplacement"]
	var s: Dictionary = config["saut"]
	var direction: Vector3 = i.get("dir", Vector3.ZERO)
	direction.y = 0.0
	if direction.length() > 1.0:
		direction = direction.normalized()
	var au_sol := is_on_floor()
	if au_sol:
		coyote = float(s["coyote"])
		sauts_restants = 1
	else:
		coyote = maxf(0.0, coyote - delta)
	tampon_saut = maxf(0.0, tampon_saut - delta)
	if bool(i.get("saut", false)):
		tampon_saut = float(s["tampon"])
	var vitesse := float(d["course"]) if bool(i.get("course", false)) else float(d["vitesse"])
	vitesse *= run.vitesse_mult()
	if immobilise > 0.0 or etat == "touche":
		direction = Vector3.ZERO
	if etat == "attaque":
		vitesse *= 0.45
	var cible := direction * vitesse
	var acceleration := float(d["acceleration"]) if au_sol else float(d["controle_air"])
	if direction == Vector3.ZERO and au_sol:
		acceleration = float(d["freinage"])
	velocity.x = move_toward(velocity.x, cible.x, acceleration * delta)
	velocity.z = move_toward(velocity.z, cible.z, acceleration * delta)
	var gravite := float(s["gravite"]) if velocity.y > 0.0 else float(s["gravite_chute"])
	velocity.y = maxf(velocity.y - gravite * delta, -float(d["chute_max"]))
	if tampon_saut > 0.0 and immobilise <= 0.0 and etat != "touche":
		if coyote > 0.0:
			velocity.y = float(s["vitesse"]) * run.saut_mult()
			coyote = 0.0
			tampon_saut = 0.0
			Son.jouer("saut")
			Flux.emettre("saut", {})
		elif sauts_restants > 0:
			sauts_restants -= 1
			velocity.y = float(s["double_vitesse"]) * run.saut_mult()
			tampon_saut = 0.0
			Son.jouer("double_saut")
			Fabrique.eclat(get_parent(), global_position, Color("#cfe8ff"), 10, 3.0, 0.4)
			Flux.emettre("double_saut", {})
	if velocity.y > 0.0 and not bool(i.get("saut_maintenu", true)) and not au_sol:
		velocity.y -= float(s["gravite"]) * (1.0 / maxf(float(s["coupe"]), 0.1) - 1.0) * delta
	velocity += _recul
	_recul = _recul.move_toward(Vector3.ZERO, 60.0 * delta)
	var etait_en_l_air := not au_sol
	var chute := velocity.y
	move_and_slide()
	velocity -= _recul
	if etait_en_l_air and is_on_floor() and chute < -12.0:
		Son.jouer("atterrissage")
	if etat == "libre" and direction.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, atan2(-direction.x, -direction.z), minf(1.0, 14.0 * delta))
		if au_sol:
			_pas -= delta * (1.6 if bool(i.get("course", false)) else 1.0)
			if _pas <= 0.0:
				_pas = 0.36
				Son.jouer("pas", null, -12.0)
	if etat == "touche" and temps_etat >= float(config["blessure"]["etourdissement"]):
		_entrer("libre")
	if etat == "attaque":
		_poursuivre_attaque()
	elif etat == "libre":
		if bool(i.get("attaque", false)) and recharge_attaque <= 0.0:
			_lancer_attaque(i)
		elif bool(i.get("grappin", false)) and recharge_grappin <= 0.0 and run.a_grappin():
			_lancer_grappin(i)
		elif bool(i.get("interagir", false)):
			_interagir()
		elif bool(i.get("consommable", false)):
			_consommer()

func _lancer_attaque(i: Dictionary) -> void:
	var c: Dictionary = config["combat"]
	var arme := run.arme()
	_entrer("attaque")
	_impact_fait = false
	_relance_anim = true
	var yaw := float(i.get("yaw", rotation.y))
	_visee_attaque = i.get("visee", Vector3(-sin(yaw), 0, -cos(yaw)))
	_direction_attaque = Vector3(_visee_attaque.x, 0, _visee_attaque.z).normalized()
	if _direction_attaque == Vector3.ZERO:
		_direction_attaque = avant()
	rotation.y = atan2(-_direction_attaque.x, -_direction_attaque.z)
	var recharge := float(arme.get("recharge", c["recharge"]))
	if bool(arme.get("lourde", false)):
		recharge *= 1.35
	recharge_attaque = recharge
	run.compter_attaque()
	Son.jouer("attaque_distance" if String(arme.get("type", "melee")) == "distance" else "attaque_melee")

func _poursuivre_attaque() -> void:
	var c: Dictionary = config["combat"]
	var arme := run.arme()
	if not _impact_fait and temps_etat >= float(c["impact"]):
		_impact_fait = true
		if String(arme.get("type", "melee")) == "distance":
			var p := Projectile.new()
			p.preparer("joueur", centre() + _direction_attaque * 0.6 + Vector3(0, 0.35, 0), _visee_attaque.normalized(), float(arme.get("vitesse_projectile", 30.0)), run.degats(false), float(arme.get("portee", 30.0)), Color("#ffe9a0"))
			p.run = run
			get_parent().add_child(p)
		else:
			_frapper(float(arme.get("portee", c["portee"])))
	if temps_etat >= float(c["duree"]):
		_entrer("libre")

func _frapper(portee: float) -> void:
	var c: Dictionary = config["combat"]
	var demi_angle := deg_to_rad(float(c["angle_deg"])) * 0.5
	var touche := false
	for cible in get_tree().get_nodes_in_group("cibles"):
		if not is_instance_valid(cible) or not cible is Node3D:
			continue
		var noeud := cible as Node3D
		var vers := noeud.global_position - global_position
		var hauteur := vers.y
		vers.y = 0.0
		var rayon := float(noeud.get("rayon")) if noeud.get("rayon") != null else 0.5
		var distance := maxf(0.0, vers.length() - rayon)
		if distance > portee or hauteur > 3.4 or hauteur < -2.6:
			continue
		if distance > 0.9 and vers.length() > 0.01 and _direction_attaque.angle_to(vers.normalized()) > demi_angle:
			continue
		var voile := bool(noeud.get("voile")) if noeud.get("voile") != null else false
		var valeur := degats_dev if degats_dev > 0 else run.degats(voile)
		noeud.call("subir", valeur, global_position, self)
		touche = true
	if touche:
		Son.jouer("impact")
		Flux.secousse(0.18)

func _lancer_grappin(i: Dictionary) -> void:
	var g: Dictionary = config["grappin"]
	var point: Variant = i.get("cible_grappin", null)
	if point == null:
		var origine: Vector3 = i.get("origine_visee", centre())
		var visee: Vector3 = i.get("visee", avant())
		var espace := get_world_3d().direct_space_state
		var requete := PhysicsRayQueryParameters3D.create(origine, origine + visee.normalized() * (float(g["portee"]) + origine.distance_to(centre())), Fabrique.COUCHE_MONDE)
		var resultat := espace.intersect_ray(requete)
		if resultat.is_empty():
			Son.jouer("menu_refus", null, -8.0)
			recharge_grappin = 0.25
			return
		point = resultat["position"] + (resultat["normal"] as Vector3) * 0.4
	var cible: Vector3 = point
	if cible.distance_to(centre()) > float(g["portee"]) + 2.0:
		recharge_grappin = 0.25
		return
	cible_grappin = cible
	recharge_grappin = float(g["recharge"])
	_entrer("grappin")
	Son.jouer("grappin")
	Flux.emettre("grappin", {})

func _simuler_grappin(i: Dictionary, delta: float) -> void:
	var g: Dictionary = config["grappin"]
	var vers := cible_grappin + Vector3(0, 0.6, 0) - centre()
	var distance := vers.length()
	_corde.visible = true
	var milieu := (centre() + cible_grappin) * 0.5
	var axe := cible_grappin - centre()
	if axe.length() > 0.05:
		_corde.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, axe.normalized())).scaled_local(Vector3(1, axe.length(), 1)), milieu)
	velocity = vers.normalized() * float(g["vitesse"])
	move_and_slide()
	var fini := distance < float(g["distance_arret"]) or temps_etat > float(g["duree_max"]) or (temps_etat > 0.12 and get_slide_collision_count() > 0 and distance < 3.5)
	if bool(i.get("saut", false)):
		fini = true
		velocity = Vector3(velocity.x * 0.45, float(config["saut"]["vitesse"]), velocity.z * 0.45)
	elif fini:
		velocity = Vector3(velocity.x * 0.3, 5.5, velocity.z * 0.3)
	if fini:
		sauts_restants = 1
		_corde.visible = false
		_entrer("libre")

func _interagir() -> void:
	var portee := float(config["interaction"]["portee"])
	var meilleur: Node3D = null
	var meilleure_distance := INF
	for noeud in get_tree().get_nodes_in_group("interactifs"):
		if not is_instance_valid(noeud) or not noeud is Node3D:
			continue
		var n := noeud as Node3D
		var limite := portee + (float(n.get("portee")) if n.get("portee") != null else 0.0)
		var distance := n.global_position.distance_to(global_position)
		if distance < limite and distance < meilleure_distance:
			meilleure_distance = distance
			meilleur = n
	if meilleur != null:
		meilleur.call("interagir", self)

func interactif_proche() -> Node3D:
	var portee := float(config["interaction"]["portee"])
	var meilleur: Node3D = null
	var meilleure_distance := INF
	for noeud in get_tree().get_nodes_in_group("interactifs"):
		if not is_instance_valid(noeud) or not noeud is Node3D:
			continue
		var n := noeud as Node3D
		var limite := portee + (float(n.get("portee")) if n.get("portee") != null else 0.0)
		var distance := n.global_position.distance_to(global_position)
		if distance < limite and distance < meilleure_distance:
			meilleure_distance = distance
			meilleur = n
	return meilleur

func _consommer() -> void:
	var avant_soin := run.pv
	var effet := run.utiliser_consommable()
	if effet.is_empty():
		Son.jouer("menu_refus", null, -8.0)
		return
	if effet.has("soin") or bool(effet.get("soin_complet", false)):
		if multiplicateur_soin < 1.0 and run.pv > avant_soin:
			run.pv = avant_soin + maxi(1, int(round(float(run.pv - avant_soin) * multiplicateur_soin)))
			run.change.emit()
		Son.jouer("potion")
		Fabrique.eclat(get_parent(), centre(), Color("#7dff9a"), 18, 3.0, 0.7)
	if effet.has("explosion"):
		var e: Dictionary = effet["explosion"]
		var zone := ZoneDanger.new()
		zone.preparer(global_position + avant() * 5.0, float(e["rayon"]), float(e["delai"]), int(e["degats"]), "ennemis", Color("#ffb03a"))
		get_parent().add_child(zone)
	Flux.emettre("consommable", {"id": effet.get("id", "")})

func _tomber() -> void:
	velocity = Vector3.ZERO
	global_position = dernier_sol + Vector3(0, 0.3, 0)
	_recul = Vector3.ZERO
	if etat == "grappin":
		_corde.visible = false
		_entrer("libre")
	var avant_pv := invulnerable
	invulnerable = 0.0
	subir(int(config["blessure"]["degats_vide"]), global_position, true)
	invulnerable = maxf(avant_pv, 1.0)
	Flux.emettre("chute", {})

func subir(degats: int, origine: Vector3, sans_recul: bool = false) -> void:
	if etat == "mort" or invulnerable > 0.0 or degats <= 0:
		return
	var b: Dictionary = config["blessure"]
	invulnerable = float(b["invulnerabilite"])
	if not infini:
		run.subir(degats)
	Son.jouer("coup_recu")
	Flux.secousse(0.3)
	Flux.emettre("coup_recu", {"degats": degats, "pv": run.pv})
	if etat == "grappin":
		_corde.visible = false
	if run.pv <= 0:
		_entrer("mort")
		_relance_anim = true
		Son.jouer("mort")
		est_mort.emit()
		return
	if not sans_recul:
		var sens := global_position - origine
		sens.y = 0.0
		if sens.length() < 0.05:
			sens = -avant()
		_recul = sens.normalized() * float(b["recul"])
		velocity.y = float(b["rebond"])
	_entrer("touche")
	_relance_anim = true

func repousser(origine: Vector3, force: float) -> void:
	var sens := global_position - origine
	sens.y = 0.0
	if sens.length() < 0.05:
		sens = -avant()
	_recul = sens.normalized() * force
	velocity.y = maxf(velocity.y, 4.0)

func immobiliser(duree: float) -> void:
	immobilise = maxf(immobilise, duree)

func faire_saigner(parametres: Dictionary) -> void:
	_saignement = parametres
	_saignement_restant = int(parametres.get("ticks", 2))
	_saignement_temps = float(parametres.get("intervalle", 1.5))

func _saigner(delta: float) -> void:
	if _saignement_restant <= 0:
		return
	_saignement_temps -= delta
	if _saignement_temps > 0.0:
		return
	_saignement_temps = float(_saignement.get("intervalle", 1.5))
	_saignement_restant -= 1
	if infini:
		return
	run.pv = maxi(1, run.pv - int(_saignement.get("degats", 1)))
	run.change.emit()
	Fabrique.eclat(get_parent(), centre(), Color("#c0182a"), 8, 2.0, 0.5)

func _animer() -> void:
	var cible := "idle"
	var horizontale := Vector2(velocity.x, velocity.z).length()
	if etat == "attaque":
		cible = "arc_tir" if String(run.arme().get("type", "melee")) == "distance" else "frappe"
	elif etat == "touche":
		cible = "touche"
	elif etat == "grappin" or not is_on_floor():
		cible = "saut"
	elif horizontale > float(config["deplacement"]["vitesse"]) + 0.6:
		cible = "course"
	elif horizontale > 0.4:
		cible = "marche"
	anim = cible
	var vitesse_anim := 1.0
	if cible == "frappe":
		vitesse_anim = 2.6
	elif cible == "arc_tir":
		vitesse_anim = 1.8
	skin.jouer(cible, _relance_anim, vitesse_anim)
	_relance_anim = false
	skin.visible = invulnerable <= 0.0 or etat == "mort" or int(invulnerable * 20.0) % 2 == 0
