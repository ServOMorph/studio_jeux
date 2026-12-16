class_name Joueur
extends CharacterBody3D

const ETATS_ACTION := ["poing", "tir", "esquive", "ulti", "touche", "etourdi", "mort"]

var id_pair := 0
var perso := "erika"
var indice_depart := 0
var stats := StatsJoueur.new()
var arene: Node
var pilote: Object
var skin: SkinMixamo
var etat := "libre"
var temps_etat := 0.0
var duree_etat := 0.0
var en_parade := false
var invulnerable := false
var en_course := false
var arc_bande := false
var charge_arc := 0.0
var num_action := 0
var anim := "idle"
var tirs := 0
var ultis_lances := 0
var _poing_alterne := false
var _impact_fait := false
var _ulti := {}
var _ulti_coups := 0
var _ulti_prochain := 0.0
var _dir_ulti := Vector3.FORWARD
var _dir_esquive := Vector3.ZERO
var _recul := Vector3.ZERO
var _envoi := 0.0
var _cible_pos := Vector3.ZERO
var _cible_yaw := 0.0
var _num_action_vu := -1
var _mort_signalee := false

func preparer(id: int, personnage: String, indice: int, noeud_arene: Node) -> void:
	id_pair = id
	perso = personnage
	indice_depart = indice
	arene = noeud_arene
	name = "J%d" % id
	set_multiplayer_authority(id)
	var forme := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.4
	capsule.height = 1.8
	forme.shape = capsule
	forme.position.y = 0.9
	add_child(forme)
	skin = SkinMixamo.new()
	skin.name = "Skin"
	add_child(skin)
	if not skin.construire(perso):
		var corps := MeshInstance3D.new()
		var maillage := CapsuleMesh.new()
		maillage.radius = 0.4
		maillage.height = 1.8
		corps.mesh = maillage
		corps.position.y = 0.9
		skin.add_child(corps)
	position = Regles.position_depart(indice)
	_cible_pos = position

func est_local() -> bool:
	return id_pair == multiplayer.get_unique_id()

func avant() -> Vector3:
	return -global_basis.z

func debut_manche() -> void:
	global_position = Regles.position_depart(indice_depart)
	velocity = Vector3.ZERO
	rotation.y = -PI / 2.0 if indice_depart == 0 else PI / 2.0
	_cible_pos = global_position
	_cible_yaw = rotation.y
	stats.debut_manche()
	if Partie.jauge_pleine:
		stats.jauge = Regles.JAUGE_MAX
	etat = "libre"
	temps_etat = 0.0
	en_parade = false
	invulnerable = false
	arc_bande = false
	charge_arc = 0.0
	_recul = Vector3.ZERO
	_mort_signalee = false
	num_action += 1
	anim = "idle"

func _physics_process(delta: float) -> void:
	if est_local():
		_simuler(delta)
		_envoi += delta
		if _envoi >= 1.0 / 30.0 and Reseau.actif() and multiplayer.get_peers().size() > 0:
			_envoi = 0.0
			var drapeaux := (1 if en_parade else 0) | (2 if invulnerable else 0) | (4 if etat == "mort" else 0)
			recevoir_etat.rpc(global_position, rotation.y, anim, num_action, drapeaux, stats.vers_tableau())
	else:
		var poids := minf(1.0, 14.0 * delta)
		global_position = global_position.lerp(_cible_pos, poids)
		rotation.y = lerp_angle(rotation.y, _cible_yaw, poids)
	skin.jouer(anim, num_action != _num_action_vu)
	_num_action_vu = num_action

func _entrer(nouvel_etat: String, duree: float) -> void:
	etat = nouvel_etat
	temps_etat = 0.0
	duree_etat = duree
	num_action += 1

func _simuler(delta: float) -> void:
	var i: Dictionary = pilote.call("lire", self, delta) if pilote != null else {}
	var en_manche: bool = Partie.etat == "manche"
	if not en_manche and etat != "mort":
		i = {}
	temps_etat += delta
	var direction: Vector3 = i.get("dir", Vector3.ZERO)
	direction.y = 0.0
	if direction.length() > 1.0:
		direction = direction.normalized()
	var yaw_visee: float = i.get("yaw", rotation.y)
	var visee: Vector3 = i.get("visee", avant())
	en_course = false
	match etat:
		"touche", "etourdi":
			if temps_etat >= duree_etat:
				etat = "libre"
		"poing":
			if not _impact_fait and temps_etat >= Regles.POING_DELAI_IMPACT:
				_impact_fait = true
				_impact_poing()
			if temps_etat >= Regles.POING_DUREE:
				etat = "libre"
		"tir":
			if temps_etat >= duree_etat:
				etat = "libre"
		"esquive":
			invulnerable = temps_etat < Regles.ESQUIVE_INVULNERABLE
			if temps_etat >= Regles.ESQUIVE_DUREE:
				invulnerable = false
				etat = "libre"
		"ulti":
			_maj_ulti()
			if temps_etat >= duree_etat:
				etat = "libre"
	if etat == "libre":
		en_parade = bool(i.get("parade", false)) and is_on_floor()
		if bool(i.get("ulti", false)) and stats.ulti_pret():
			_lancer_ulti(visee)
		elif bool(i.get("esquive", false)) and is_on_floor() and stats.depenser(Regles.ESQUIVE_COUT):
			_dir_esquive = direction.normalized() if direction.length() > 0.1 else avant()
			en_parade = false
			arc_bande = false
			charge_arc = 0.0
			_entrer("esquive", Regles.ESQUIVE_DUREE)
		elif bool(i.get("poing", false)) and not en_parade and not arc_bande and stats.depenser(Regles.POING_COUT):
			_poing_alterne = not _poing_alterne
			_impact_fait = false
			_entrer("poing", Regles.POING_DUREE)
		elif bool(i.get("arc_maintenu", false)) and not en_parade:
			arc_bande = true
			charge_arc += delta
		elif arc_bande:
			arc_bande = false
			var charge := clampf(charge_arc / Regles.ARC_TEMPS_CHARGE, 0.0, 1.0)
			charge_arc = 0.0
			if charge >= Regles.ARC_CHARGE_MIN and stats.depenser(Regles.ARC_COUT):
				_tirer(visee, charge)
		if etat == "libre" and bool(i.get("saut", false)) and is_on_floor() and not en_parade and stats.depenser(Regles.SAUT_COUT):
			velocity.y = Regles.SAUT_VITESSE
			num_action += 1
	else:
		en_parade = false
	var horizontale := Vector3.ZERO
	match etat:
		"libre":
			var vitesse := Regles.VITESSE_MARCHE
			if en_parade or arc_bande:
				vitesse *= 0.45
			elif bool(i.get("course", false)) and direction.length() > 0.1 and stats.endurance > 0.5 and is_on_floor():
				en_course = true
				vitesse = stats.vitesse_course()
			horizontale = direction * vitesse
		"poing", "tir":
			horizontale = direction * Regles.VITESSE_MARCHE * 0.3
		"esquive":
			horizontale = _dir_esquive * Regles.ESQUIVE_VITESSE
		"ulti":
			if String(_ulti.get("type", "")) == "ruee":
				var debut: float = _ulti["delai"]
				var fin: float = debut + float(_ulti["distance"]) / float(_ulti["vitesse"])
				if temps_etat >= debut and temps_etat < fin:
					horizontale = _dir_ulti * float(_ulti["vitesse"])
	_recul = _recul.move_toward(Vector3.ZERO, 22.0 * delta)
	velocity.x = horizontale.x + _recul.x
	velocity.z = horizontale.z + _recul.z
	if not is_on_floor():
		velocity.y -= Regles.GRAVITE * delta
	var cible_yaw := rotation.y
	if etat == "ulti":
		cible_yaw = atan2(-_dir_ulti.x, -_dir_ulti.z)
	elif arc_bande or etat == "poing" or etat == "tir" or en_parade:
		cible_yaw = yaw_visee
	elif etat == "esquive":
		cible_yaw = atan2(-_dir_esquive.x, -_dir_esquive.z)
	elif etat == "libre" and direction.length() > 0.1:
		cible_yaw = atan2(-direction.x, -direction.z)
	rotation.y = lerp_angle(rotation.y, cible_yaw, minf(1.0, 14.0 * delta))
	var depart := global_position
	move_and_slide()
	var plat := Vector2(global_position.x, global_position.z)
	if plat.length() > Regles.ARENE_RAYON:
		plat = plat.normalized() * Regles.ARENE_RAYON
		global_position = Vector3(plat.x, global_position.y, plat.y)
	if global_position.y < -3.0:
		global_position = Regles.position_depart(indice_depart) + Vector3(0, 1, 0)
		velocity = Vector3.ZERO
	var parcouru := Vector2(global_position.x - depart.x, global_position.z - depart.z).length()
	stats.avancer(delta, en_course, parcouru if en_course else 0.0)
	anim = _choisir_animation(Vector2(velocity.x, velocity.z).length())

func _choisir_animation(vitesse: float) -> String:
	match etat:
		"mort":
			return "mort"
		"touche", "etourdi":
			return "touche"
		"poing":
			return "poing1" if _poing_alterne else "poing2"
		"tir":
			return "arc_tir"
		"esquive":
			return "roulade"
		"ulti":
			return String(Regles.PERSONNAGES[Regles.index_personnage(perso)]["anim_ulti"])
	if not is_on_floor():
		return "saut"
	if en_parade:
		return "parade"
	if arc_bande:
		return "arc_bander"
	if vitesse > 0.4:
		return "course" if en_course else "marche"
	return "idle"

func a_portee(point: Vector3, portee: float, demi_angle: float) -> bool:
	var vers := point - global_position
	vers.y = 0.0
	var distance := vers.length()
	if distance > portee:
		return false
	if distance < 0.4 or demi_angle >= 3.1:
		return true
	var devant := avant()
	devant.y = 0.0
	return devant.normalized().angle_to(vers.normalized()) <= demi_angle

func _impact_poing() -> void:
	var cible: Joueur = arene.call("adversaire_de", self)
	if cible != null and cible.etat != "mort" and a_portee(cible.global_position, Regles.POING_PORTEE, Regles.POING_ANGLE):
		cible.recevoir_coup.rpc_id(cible.id_pair, stats.degats_poing, "poing", avant() * 3.5, 0.0, true)
		return
	var arbre: int = arene.call("arbre_proche", self, Regles.POING_PORTEE + 0.5)
	if arbre >= 0:
		stats.frapper_arbre()
		arene.secouer_arbre.rpc(arbre)
		Partie.evenement.emit("arbre_frappe", {"joueur": id_pair, "degats_mains": stats.degats_poing})

func _tirer(visee: Vector3, charge: float) -> void:
	var direction := visee.normalized()
	var origine := global_position + Vector3(0.0, 1.4, 0.0) + direction * 0.7
	var vitesse := Regles.FLECHE_VITESSE * (0.5 + 0.5 * charge)
	var degats := stats.degats_arc * (0.4 + 0.6 * charge)
	tirs += 1
	arene.tirer.rpc(origine, direction * vitesse, degats, id_pair, "fleche")
	_entrer("tir", 0.4)

func _lancer_ulti(visee: Vector3) -> void:
	if not stats.consommer_ulti():
		return
	_ulti = Regles.ULTIS[perso]
	_ulti_coups = 0
	_ulti_prochain = float(_ulti["delai"])
	_dir_ulti = Vector3(visee.x, 0.0, visee.z).normalized() if Vector2(visee.x, visee.z).length() > 0.05 else avant()
	en_parade = false
	arc_bande = false
	charge_arc = 0.0
	ultis_lances += 1
	_entrer("ulti", float(_ulti["duree"]))
	arene.annoncer_ulti.rpc(id_pair)
	Partie.evenement.emit("ulti", {"joueur": id_pair, "perso": perso})

func _maj_ulti() -> void:
	var cible: Joueur = arene.call("adversaire_de", self)
	match String(_ulti["type"]):
		"salve":
			if _ulti_coups == 0 and temps_etat >= _ulti_prochain:
				_ulti_coups = 1
				var nombre: int = _ulti["fleches"]
				var ouverture: float = _ulti["ouverture"]
				for k in nombre:
					var angle := lerpf(-ouverture, ouverture, float(k) / float(maxi(nombre - 1, 1)))
					var direction := (_dir_ulti + Vector3(0.0, 0.08, 0.0)).normalized().rotated(Vector3.UP, angle)
					var origine := global_position + Vector3(0.0, 1.4, 0.0) + direction * 0.7
					arene.tirer.rpc(origine, direction * Regles.FLECHE_VITESSE, stats.degats_arc * float(_ulti["facteur"]), id_pair, "ulti")
		"zone":
			while _ulti_coups < int(_ulti["coups"]) and temps_etat >= _ulti_prochain:
				_ulti_coups += 1
				_ulti_prochain += float(_ulti["intervalle"])
				if cible != null and cible.etat != "mort" and a_portee(cible.global_position, float(_ulti["rayon"]), float(_ulti["angle"])):
					var vers := (cible.global_position - global_position).normalized()
					var etourdi: float = _ulti["etourdi"]
					cible.recevoir_coup.rpc_id(cible.id_pair, float(_ulti["degats"]), "ulti", vers * float(_ulti["recul"]), etourdi, etourdi <= 0.0)
		"ruee":
			if _ulti_coups == 0 and temps_etat >= float(_ulti["delai"]) and cible != null and cible.etat != "mort":
				if global_position.distance_to(cible.global_position) <= float(_ulti["rayon"]):
					_ulti_coups = 1
					cible.recevoir_coup.rpc_id(cible.id_pair, float(_ulti["degats"]), "ulti", _dir_ulti * float(_ulti["recul"]), 0.0, true)

@rpc("any_peer", "call_remote", "reliable")
func recevoir_coup(degats: float, genre: String, recul: Vector3, etourdi: float, parable: bool) -> void:
	if not est_local() or etat == "mort" or Partie.etat != "manche":
		return
	var resultat := stats.subir(clampf(degats, 0.0, 60.0), en_parade, invulnerable, parable)
	var expediteur := multiplayer.get_remote_sender_id()
	coup_confirme.rpc_id(expediteur, genre, float(resultat["pv"]), bool(resultat["pare"]), bool(resultat["esquive"]))
	arene.call("sur_coup_recu", float(resultat["pv"]), bool(resultat["pare"]), bool(resultat["esquive"]))
	if bool(resultat["esquive"]):
		return
	if not stats.vivant():
		_mourir()
		return
	if not bool(resultat["pare"]):
		_recul = recul.limit_length(10.0)
		if etat != "ulti":
			arc_bande = false
			charge_arc = 0.0
			_entrer("etourdi" if etourdi > 0.0 else "touche", clampf(etourdi, 0.35, 2.0))

func _mourir() -> void:
	en_parade = false
	invulnerable = false
	arc_bande = false
	_entrer("mort", 99.0)
	if not _mort_signalee:
		_mort_signalee = true
		Partie.signaler_mort()

@rpc("authority", "call_remote", "reliable")
func coup_confirme(genre: String, degats: float, pare: bool, esquive: bool) -> void:
	var moi: Joueur = arene.call("joueur_local")
	if moi != null:
		moi.sur_coup_confirme(genre, degats, pare, esquive)

func sur_coup_confirme(genre: String, degats: float, pare: bool, esquive: bool) -> void:
	arene.call("sur_coup_porte", genre, degats, pare, esquive)
	if esquive:
		return
	if genre != "ulti":
		stats.coup_porte()
	if genre == "fleche":
		stats.fleche_sur_joueur()
	Partie.evenement.emit("coup_porte", {"joueur": id_pair, "genre": genre, "degats": degats, "pare": pare})

@rpc("authority", "call_remote", "unreliable_ordered")
func recevoir_etat(pos: Vector3, yaw: float, animation: String, action: int, drapeaux: int, tableau: Array) -> void:
	_cible_pos = pos
	_cible_yaw = yaw
	anim = animation
	num_action = action
	en_parade = (drapeaux & 1) != 0
	invulnerable = (drapeaux & 2) != 0
	etat = "mort" if (drapeaux & 4) != 0 else "libre"
	stats.depuis_tableau(tableau)
