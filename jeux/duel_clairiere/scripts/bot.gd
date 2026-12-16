class_name Bot
extends RefCounted

var _horloge := 0.0
var _prochain_poing := 0.0
var _charge := 0.0
var _alea := RandomNumberGenerator.new()
var _parade_jusqua := 0.0

func lire(joueur: Joueur, delta: float) -> Dictionary:
	_horloge += delta
	var i := {"dir": Vector3.ZERO, "course": false, "saut": false, "poing": false, "arc_maintenu": false, "parade": false, "esquive": false, "ulti": false, "yaw": joueur.rotation.y, "visee": joueur.avant()}
	var adversaire: Joueur = joueur.arene.call("adversaire_de", joueur)
	if joueur.stats.arbres_frappes < 3:
		var arbre: Vector3 = joueur.arene.call("position_arbre_le_plus_proche", joueur.global_position)
		_viser(i, joueur, arbre)
		if _distance(joueur, arbre) > 1.7:
			i["dir"] = _vers(joueur, arbre)
			i["course"] = true
		else:
			_frapper(i)
		return i
	if adversaire == null:
		return i
	var cible := adversaire.global_position
	var distance := _distance(joueur, cible)
	_viser(i, joueur, cible)
	if joueur.tirs < 3:
		var temps := distance / Regles.FLECHE_VITESSE
		var point := cible + Vector3(0.0, 1.0 + 0.5 * Regles.FLECHE_GRAVITE * temps * temps, 0.0)
		i["visee"] = (point - (joueur.global_position + Vector3(0.0, 1.4, 0.0))).normalized()
		_charge += delta
		if _charge < Regles.ARC_TEMPS_CHARGE + 0.15:
			i["arc_maintenu"] = true
		else:
			_charge = 0.0
		return i
	if joueur.stats.ulti_pret() and (distance < 3.0 or joueur.perso == "erika" or (joueur.perso == "akai" and distance < 8.0)):
		i["ulti"] = true
		return i
	if distance > 1.7:
		i["dir"] = _vers(joueur, cible)
		i["course"] = distance > 5.0
	else:
		if _horloge > _parade_jusqua and _alea.randf() < 0.004:
			_parade_jusqua = _horloge + 0.6
		if _horloge < _parade_jusqua:
			i["parade"] = true
		else:
			_frapper(i)
	return i

func _frapper(i: Dictionary) -> void:
	if _horloge >= _prochain_poing:
		_prochain_poing = _horloge + 0.75
		i["poing"] = true

func _vers(joueur: Joueur, point: Vector3) -> Vector3:
	var v := point - joueur.global_position
	v.y = 0.0
	return v.normalized()

func _distance(joueur: Joueur, point: Vector3) -> float:
	return Vector2(point.x - joueur.global_position.x, point.z - joueur.global_position.z).length()

func _viser(i: Dictionary, joueur: Joueur, point: Vector3) -> void:
	var v := _vers(joueur, point)
	i["yaw"] = atan2(-v.x, -v.z)
	i["visee"] = v
