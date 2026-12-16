extends SceneTree
func _init():
	for f in ["personnages/erika", "personnages/maria", "personnages/paladin", "personnages/warrok", "personnages/akai", "animations/idle", "animations/running"]:
		var p: String = "res://assets/mixamo/" + String(f) + ".fbx"
		var s := load(p) as PackedScene
		if s == null:
			print(f, " : ECHEC chargement")
			continue
		var n := s.instantiate()
		var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var meshes := n.find_children("*", "MeshInstance3D", true, false)
		var hips := ""
		var hy := 0.0
		if sk:
			for i in sk.get_bone_count():
				if sk.get_bone_name(i).ends_with("Hips"):
					hips = sk.get_bone_name(i)
					hy = sk.get_bone_global_rest(i).origin.y
		var lo := INF
		var hi := -INF
		for m in meshes:
			var a: AABB = m.get_aabb()
			lo = minf(lo, a.position.y)
			hi = maxf(hi, a.end.y)
		print(f, " | squelette=", sk != null, " os=", sk.get_bone_count() if sk else 0, " hanches=", hips, " y=", hy, " | anims=", ap.get_animation_list() if ap else [], " | maillages=", meshes.size(), " h=", lo, "..", hi, " | chemin sk=", n.get_path_to(sk) if sk else "")
		if ap and ap.get_animation_list().size() > 0:
			var a := ap.get_animation(ap.get_animation_list()[0])
			print("   pistes=", a.get_track_count(), " duree=", a.length, " ex=", a.track_get_path(0))
		n.free()
	quit()
