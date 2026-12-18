extends Node

var scene: Node
var dossier := ""


func _ready() -> void:
	dossier = OS.get_environment("PILOTE_DOSSIER")
	var nom := OS.get_environment("PILOTE_NOM")
	await _attendre(20)
	scene = get_tree().current_scene
	await _etat(nom + "_0_depart")
	var mode := OS.get_environment("PILOTE_SIMPLE")
	if mode == "pose":
		for i in [1, 0, 1]:
			scene.liste_animations.select(i)
			await _clic(_bouton("Lire"))
			await _attendre(30)
			await _etat("%s_pose%d_%d" % [nom, i, get_tree().get_frame()])
		await _clic(_bouton("Arrêter"))
		await _etat(nom + "_posez")
		get_tree().quit()
		return
	if mode == "cadre":
		var aff := _option("Fil de fer")
		aff.select(1)
		aff.item_selected.emit(1)
		await _etat(nom + "_fil")
		aff.select(0)
		aff.item_selected.emit(0)
		await _etat(nom + "_normal")
		for i in 3:
			await _clic(_bouton("Tourner Y 90°"))
			await _etat("%s_rot%d" % [nom, i])
		scene.champ_echelle.value = 2.0
		await _clic(_bouton("Enregistrer échelle et rotation dans le studio"))
		await _etat(nom + "_enreg")
		print("LIRE desactive ", _bouton("Lire").disabled)
		get_tree().quit()
		return
	await _glisser(Vector2(700, 400), Vector2(150, 40))
	await _etat(nom + "_1_orbite")
	for i in 4:
		await _molette(MOUSE_BUTTON_WHEEL_UP)
	await _etat(nom + "_2_molette_avant")
	for i in 4:
		await _molette(MOUSE_BUTTON_WHEEL_DOWN)
	await _etat(nom + "_3_molette_arriere")
	for axe in ["X", "Y", "Z"]:
		await _clic(_bouton("Tourner %s 90°" % axe))
		await _etat(nom + "_4_rotation_" + axe)
	for axe in ["X", "Y", "Z"]:
		for i in 3:
			await _clic(_bouton("Tourner %s 90°" % axe))
	await _etat(nom + "_5_rotation_retour")
	for valeur in [2.0, 0.001, 1000.0, 1.0]:
		scene.champ_echelle.value = valeur
		await _attendre(4)
		await _etat("%s_6_echelle_%s" % [nom, valeur])
	var affichage := _option("Fil de fer")
	for i in [1, 2, 3, 0]:
		affichage.select(i)
		affichage.item_selected.emit(i)
		await _attendre(4)
		await _etat("%s_7_affichage_%d" % [nom, i])
	if scene.lecteur != null:
		print("ANIMATIONS ", scene.lecteur.get_animation_list())
		for i in [1, 0, 1]:
			scene.liste_animations.select(i)
			await _clic(_bouton("Lire"))
			var a: String = scene.lecteur.current_animation
			var duree: float = scene.lecteur.get_animation(a).length
			await get_tree().create_timer(0.4).timeout
			var p1: float = scene.lecteur.current_animation_position
			await _photo("%s_8_anim%d_a" % [nom, i])
			await get_tree().create_timer(duree + 0.3).timeout
			print("ANIM ", a, " duree ", duree, " pos ", p1, " puis ", scene.lecteur.current_animation_position, " encore ", scene.lecteur.is_playing())
			await _photo("%s_8_anim%d_b" % [nom, i])
		await _clic(_bouton("Arrêter"))
		print("APRES ARRET en lecture ", scene.lecteur.is_playing())
	get_tree().quit()


func _attendre(images: int) -> void:
	for i in images:
		await get_tree().process_frame


func _envoyer(e: InputEvent) -> void:
	get_viewport().push_input(e)
	await _attendre(2)


func _bouton_souris(indice: int, position: Vector2, appuye: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = indice
	e.position = position
	e.global_position = position
	e.pressed = appuye
	await _envoyer(e)


func _glisser(depart: Vector2, total: Vector2) -> void:
	await _bouton_souris(MOUSE_BUTTON_LEFT, depart, true)
	for i in 10:
		var e := InputEventMouseMotion.new()
		e.position = depart + total * (i + 1) / 10.0
		e.global_position = e.position
		e.relative = total / 10.0
		e.button_mask = MOUSE_BUTTON_MASK_LEFT
		await _envoyer(e)
	await _bouton_souris(MOUSE_BUTTON_LEFT, depart + total, false)


func _molette(indice: int) -> void:
	await _bouton_souris(indice, Vector2(700, 400), true)
	await _bouton_souris(indice, Vector2(700, 400), false)


func _clic(c: Control) -> void:
	var p := c.get_global_rect().get_center()
	var m := InputEventMouseMotion.new()
	m.position = p
	m.global_position = p
	await _envoyer(m)
	await _bouton_souris(MOUSE_BUTTON_LEFT, p, true)
	await _bouton_souris(MOUSE_BUTTON_LEFT, p, false)


func _bouton(texte: String) -> Button:
	for b in scene.find_children("*", "Button", true, false):
		if b.text == texte:
			return b
	return null


func _option(premier: String) -> OptionButton:
	for b in scene.find_children("*", "OptionButton", true, false):
		for i in b.item_count:
			if b.get_item_text(i) == premier:
				return b
	return null


func _photo(nom: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dossier + "/" + nom + ".png")


func _etat(nom: String) -> void:
	await _attendre(3)
	var panneau: Control = scene.infos.get_parent().get_parent()
	var caisse: AABB = Transform3D(scene.pivot.basis, Vector3.ZERO) * scene.boite
	var min_x := INF
	var masques := 0
	var hors := 0
	var vue := get_viewport().get_visible_rect()
	for point in scene.points:
		var e: Vector2 = scene.camera.unproject_position(scene.pivot.basis * point)
		if panneau.get_global_rect().has_point(e):
			masques += 1
		if not vue.has_point(e):
			hors += 1
		min_x = minf(min_x, e.x)
	print("ETAT ", nom, " angle ", scene.angle.snapped(Vector2(0.01, 0.01)), " dist %.4f" % scene.distance,
		" debug ", get_viewport().debug_draw, " minx %d" % min_x, " masques %d/%d" % [masques, scene.points.size()], " hors %d" % hors,
		" | ", scene.infos.text.replace("\n", " ; "))
	await _photo(nom)
