class_name SkinMixamo
extends Node3D

const DOSSIER := "res://assets/mixamo/"
const CLIPS := {
	"idle": ["idle", true],
	"marche": ["walking", true],
	"course": ["running", true],
	"saut": ["jumping_up", false],
	"poing1": ["punching", false],
	"poing2": ["hook_punch", false],
	"parade": ["standing_block_idle", true],
	"roulade": ["stand_to_roll", false],
	"arc_bander": ["standing_draw_arrow", false],
	"arc_tir": ["standing_aim_recoil", false],
	"touche": ["hit_reaction", false],
	"mort": ["dying", false],
	"victoire": ["victory", false],
	"ulti_epee": ["great_sword_slash", false],
	"ulti_tourbillon": ["hurricane_kick", false],
	"ulti_rugissement": ["mutant_roaring", false],
	"ulti_coup_volant": ["flying_kick", false],
	"ulti_magie": ["standing_2h_magic_attack_01", false],
}
const DEPLACEMENT_CONSERVE := ["mort"]
const TAILLES := {"erika": 1.72, "paladin": 1.86, "maria": 1.74, "warrok": 2.15, "akai": 1.8}

static var _bibliotheques := {}

var lecteur: AnimationPlayer
var squelette: Skeleton3D
var courante := ""
var hauteur := 1.8

static func chemin_modele(perso: String) -> String:
	return DOSSIER + "personnages/" + perso + ".fbx"

static func disponible(perso: String) -> bool:
	return ResourceLoader.exists(chemin_modele(perso), "PackedScene")

func construire(perso: String) -> bool:
	if not disponible(perso):
		return false
	var scene := load(chemin_modele(perso)) as PackedScene
	if scene == null:
		return false
	var modele := scene.instantiate() as Node3D
	squelette = modele.find_child("Skeleton3D", true, false) as Skeleton3D
	if squelette == null:
		modele.free()
		return false
	lecteur = modele.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if lecteur == null:
		lecteur = AnimationPlayer.new()
		lecteur.name = "AnimationPlayer"
		modele.add_child(lecteur)
	for nom in lecteur.get_animation_library_list():
		lecteur.remove_animation_library(nom)
	var bibliotheque := _bibliotheque(perso, squelette)
	lecteur.add_animation_library(&"", bibliotheque)
	lecteur.playback_default_blend_time = 0.15
	var bas := INF
	var haut := -INF
	for noeud in modele.find_children("*", "MeshInstance3D", true, false):
		var boite: AABB = (noeud as MeshInstance3D).get_aabb()
		bas = minf(bas, boite.position.y)
		haut = maxf(haut, boite.end.y)
	hauteur = float(TAILLES.get(perso, 1.8))
	if haut > bas:
		var facteur := hauteur / maxf(haut - bas, 0.1)
		modele.scale = Vector3.ONE * facteur
		modele.position.y = -bas * facteur
	modele.rotation.y = PI
	add_child(modele)
	jouer("idle")
	return true

func jouer(nom: String, relancer: bool = false, vitesse: float = 1.0) -> void:
	if lecteur == null or not lecteur.has_animation(nom):
		return
	lecteur.speed_scale = vitesse
	if nom == courante and not relancer:
		return
	courante = nom
	if relancer:
		lecteur.stop()
	lecteur.play(nom)

func duree(nom: String) -> float:
	if lecteur == null or not lecteur.has_animation(nom):
		return 0.0
	return lecteur.get_animation(nom).length

static func _bibliotheque(perso: String, cible: Skeleton3D) -> AnimationLibrary:
	if _bibliotheques.has(perso):
		return _bibliotheques[perso]
	var prefixe := "mixamorig_"
	for i in cible.get_bone_count():
		var os := cible.get_bone_name(i)
		if os.ends_with("Hips"):
			prefixe = os.trim_suffix("Hips")
			break
	var hanches := cible.find_bone(prefixe + "Hips")
	var hauteur_hanches := cible.get_bone_global_rest(maxi(hanches, 0)).origin.y
	var bibliotheque := AnimationLibrary.new()
	for nom in CLIPS:
		var fichier: String = DOSSIER + "animations/" + String(CLIPS[nom][0]) + ".fbx"
		if not ResourceLoader.exists(fichier, "PackedScene"):
			continue
		var source := (load(fichier) as PackedScene).instantiate()
		var lecteur_source := source.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var squelette_source := source.find_child("Skeleton3D", true, false) as Skeleton3D
		if lecteur_source != null and squelette_source != null and not lecteur_source.get_animation_list().is_empty():
			var nom_source: String = "mixamo_com" if lecteur_source.has_animation("mixamo_com") else String(lecteur_source.get_animation_list()[0])
			var animation := lecteur_source.get_animation(nom_source).duplicate(true) as Animation
			_adapter(animation, String(nom), bool(CLIPS[nom][1]), cible, prefixe, hauteur_hanches, squelette_source)
			bibliotheque.add_animation(StringName(nom), animation)
		source.free()
	_bibliotheques[perso] = bibliotheque
	return bibliotheque

static func _adapter(animation: Animation, nom: String, boucle: bool, cible: Skeleton3D, prefixe: String, hauteur_hanches: float, source: Skeleton3D) -> void:
	animation.loop_mode = Animation.LOOP_LINEAR if boucle else Animation.LOOP_NONE
	for index in range(animation.get_track_count() - 1, -1, -1):
		var piste := String(animation.track_get_path(index))
		var os_source := piste.get_slice(":", 1)
		var os := prefixe + os_source.substr(os_source.find("_") + 1)
		var genre := animation.track_get_type(index)
		if cible.find_bone(os) < 0 or genre == Animation.TYPE_SCALE_3D or animation.track_get_key_count(index) == 0:
			animation.remove_track(index)
			continue
		animation.track_set_path(index, NodePath("Skeleton3D:" + os))
		if genre != Animation.TYPE_POSITION_3D:
			continue
		if not os.ends_with("Hips"):
			animation.remove_track(index)
			continue
		var index_source := source.find_bone(os_source)
		var rapport := 1.0
		if index_source >= 0 and source.get_bone_global_rest(index_source).origin.y > 0.01:
			rapport = hauteur_hanches / source.get_bone_global_rest(index_source).origin.y
		var nombre := animation.track_get_key_count(index)
		var premier: Vector3 = animation.track_get_key_value(index, 0)
		for cle in nombre:
			var valeur: Vector3 = animation.track_get_key_value(index, cle)
			if not nom in DEPLACEMENT_CONSERVE:
				valeur = Vector3(premier.x, valeur.y, premier.z)
			animation.track_set_key_value(index, cle, valeur * rapport)
