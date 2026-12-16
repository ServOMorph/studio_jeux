class_name Arene
extends Node3D

var joueurs := {}
var arbres: Array = []
var noeuds_arbres: Array = []
var lapins: Array = []
var hud: Hud
var controle: ControleClavier
var mode_bot := false
var _alea := RandomNumberGenerator.new()
var _envoi_lapins := 0.0
var _horloge := 0.0
var _camera_suivi: Camera3D

func construire(graine: int, avec_bot: bool) -> void:
	mode_bot = avec_bot
	_alea.seed = graine + 17
	var plan := Regles.disposition(graine)
	_decor(plan)
	var ids: Array = [multiplayer.get_unique_id()] + Array(multiplayer.get_peers())
	ids.sort()
	for indice in ids.size():
		var id: int = ids[indice]
		var joueur := Joueur.new()
		joueur.preparer(id, Partie.id_personnage(id), indice, self)
		add_child(joueur)
		joueurs[id] = joueur
		if joueur.est_local():
			if mode_bot:
				joueur.pilote = Bot.new()
			else:
				controle = ControleClavier.new()
				controle.name = "Controle"
				add_child(controle)
				controle.yaw = -PI / 2.0 if indice == 0 else PI / 2.0
				controle.capturer(true)
				controle.bras.add_excluded_object(joueur.get_rid())
				joueur.pilote = controle
	if mode_bot or controle == null:
		var camera := Camera3D.new()
		camera.position = Vector3(0.0, 22.0, 30.0)
		add_child(camera)
		camera.look_at(Vector3.ZERO)
		camera.current = true
		_camera_suivi = camera
	hud = Hud.new()
	hud.name = "Hud"
	add_child(hud)
	Partie.manche_debut.connect(_sur_manche_debut)
	Partie.manche_fin.connect(_sur_manche_fin)
	Partie.match_fin.connect(_sur_match_fin)

func _exit_tree() -> void:
	if controle != null:
		controle.capturer(false)

func joueur_local() -> Joueur:
	return joueurs.get(multiplayer.get_unique_id(), null)

func adversaire_de(joueur: Joueur) -> Joueur:
	for id in joueurs:
		if joueurs[id] != joueur:
			return joueurs[id]
	return null

func position_arbre_le_plus_proche(point: Vector3) -> Vector3:
	var meilleur := Vector3.ZERO
	var distance := INF
	for position_arbre in arbres:
		var d: float = (position_arbre as Vector3).distance_to(point)
		if d < distance:
			distance = d
			meilleur = position_arbre
	return meilleur

func arbre_proche(joueur: Joueur, portee: float) -> int:
	var meilleur := -1
	var distance := INF
	for indice in arbres.size():
		var position_arbre: Vector3 = arbres[indice]
		var d := Vector2(position_arbre.x - joueur.global_position.x, position_arbre.z - joueur.global_position.z).length()
		if d < distance and d - 0.5 <= portee and joueur.a_portee(position_arbre, portee + 0.6, 1.2):
			distance = d
			meilleur = indice
	return meilleur

func arbre_sur_segment(depart: Vector3, arrivee: Vector3) -> int:
	if minf(depart.y, arrivee.y) > 4.0:
		return -1
	for indice in arbres.size():
		var centre: Vector3 = arbres[indice]
		var proche := Geometry2D.get_closest_point_to_segment(Vector2(centre.x, centre.z), Vector2(depart.x, depart.z), Vector2(arrivee.x, arrivee.z))
		if proche.distance_to(Vector2(centre.x, centre.z)) < 0.45:
			return indice
	return -1

func fleche_touche_joueur(fleche: Fleche, depart: Vector3, arrivee: Vector3) -> bool:
	for id in joueurs:
		if id == fleche.tireur:
			continue
		var cible: Joueur = joueurs[id]
		if cible.etat == "mort":
			continue
		var base := cible.global_position
		var points := Geometry3D.get_closest_points_between_segments(depart, arrivee, base + Vector3(0, 0.25, 0), base + Vector3(0, 1.7, 0))
		if points.size() == 2 and points[0].distance_to(points[1]) < 0.5:
			cible.recevoir_coup.rpc_id(cible.id_pair, fleche.degats, fleche.genre, fleche.vitesse.normalized() * 2.5, 0.0, true)
			return true
	return false

func fleche_touche_lapin(_fleche: Fleche, depart: Vector3, arrivee: Vector3) -> bool:
	for indice in lapins.size():
		var lapin: Dictionary = lapins[indice]
		if not lapin["vivant"]:
			continue
		var centre: Vector3 = (lapin["noeud"] as Node3D).global_position + Vector3(0, 0.25, 0)
		var proche := Geometry3D.get_closest_point_to_segment(centre, depart, arrivee)
		if proche.distance_to(centre) < 0.55:
			if multiplayer.is_server():
				_traiter_lapin(indice, multiplayer.get_unique_id())
			else:
				_demande_lapin.rpc_id(1, indice)
			return true
	return false

@rpc("any_peer", "call_remote", "reliable")
func _demande_lapin(indice: int) -> void:
	if multiplayer.is_server():
		_traiter_lapin(indice, multiplayer.get_remote_sender_id())

func _traiter_lapin(indice: int, tireur: int) -> void:
	if indice < 0 or indice >= lapins.size() or not lapins[indice]["vivant"]:
		return
	lapins[indice]["vivant"] = false
	lapins[indice]["retour"] = Regles.LAPIN_REAPPARITION
	lapin_abattu.rpc(indice, tireur)

@rpc("authority", "call_local", "reliable")
func lapin_abattu(indice: int, tireur: int) -> void:
	if indice < 0 or indice >= lapins.size():
		return
	lapins[indice]["vivant"] = false
	(lapins[indice]["noeud"] as Node3D).visible = false
	if tireur == multiplayer.get_unique_id():
		var moi := joueur_local()
		if moi != null:
			moi.stats.toucher_lapin()
			hud.message("Lapin touche : arc %.0f" % moi.stats.degats_arc, 1.8)
			Partie.evenement.emit("lapin_touche", {"joueur": tireur, "degats_arc": moi.stats.degats_arc})

@rpc("authority", "call_remote", "unreliable_ordered")
func maj_lapins(positions: PackedVector3Array, masque: int) -> void:
	for indice in mini(positions.size(), lapins.size()):
		var lapin: Dictionary = lapins[indice]
		lapin["cible_affichee"] = positions[indice]
		var vivant := (masque & (1 << indice)) != 0
		if vivant and not lapin["vivant"]:
			(lapin["noeud"] as Node3D).global_position = positions[indice]
		lapin["vivant"] = vivant
		(lapin["noeud"] as Node3D).visible = vivant

@rpc("any_peer", "call_local", "reliable")
func tirer(origine: Vector3, vitesse: Vector3, degats: float, tireur: int, genre: String) -> void:
	var expediteur := multiplayer.get_remote_sender_id()
	if expediteur == 0:
		expediteur = multiplayer.get_unique_id()
	if expediteur != tireur:
		return
	var fleche := Fleche.new()
	fleche.vitesse = vitesse.limit_length(Regles.FLECHE_VITESSE * 1.05)
	fleche.degats = clampf(degats, 0.0, Regles.ARC_PLAFOND)
	fleche.tireur = tireur
	fleche.genre = genre
	fleche.reelle = tireur == multiplayer.get_unique_id()
	fleche.arene = self
	fleche.position = origine
	add_child(fleche)

@rpc("any_peer", "call_local", "unreliable")
func secouer_arbre(indice: int) -> void:
	if indice < 0 or indice >= noeuds_arbres.size():
		return
	var arbre: Node3D = noeuds_arbres[indice]
	var animation := create_tween()
	animation.tween_property(arbre, "rotation:z", 0.07, 0.06)
	animation.tween_property(arbre, "rotation:z", -0.05, 0.09)
	animation.tween_property(arbre, "rotation:z", 0.0, 0.12)

@rpc("any_peer", "call_local", "reliable")
func annoncer_ulti(id: int) -> void:
	if not joueurs.has(id):
		return
	var indice := Regles.index_personnage((joueurs[id] as Joueur).perso)
	hud.message("%s : %s !" % [Regles.PERSONNAGES[indice]["nom"], Regles.PERSONNAGES[indice]["ulti"]], 2.0)

func sur_coup_recu(degats: float, pare: bool, esquive: bool) -> void:
	if esquive:
		hud.note("Esquive")
	elif pare:
		hud.note("Pare (-%.0f)" % degats)
	else:
		hud.eclair()

func sur_coup_porte(_genre: String, degats: float, pare: bool, esquive: bool) -> void:
	if esquive:
		hud.note("Esquive par l'adversaire")
	elif pare:
		hud.note("Pare par l'adversaire")
	else:
		hud.note("Touche : %.0f" % degats)

func _sur_manche_debut(numero: int) -> void:
	for id in joueurs:
		(joueurs[id] as Joueur).debut_manche()
	for enfant in get_children():
		if enfant is Fleche:
			enfant.queue_free()
	hud.message("Manche %d" % numero, 2.0)

func _sur_manche_fin(gagnant: int) -> void:
	hud.message("Manche gagnee par %s" % Partie.nom_personnage(gagnant), 3.5)

func _sur_match_fin(vainqueur: int) -> void:
	var texte := "Victoire !" if vainqueur == multiplayer.get_unique_id() else "Defaite"
	hud.message("%s  (%s gagne le duel)" % [texte, Partie.nom_personnage(vainqueur)], 6.0)
	if joueurs.has(vainqueur):
		var gagnant: Joueur = joueurs[vainqueur]
		if gagnant.est_local():
			gagnant.anim = "victoire"

func _process(delta: float) -> void:
	_horloge += delta
	var moi := joueur_local()
	if hud != null and moi != null:
		hud.maj(moi, adversaire_de(moi))
	if _camera_suivi != null and moi != null:
		var recul := moi.global_basis.z * 4.2 + Vector3(1.6, 2.3, 0.0)
		_camera_suivi.global_position = _camera_suivi.global_position.lerp(moi.global_position + recul, minf(1.0, 4.0 * delta))
		_camera_suivi.look_at(moi.global_position + Vector3(0.0, 1.2, 0.0))
	if multiplayer.is_server():
		_simuler_lapins(delta)
	for lapin in lapins:
		var noeud: Node3D = lapin["noeud"]
		if not multiplayer.is_server() and lapin.has("cible_affichee"):
			var cible: Vector3 = lapin["cible_affichee"]
			var avant := noeud.global_position
			var suivant := avant.lerp(Vector3(cible.x, 0.0, cible.z), minf(1.0, 10.0 * delta))
			lapin["bouge"] = avant.distance_to(suivant) > 0.004
			if avant.distance_to(suivant) > 0.01:
				noeud.rotation.y = atan2(-(suivant.x - avant.x), -(suivant.z - avant.z))
			noeud.global_position = suivant
		var corps := noeud.get_child(0) as Node3D
		corps.position.y = absf(sin(_horloge * 9.0 + float(noeud.get_index()))) * 0.22 if lapin.get("bouge", false) else 0.0

func _simuler_lapins(delta: float) -> void:
	var positions := PackedVector3Array()
	var masque := 0
	for indice in lapins.size():
		var lapin: Dictionary = lapins[indice]
		var noeud: Node3D = lapin["noeud"]
		if not lapin["vivant"]:
			lapin["retour"] -= delta
			if lapin["retour"] <= 0.0:
				lapin["vivant"] = true
				noeud.global_position = _point_libre()
				lapin["but"] = noeud.global_position
				noeud.visible = true
		else:
			var fuite := Vector3.ZERO
			for id in joueurs:
				var ecart: Vector3 = noeud.global_position - (joueurs[id] as Joueur).global_position
				ecart.y = 0.0
				if ecart.length() < 6.0 and ecart.length() > 0.01:
					fuite += ecart.normalized()
			var vitesse := 2.4
			var but: Vector3 = lapin["but"]
			if fuite.length() > 0.1:
				but = noeud.global_position + fuite.normalized() * 5.0
				vitesse = 5.2
			elif noeud.global_position.distance_to(but) < 0.3:
				lapin["pause"] -= delta
				if lapin["pause"] <= 0.0:
					lapin["pause"] = _alea.randf_range(0.8, 3.0)
					lapin["but"] = _point_libre()
				but = lapin["but"]
			if Vector2(but.x, but.z).length() > Regles.ARENE_RAYON - 2.0:
				var borne := Vector2(but.x, but.z).normalized() * (Regles.ARENE_RAYON - 2.0)
				but = Vector3(borne.x, 0.0, borne.y)
			var deplacement := but - noeud.global_position
			deplacement.y = 0.0
			lapin["bouge"] = deplacement.length() > 0.3
			if lapin["bouge"]:
				var pas := deplacement.normalized() * vitesse * delta
				noeud.global_position += pas
				noeud.rotation.y = atan2(-pas.x, -pas.z)
			masque |= 1 << indice
		positions.append(noeud.global_position)
	_envoi_lapins += delta
	if _envoi_lapins >= 0.1 and multiplayer.get_peers().size() > 0:
		_envoi_lapins = 0.0
		maj_lapins.rpc(positions, masque)

func _point_libre() -> Vector3:
	var angle := _alea.randf_range(0.0, TAU)
	var rayon := _alea.randf_range(3.0, Regles.ARENE_RAYON - 4.0)
	return Vector3(cos(angle) * rayon, 0.0, sin(angle) * rayon)

func _matiere(couleur: Color, rugosite: float = 0.9) -> StandardMaterial3D:
	var matiere := StandardMaterial3D.new()
	matiere.albedo_color = couleur
	matiere.roughness = rugosite
	return matiere

func _decor(plan: Dictionary) -> void:
	var monde := WorldEnvironment.new()
	var environnement := Environment.new()
	var ciel := Sky.new()
	var matiere_ciel := ProceduralSkyMaterial.new()
	matiere_ciel.sky_top_color = Color(0.25, 0.45, 0.75)
	matiere_ciel.sky_horizon_color = Color(0.75, 0.82, 0.8)
	matiere_ciel.ground_horizon_color = Color(0.4, 0.5, 0.35)
	matiere_ciel.ground_bottom_color = Color(0.15, 0.22, 0.12)
	ciel.sky_material = matiere_ciel
	environnement.background_mode = Environment.BG_SKY
	environnement.sky = ciel
	environnement.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environnement.ambient_light_energy = 0.9
	environnement.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environnement.fog_enabled = true
	environnement.fog_light_color = Color(0.7, 0.8, 0.7)
	environnement.fog_density = 0.006
	monde.environment = environnement
	add_child(monde)
	var soleil := DirectionalLight3D.new()
	soleil.rotation = Vector3(-0.9, 0.7, 0.0)
	soleil.light_energy = 1.3
	soleil.light_color = Color(1.0, 0.95, 0.85)
	soleil.shadow_enabled = true
	soleil.directional_shadow_max_distance = 70.0
	add_child(soleil)
	var sol := StaticBody3D.new()
	sol.name = "Sol"
	var forme_sol := CollisionShape3D.new()
	forme_sol.shape = WorldBoundaryShape3D.new()
	sol.add_child(forme_sol)
	var foret := MeshInstance3D.new()
	var plan_foret := PlaneMesh.new()
	plan_foret.size = Vector2(220.0, 220.0)
	plan_foret.material = _matiere(Color(0.13, 0.25, 0.1))
	foret.mesh = plan_foret
	sol.add_child(foret)
	var clairiere := MeshInstance3D.new()
	var disque := CylinderMesh.new()
	disque.top_radius = Regles.ARENE_RAYON + 1.0
	disque.bottom_radius = Regles.ARENE_RAYON + 1.0
	disque.height = 0.04
	disque.radial_segments = 48
	disque.material = _matiere(Color(0.33, 0.5, 0.2))
	clairiere.mesh = disque
	clairiere.position.y = 0.0
	sol.add_child(clairiere)
	add_child(sol)
	var tronc := CylinderMesh.new()
	tronc.top_radius = 0.3
	tronc.bottom_radius = 0.45
	tronc.height = 3.4
	tronc.material = _matiere(Color(0.36, 0.24, 0.14))
	var tronc_clair := tronc.duplicate() as CylinderMesh
	tronc_clair.material = _matiere(Color(0.55, 0.4, 0.22))
	var feuillage := CylinderMesh.new()
	feuillage.top_radius = 0.0
	feuillage.bottom_radius = 2.0
	feuillage.height = 3.6
	feuillage.radial_segments = 10
	feuillage.material = _matiere(Color(0.1, 0.3, 0.12))
	var feuillage_clair := feuillage.duplicate() as CylinderMesh
	feuillage_clair.material = _matiere(Color(0.2, 0.45, 0.16))
	for position_arbre in plan["arbres"]:
		var arbre := _arbre(tronc_clair, feuillage_clair, 1.0)
		arbre.position = position_arbre
		var corps := StaticBody3D.new()
		var forme := CollisionShape3D.new()
		var cylindre := CylinderShape3D.new()
		cylindre.radius = 0.5
		cylindre.height = 4.0
		forme.shape = cylindre
		forme.position.y = 2.0
		corps.add_child(forme)
		arbre.add_child(corps)
		add_child(arbre)
		arbres.append(position_arbre)
		noeuds_arbres.append(arbre)
	for element in plan["lisiere"]:
		var arbre := _arbre(tronc, feuillage, float(element["taille"]))
		arbre.position = element["position"]
		add_child(arbre)
	for position_lapin in plan["lapins"]:
		var lapin := _lapin()
		lapin.position = position_lapin
		add_child(lapin)
		lapins.append({"noeud": lapin, "vivant": true, "retour": 0.0, "but": position_lapin, "pause": 1.0, "bouge": false})

func _arbre(tronc: Mesh, feuillage: Mesh, taille: float) -> Node3D:
	var arbre := Node3D.new()
	var bas := MeshInstance3D.new()
	bas.mesh = tronc
	bas.position.y = 1.7
	arbre.add_child(bas)
	for etage in 2:
		var cone := MeshInstance3D.new()
		cone.mesh = feuillage
		cone.position.y = 4.2 + float(etage) * 1.7
		cone.scale = Vector3.ONE * (1.0 - float(etage) * 0.28)
		arbre.add_child(cone)
	arbre.scale = Vector3.ONE * taille
	return arbre

func _lapin() -> Node3D:
	var lapin := Node3D.new()
	var corps := Node3D.new()
	lapin.add_child(corps)
	var pelage := _matiere(Color(0.86, 0.8, 0.7))
	var ventre := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.22
	sphere.height = 0.4
	sphere.material = pelage
	ventre.mesh = sphere
	ventre.scale = Vector3(1.0, 1.0, 1.5)
	ventre.position.y = 0.24
	corps.add_child(ventre)
	var tete := MeshInstance3D.new()
	var petite := SphereMesh.new()
	petite.radius = 0.14
	petite.height = 0.28
	petite.material = pelage
	tete.mesh = petite
	tete.position = Vector3(0.0, 0.42, -0.3)
	corps.add_child(tete)
	for cote in [-1.0, 1.0]:
		var oreille := MeshInstance3D.new()
		var boite := BoxMesh.new()
		boite.size = Vector3(0.05, 0.26, 0.08)
		boite.material = pelage
		oreille.mesh = boite
		oreille.position = Vector3(0.06 * cote, 0.62, -0.28)
		corps.add_child(oreille)
	return lapin
