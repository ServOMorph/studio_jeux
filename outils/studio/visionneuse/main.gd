extends Node3D

const REMPLISSAGE := 0.8

var options := {}
var pivot := Node3D.new()
var camera := Camera3D.new()
var lecteur: AnimationPlayer
var triangles := 0
var boite := AABB()
var points := PackedVector3Array()
var echelle := 1.0
var rotation_pas := Vector3i.ZERO
var angle := Vector2(0.6, 0.35)
var distance := 3.0
var cible := Vector3.ZERO
var infos := Label.new()
var liste_animations := OptionButton.new()
var champ_echelle := SpinBox.new()
var panneau: PanelContainer
var environnement := Environment.new()
var repos := {}
var decalage := 0.0


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var egal := argument.find("=")
		if egal > 0:
			options[argument.substr(2, egal - 2)] = argument.substr(egal + 1)
		else:
			options[argument.substr(2)] = ""
	RenderingServer.set_debug_generate_wireframes(true)
	echelle = float(options.get("echelle", "1"))
	var angles: PackedStringArray = str(options.get("rotation", "0,0,0")).split(",")
	if angles.size() == 3:
		rotation_pas = Vector3i(int(angles[0]), int(angles[1]), int(angles[2]))

	var modele := _charger(str(options.get("modele", "")))
	if modele == null:
		printerr("Chargement impossible : ", options.get("modele", ""))
		if options.has("verifier") or options.has("capture"):
			get_tree().quit(2)
			return
		_decor()
		_interface()
		infos.text = "Aperçu non pris en charge pour ce fichier."
		return

	add_child(pivot)
	pivot.add_child(modele)
	_analyser(modele)
	_memoriser(modele)
	if triangles == 0 and options.has("capture") and not options.has("avec-interface"):
		get_tree().quit(4)
		return
	if options.has("verifier"):
		var taille := boite.size
		print("RESULTAT ", JSON.stringify({"triangles": triangles, "animations": _animations(),
			"dimensions": [taille.x, taille.y, taille.z]}))
		if options.has("enregistrer") and options.has("reglages"):
			_enregistrer()
		get_tree().quit(0)
		return

	_decor()
	_appliquer()
	if not options.has("capture") or options.has("avec-interface"):
		_interface()
	_cadrer()
	if options.has("capture"):
		_capturer()


func _charger(chemin: String) -> Node:
	if not FileAccess.file_exists(chemin):
		return null
	var document: GLTFDocument = FBXDocument.new() if chemin.get_extension().to_lower() == "fbx" else GLTFDocument.new()
	var etat: GLTFState = FBXState.new() if chemin.get_extension().to_lower() == "fbx" else GLTFState.new()
	var erreur := _lire_gltf(document, etat, chemin) if chemin.get_extension().to_lower() == "gltf" else document.append_from_file(chemin, etat)
	if erreur != OK:
		return null
	return document.generate_scene(etat)


# Les fichiers lies sont embarques en memoire : lus depuis leur dossier, Godot chercherait le cache
# d'import du projet d'origine (fichiers .import voisins) et signalerait des textures introuvables.
func _lire_gltf(document: GLTFDocument, etat: GLTFState, chemin: String) -> Error:
	var contenu = JSON.parse_string(FileAccess.get_file_as_string(chemin))
	if not contenu is Dictionary:
		return ERR_PARSE_ERROR
	var types := {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}
	for cle in ["buffers", "images"]:
		for element in contenu.get(cle, []):
			var uri := str(element.get("uri", ""))
			if uri.is_empty() or uri.begins_with("data:"):
				continue
			var octets := FileAccess.get_file_as_bytes(chemin.get_base_dir().path_join(uri.uri_decode()))
			if octets.is_empty():
				continue
			var nature: String = types.get(uri.get_extension().to_lower(), "application/octet-stream")
			element["uri"] = "data:%s;base64,%s" % [nature, Marshalls.raw_to_base64(octets)]
	return document.append_from_buffer(JSON.stringify(contenu).to_utf8_buffer(), "", etat)


func _analyser(modele: Node) -> void:
	var a_voir: Array[Node] = [modele]
	while not a_voir.is_empty():
		var noeud: Node = a_voir.pop_back()
		a_voir.append_array(noeud.get_children())
		if noeud is AnimationPlayer and lecteur == null:
			lecteur = noeud
		var maillage: Mesh = null
		if noeud is MeshInstance3D:
			maillage = noeud.mesh
		elif noeud is ImporterMeshInstance3D and noeud.mesh != null:
			maillage = noeud.mesh.get_mesh()
			var instance := MeshInstance3D.new()
			instance.mesh = maillage
			noeud.add_child(instance)
		if maillage == null:
			continue
		for surface in maillage.get_surface_count():
			var tableaux := maillage.surface_get_arrays(surface)
			var indices = tableaux[Mesh.ARRAY_INDEX]
			if indices != null and indices.size() > 0:
				triangles += indices.size() / 3
			elif tableaux[Mesh.ARRAY_VERTEX] != null:
				triangles += tableaux[Mesh.ARRAY_VERTEX].size() / 3
			_ajouter_points(noeud, modele, tableaux)
	if points.is_empty():
		return
	boite = AABB(points[0], Vector3.ZERO)
	for point in points:
		boite = boite.expand(point)


func _ajouter_points(noeud: Node3D, racine: Node, tableaux: Array) -> void:
	if tableaux[Mesh.ARRAY_VERTEX] == null:
		return
	var sommets: PackedVector3Array = tableaux[Mesh.ARRAY_VERTEX]
	var repere := _vers_racine(noeud, racine)
	var os_poses: Array[Transform3D] = []
	if noeud is MeshInstance3D and noeud.skin != null and tableaux[Mesh.ARRAY_BONES] != null:
		var squelette := noeud.get_node_or_null(noeud.skeleton) as Skeleton3D
		if squelette != null:
			var base := _vers_racine(squelette, racine)
			for liaison in noeud.skin.get_bind_count():
				var indice: int = noeud.skin.get_bind_bone(liaison)
				if indice < 0:
					indice = squelette.find_bone(noeud.skin.get_bind_name(liaison))
				var pose := squelette.get_bone_global_pose(indice) if indice >= 0 else Transform3D.IDENTITY
				os_poses.append(base * pose * noeud.skin.get_bind_pose(liaison))
	if os_poses.is_empty():
		for sommet in sommets:
			points.append(repere * sommet)
		return
	var liens: PackedInt32Array = tableaux[Mesh.ARRAY_BONES]
	var poids: PackedFloat32Array = tableaux[Mesh.ARRAY_WEIGHTS]
	var par_sommet := liens.size() / sommets.size()
	for s in sommets.size():
		var somme := Vector3.ZERO
		var total := 0.0
		for i in par_sommet:
			var part := poids[s * par_sommet + i]
			if part > 0.0:
				somme += (os_poses[liens[s * par_sommet + i]] * sommets[s]) * part
				total += part
		points.append(somme / total if total > 0.0 else repere * sommets[s])


func _vers_racine(noeud: Node, racine: Node) -> Transform3D:
	var resultat := Transform3D.IDENTITY
	var courant := noeud
	while courant != null:
		if courant is Node3D:
			resultat = courant.transform * resultat
		if courant == racine:
			break
		courant = courant.get_parent()
	return resultat


func _animations() -> Array:
	return Array(lecteur.get_animation_list()) if lecteur != null else []


func _decor() -> void:
	environnement.background_mode = Environment.BG_COLOR
	environnement.background_color = Color("#22344f")
	environnement.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environnement.ambient_light_color = Color("#8a93a8")
	var monde := WorldEnvironment.new()
	monde.environment = environnement
	add_child(monde)
	for direction in [Vector3(-45, 35, 0), Vector3(-20, -140, 0)]:
		var lampe := DirectionalLight3D.new()
		lampe.rotation_degrees = direction
		lampe.light_energy = 1.1
		add_child(lampe)
	add_child(camera)


func _appliquer() -> void:
	pivot.scale = Vector3.ONE * echelle
	pivot.rotation_degrees = Vector3(rotation_pas)
	_decrire()


func _decrire() -> void:
	if triangles == 0:
		var nature := "Animation seule" if not _animations().is_empty() else "Sans géométrie"
		infos.text = "%s\n%s : ce fichier ne contient pas de géométrie, rien à afficher.\nAnimations : %d" % [
			str(options.get("modele", "")).get_file(), nature, _animations().size()]
		return
	var taille := (Transform3D(pivot.basis, Vector3.ZERO) * boite).size
	infos.text = "%s\n%d triangles\nDimensions : %.3f x %.3f x %.3f m\nAnimations : %d\nÉchelle : %s   Rotation : %s" % [
		str(options.get("modele", "")).get_file(), triangles, taille.x, taille.y, taille.z,
		_animations().size(), echelle, rotation_pas]


func _cadrer() -> void:
	if points.is_empty():
		_placer_camera()
		return
	var repere := Transform3D(pivot.basis, Vector3.ZERO)
	var centre := (repere * boite).get_center()
	var vers_camera := _direction()
	var droite := Vector3.UP.cross(vers_camera).normalized()
	var haut := vers_camera.cross(droite)
	var taille_vue := get_viewport().get_visible_rect().size
	var pente_y := tan(deg_to_rad(camera.fov) / 2.0) * REMPLISSAGE
	var demi_x := tan(deg_to_rad(camera.fov) / 2.0) * taille_vue.x / taille_vue.y
	var occupe := 0.0
	if panneau != null:
		occupe = clampf((panneau.position.x + panneau.get_combined_minimum_size().x + 12.0) / taille_vue.x, 0.0, 0.6)
	var milieu := demi_x * occupe
	var pente_x := demi_x * (1.0 - occupe) * REMPLISSAGE
	var bords := [-INF, -INF, -INF, -INF]
	for point in points:
		var relatif := repere * point - centre
		var x := relatif.dot(droite)
		var y := relatif.dot(haut)
		var profondeur := -relatif.dot(vers_camera)
		bords[0] = maxf(bords[0], x - (milieu + pente_x) * profondeur)
		bords[1] = maxf(bords[1], -x + (milieu - pente_x) * profondeur)
		bords[2] = maxf(bords[2], y - pente_y * profondeur)
		bords[3] = maxf(bords[3], -y - pente_y * profondeur)
	distance = maxf(maxf((bords[0] + bords[1]) / (2.0 * pente_x), (bords[2] + bords[3]) / (2.0 * pente_y)), 0.001)
	cible = centre + droite * (bords[0] - bords[1]) / 2.0 + haut * (bords[2] - bords[3]) / 2.0
	decalage = milieu
	camera.near = distance / 200.0
	camera.far = distance * 50.0
	_placer_camera()


func _direction() -> Vector3:
	return Vector3(sin(angle.x) * cos(angle.y), sin(angle.y), cos(angle.x) * cos(angle.y))


func _placer_camera() -> void:
	camera.position = cible + _direction() * distance
	camera.look_at(cible)
	camera.h_offset = -decalage * distance


func _bouton(boite_boutons: Container, texte: String, action: Callable) -> void:
	var bouton := Button.new()
	bouton.text = texte
	bouton.pressed.connect(action)
	boite_boutons.add_child(bouton)


func _ligne(parent: Container) -> HBoxContainer:
	var ligne := HBoxContainer.new()
	parent.add_child(ligne)
	return ligne


func _memoriser(noeud: Node) -> void:
	if noeud is Skeleton3D:
		var poses := []
		for i in noeud.get_bone_count():
			poses.append([noeud.get_bone_pose_position(i), noeud.get_bone_pose_rotation(i), noeud.get_bone_pose_scale(i)])
		repos[noeud] = [noeud.transform, poses]
	elif noeud is MeshInstance3D:
		var formes := []
		for i in noeud.get_blend_shape_count():
			formes.append(noeud.get_blend_shape_value(i))
		repos[noeud] = [noeud.transform, formes]
	elif noeud is Node3D:
		repos[noeud] = [noeud.transform, []]
	for enfant in noeud.get_children():
		_memoriser(enfant)


func _reposer() -> void:
	for noeud in repos:
		noeud.transform = repos[noeud][0]
		var valeurs: Array = repos[noeud][1]
		for i in valeurs.size():
			if noeud is Skeleton3D:
				noeud.set_bone_pose_position(i, valeurs[i][0])
				noeud.set_bone_pose_rotation(i, valeurs[i][1])
				noeud.set_bone_pose_scale(i, valeurs[i][2])
			else:
				noeud.set_blend_shape_value(i, valeurs[i])


func _arreter() -> void:
	if lecteur != null:
		lecteur.stop()
	_reposer()


func _afficher(choix: int) -> void:
	get_viewport().debug_draw = [Viewport.DEBUG_DRAW_DISABLED, Viewport.DEBUG_DRAW_WIREFRAME,
		Viewport.DEBUG_DRAW_UNSHADED, Viewport.DEBUG_DRAW_LIGHTING][choix]
	var clair: StandardMaterial3D = null
	if choix == 1:
		clair = StandardMaterial3D.new()
		clair.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		clair.albedo_color = Color("#f4e3b5")
	for maillage in pivot.find_children("*", "MeshInstance3D", true, false):
		maillage.material_override = clair


func _interface() -> void:
	var calque := CanvasLayer.new()
	add_child(calque)
	panneau = PanelContainer.new()
	panneau.position = Vector2(12, 12)
	calque.add_child(panneau)
	var colonne := VBoxContainer.new()
	panneau.add_child(colonne)
	colonne.add_child(infos)

	var animations := _ligne(colonne)
	for nom in _animations():
		liste_animations.add_item(nom)
	liste_animations.disabled = liste_animations.item_count == 0
	animations.add_child(liste_animations)
	_bouton(animations, "Lire", _lire)
	_bouton(animations, "Arrêter", _arreter)
	for bouton in animations.get_children():
		if bouton is Button:
			bouton.disabled = liste_animations.item_count == 0

	var reglage := _ligne(colonne)
	var etiquette := Label.new()
	etiquette.text = "Échelle"
	reglage.add_child(etiquette)
	champ_echelle.min_value = 0.001
	champ_echelle.max_value = 1000.0
	champ_echelle.step = 0.001
	champ_echelle.value = echelle
	champ_echelle.value_changed.connect(func(valeur: float) -> void:
		echelle = valeur
		_appliquer()
		_cadrer())
	reglage.add_child(champ_echelle)

	var rotations := _ligne(colonne)
	for axe in 3:
		_bouton(rotations, "Tourner %s 90°" % ["X", "Y", "Z"][axe], func() -> void:
			rotation_pas[axe] = (rotation_pas[axe] + 90) % 360
			_appliquer()
			_cadrer())

	var affichage := OptionButton.new()
	for nom in ["Matériaux d'origine", "Fil de fer", "Sans éclairage", "Éclairage seul"]:
		affichage.add_item(nom)
	affichage.item_selected.connect(_afficher)
	colonne.add_child(affichage)
	if options.has("reglages"):
		_bouton(colonne, "Enregistrer échelle et rotation dans le studio", _enregistrer)
	var aide := Label.new()
	aide.text = "Glisser : tourner autour. Molette : approcher."
	colonne.add_child(aide)
	_decrire()


func _lire() -> void:
	if lecteur == null or liste_animations.selected < 0:
		return
	var nom := liste_animations.get_item_text(liste_animations.selected)
	_arreter()
	lecteur.get_animation(nom).loop_mode = Animation.LOOP_LINEAR
	lecteur.play(nom)


func _enregistrer() -> void:
	var chemin := str(options["reglages"])
	var tous := {}
	if FileAccess.file_exists(chemin):
		var lu = JSON.parse_string(FileAccess.get_file_as_string(chemin))
		if not lu is Dictionary:
			infos.text += "\nRéglages illisibles : rien n'a été écrit."
			return
		tous = lu
	tous[str(options.get("cle", ""))] = {"echelle": echelle, "rotation": [rotation_pas.x, rotation_pas.y, rotation_pas.z]}
	var fichier := FileAccess.open(chemin, FileAccess.WRITE)
	if fichier == null:
		infos.text += "\nEnregistrement impossible."
		return
	fichier.store_string(JSON.stringify(tous, "\t"))
	fichier.close()
	_decrire()
	infos.text += "\nRéglage enregistré."


func _capturer() -> void:
	for i in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var erreur := get_viewport().get_texture().get_image().save_png(str(options["capture"]))
	get_tree().quit(0 if erreur == OK else 3)


func _unhandled_input(evenement: InputEvent) -> void:
	if evenement is InputEventMouseMotion and evenement.button_mask & MOUSE_BUTTON_MASK_LEFT:
		angle.x -= evenement.relative.x * 0.01
		angle.y = clampf(angle.y + evenement.relative.y * 0.01, -1.5, 1.5)
		_placer_camera()
	elif evenement is InputEventMouseButton and evenement.pressed:
		if evenement.button_index == MOUSE_BUTTON_WHEEL_UP:
			distance *= 0.9
			_placer_camera()
		elif evenement.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distance *= 1.1
			_placer_camera()
