class_name Robot
extends Node

var controle: Controle
var chemin: Array = []
var indice := 0
var cible: Node3D
var interactif: Node3D
var ignorer_ennemis := false
var assistances := 0
var _ignores: Array = []
var _menace_suivie: Node3D
var _temps_menace := 0.0
var _recaler := false
var _bloque := 0.0
var _sur_point := 0.0
var _chutes_vues := 0
var _chutes_serie := 0
var _avant_saut := false
var _esquive := 0.0
var _cote := 1.0
var _demande_interaction := false
var _minuteur_interaction := 0.0

func suivre(points: Array) -> void:
	chemin = points.duplicate()
	indice = 0
	_recaler = true
	if points.is_empty():
		_chutes_serie = 0
	_ignores = _ignores.filter(func(e: Variant) -> bool: return is_instance_valid(e))
	cible = null
	interactif = null
	_sur_point = 0.0

func viser(noeud: Node3D) -> void:
	cible = noeud
	chemin = []
	interactif = null

func utiliser(noeud: Node3D) -> void:
	interactif = noeud
	cible = null
	chemin = []
	_sur_point = 0.0

func arrive() -> bool:
	return chemin.is_empty() or indice >= chemin.size()

func libre() -> bool:
	return arrive() and (cible == null or not is_instance_valid(cible)) and (interactif == null or not is_instance_valid(interactif))

func _sol(joueur: Joueur, point: Vector3) -> bool:
	var espace := joueur.get_world_3d().direct_space_state
	var requete := PhysicsRayQueryParameters3D.create(point + Vector3(0, 1.0, 0), point + Vector3(0, -3.5, 0), Fabrique.COUCHE_MONDE)
	return not espace.intersect_ray(requete).is_empty()

func _menace(joueur: Joueur) -> Node3D:
	var meilleur: Node3D = null
	var distance_min := 8.5
	for e in joueur.get_tree().get_nodes_in_group("cibles"):
		if not is_instance_valid(e) or e is Gisement or not e is Node3D or e in _ignores:
			continue
		if not (e as Node3D).is_inside_tree():
			continue
		var d := (e as Node3D).global_position.distance_to(joueur.global_position)
		if e is Boss:
			d -= 3.0
		if d < distance_min:
			distance_min = d
			meilleur = e
	return meilleur

func lire(joueur: Joueur, delta: float) -> Dictionary:
	if controle != null:
		controle.yaw = lerp_angle(controle.yaw, joueur.rotation.y, minf(1.0, 2.5 * delta))
		controle.tangage = -0.32
		controle.lire(joueur, delta)
	_minuteur_interaction = maxf(0.0, _minuteur_interaction - delta)
	_esquive = maxf(0.0, _esquive - delta)
	var position := joueur.global_position
	var objectif := position
	var attaque := false
	var saut := false
	var interagir := false
	var course := true
	var visee := joueur.avant()
	var ennemi: Node3D = null
	if cible != null and is_instance_valid(cible) and cible.is_inside_tree():
		ennemi = cible
	elif not ignorer_ennemis:
		ennemi = _menace(joueur)
		if ennemi != _menace_suivie:
			_menace_suivie = ennemi
			_temps_menace = 0.0
		elif ennemi != null:
			_temps_menace += delta
			if _temps_menace > 12.0:
				_ignores.append(ennemi)
				ennemi = null
				_menace_suivie = null
	if cible != null and (not is_instance_valid(cible) or not cible.is_inside_tree()):
		cible = null
	if ennemi != null:
		var rayon := float(ennemi.get("rayon")) if ennemi.get("rayon") != null else 0.6
		var centre_cible := ennemi.global_position + Vector3(0, float(ennemi.get("hauteur_cible")) if ennemi.get("hauteur_cible") != null else 0.6, 0)
		objectif = ennemi.global_position
		var plat := Vector3(objectif.x - position.x, 0, objectif.z - position.z)
		visee = (centre_cible - joueur.centre()).normalized()
		var portee := float(joueur.run.arme().get("portee", 2.4))
		var a_distance := String(joueur.run.arme().get("type", "melee")) == "distance"
		if a_distance:
			if plat.length() < 14.0:
				attaque = true
				if plat.length() < 6.0:
					objectif = position - plat.normalized() * 3.0
		else:
			if plat.length() - rayon < portee * 0.85:
				attaque = true
				if ennemi.global_position.y - position.y > 1.6 and joueur.is_on_floor():
					saut = true
			if plat.length() - rayon < 0.6:
				objectif = position
	elif interactif != null and is_instance_valid(interactif):
		objectif = interactif.global_position
		if objectif.distance_to(position) < 1.9:
			_sur_point += delta
			if _minuteur_interaction <= 0.0:
				interagir = true
				_minuteur_interaction = 1.0
			objectif = position
	elif not arrive():
		if _recaler:
			_recaler = false
			var proche := INF
			for k in chemin.size() - 1:
				var d := (chemin[k] as Vector3).distance_to(position)
				if d < proche:
					proche = d
					indice = k
		objectif = chemin[indice]
		if joueur.is_on_floor() and objectif.y - position.y > 1.7:
			for k in range(indice + 1, chemin.size()):
				if absf((chemin[k] as Vector3).y - position.y) < 1.1:
					indice = k
					objectif = chemin[k]
					_sur_point = 0.0
					break
		var chutes := int(Flux.compteur_evenements.get("chute", 0))
		_chutes_serie += maxi(0, chutes - _chutes_vues)
		_chutes_vues = chutes
		if _chutes_serie >= 6:
			_chutes_serie = 0
			joueur.placer(objectif + Vector3(0, 0.4, 0), joueur.rotation.y)
			assistances += 1
			_sur_point = 0.0
			Flux.emettre("robot_assistance", {"point": objectif})
		var plat := Vector2(objectif.x - position.x, objectif.z - position.z).length()
		var au_dessus := position.y - objectif.y
		if plat < 0.9 and (absf(au_dessus) < 1.1 or (joueur.is_on_floor() and au_dessus > 0.0 and au_dessus < 3.0)):
			indice += 1
			_sur_point = 0.0
			_bloque = 0.0
			if not arrive():
				objectif = chemin[indice]
		else:
			_sur_point += delta
			if _sur_point > 14.0:
				joueur.placer(objectif + Vector3(0, 0.4, 0), joueur.rotation.y)
				assistances += 1
				_sur_point = 0.0
				Flux.emettre("robot_assistance", {"point": objectif})
	for z in joueur.get_tree().get_nodes_in_group("zones_danger"):
		var zone := z as ZoneDanger
		if zone == null or zone.cible != "joueur":
			continue
		var ecart := Vector3(position.x - zone.global_position.x, 0, position.z - zone.global_position.z)
		if zone.onde:
			if absf(ecart.length() - zone._rayon_courant) < 2.4 and joueur.is_on_floor():
				saut = true
		elif ecart.length() < zone.rayon + 1.2:
			var fuite := ecart.normalized() if ecart.length() > 0.2 else Vector3(_cote, 0, 0)
			objectif = position + fuite * 4.0
			attaque = false
	var vers := Vector3(objectif.x - position.x, 0, objectif.z - position.z)
	var direction := vers.normalized() if vers.length() > 0.25 else Vector3.ZERO
	if direction != Vector3.ZERO:
		var hauteur := objectif.y - position.y
		if joueur.is_on_floor():
			if hauteur > 0.5 and vers.length() < 4.2:
				saut = true
			elif not _sol(joueur, position + direction * 1.1) and hauteur > -2.5:
				saut = true
			if Vector2(joueur.velocity.x, joueur.velocity.z).length() < 0.6:
				_bloque += delta
				if _bloque > 0.5:
					saut = true
					_esquive = 0.7
					_cote = -_cote
					_bloque = 0.0
			else:
				_bloque = 0.0
		else:
			if joueur.velocity.y < 0.5 and joueur.sauts_restants > 0 and (hauteur > -0.3 or not _sol(joueur, position + direction * 0.8)):
				saut = true
		if _esquive > 0.0:
			direction = (direction + Vector3(-direction.z, 0, direction.x) * _cote * 1.2).normalized()
	var consommable: bool = joueur.run.pv <= joueur.run.pv_max() / 2 and String(joueur.run.equipement["consommable"]) != "" and not ("explosion" in Donnees.dico("consommables").get(String(joueur.run.equipement["consommable"]), {}))
	var front_saut := saut and not _avant_saut
	_avant_saut = saut
	if saut and not front_saut:
		_avant_saut = false
	var yaw := atan2(-visee.x, -visee.z) if attaque else joueur.rotation.y
	return {
		"dir": direction, "course": course, "saut": front_saut, "saut_maintenu": true, "attaque": attaque, "grappin": false,
		"interagir": interagir, "consommable": consommable, "yaw": yaw, "visee": visee, "origine_visee": joueur.centre(),
	}
