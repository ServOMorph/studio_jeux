extends RefCounted

const Store := preload("../retours_store.gd")
const PanneauRetours := preload("../panneau_retours.gd")

func run() -> Array:
	var results: Array = []
	var stamp := Time.get_ticks_usec()
	var path := "user://test_retours_%d.json" % stamp
	_remove(path)

	var store = Store.new(path)
	_add(results, "aucun retour au depart", store.get_notes().is_empty() and store.active_count() == 0)
	_add(results, "retour vide refuse", store.add_note("   ").is_empty() and not FileAccess.file_exists(path))
	var long_text := "Le personnage reste bloque derriere le decor pendant le niveau 10 sans jamais en sortir"
	var first: String = store.add_note("  " + long_text + "  ")
	var note: Dictionary = store.get_note(first)
	_add(results, "retour cree avec statut nouveau, titre tronque a 64 et premier message", not first.is_empty() and note["status"] == "new" and str(note["title"]).length() == 64 and note["content"] == long_text and (note["messages"] as Array).size() == 1)
	_add(results, "reponse de l'agent ajoutee avec changement de statut", store.add_message(first, "assistant", "Cause trouvee, correctif applique.", "waiting_validation") and store.get_note(first)["status"] == "waiting_validation" and (store.get_note(first)["messages"] as Array).size() == 2)
	_add(results, "role inconnu, message vide et statut invalide refuses", not store.add_message(first, "inconnu", "x") and not store.add_message(first, "user", "  ") and not store.add_message(first, "user", "x", "termine") and not store.set_status(first, "termine"))
	_add(results, "fil inexistant refuse", not store.add_message("absent", "user", "x") and not store.set_status("absent", "resolved") and not store.rename_note("absent", "x"))
	_add(results, "titre renomme et tronque", store.rename_note(first, "Personnage coince sur le decor".rpad(80, ".")) and str(store.get_note(first)["title"]).length() == 64 and str(store.get_note(first)["title"]).begins_with("Personnage coince"))
	var second: String = store.add_note("Le radar clignote")
	_add(results, "deux fils actifs, puis un seul apres validation", store.active_count() == 2 and store.set_status(first, "resolved") and store.active_count() == 1)
	_add(results, "retours persistes sur disque", Store.new(path).get_note(second)["content"] == "Le radar clignote")
	_add(results, "statuts traduits et repartition des listes", Store.status_name("waiting_validation") == "à valider" and Store.is_awaiting_player("blocked") and not Store.is_awaiting_player("in_analysis"))

	var legacy_path := "user://test_retours_anciens_%d.json" % stamp
	var file := FileAccess.open(legacy_path, FileAccess.WRITE)
	file.store_string(JSON.stringify([{"content": "Ancien retour", "status": "bizarre"}, {"content": "  "}, 12]))
	file.close()
	var legacy: Array = Store.new(legacy_path).get_notes()
	_add(results, "fichier ancien ou abime normalise", legacy.size() == 1 and legacy[0]["id"] == "ancien_0" and legacy[0]["status"] == "new" and legacy[0]["title"] == "Ancien retour" and (legacy[0]["messages"] as Array).size() == 1)
	file = FileAccess.open(legacy_path, FileAccess.WRITE)
	file.store_string("{pas du json")
	file.close()
	_add(results, "fichier illisible traite comme vide", Store.new(legacy_path).get_notes().is_empty())
	_remove(legacy_path)

	await _panel_tests(results, path, second)

	_remove(path)
	_add(results, "fichiers de test supprimes", not FileAccess.file_exists(path) and not FileAccess.file_exists(legacy_path))
	return results

func _panel_tests(results: Array, path: String, existing_id: String) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var panel := PanneauRetours.new()
	panel.store = Store.new(path)
	tree.root.add_child(panel)
	await tree.process_frame
	_add(results, "panneau : fil actif liste dans Nouveaux et en analyse", panel.open_list.item_count == 1 and panel.waiting_list.item_count == 0 and panel.open_list.get_item_text(0).begins_with("[nouveau]"))
	panel.note_input.text = "   "
	_add(results, "panneau : enregistrement vide refuse", not panel.save_note() and panel.store.active_count() == 1)
	panel.note_input.text = "Le son des tirs sature"
	var saved: bool = panel.save_note()
	_add(results, "panneau : retour enregistre, champ vide et fil selectionne", saved and panel.note_input.text.is_empty() and panel.store.active_count() == 2 and panel.store.get_note(panel.selected_id)["content"] == "Le son des tirs sature")
	panel.store.add_message(existing_id, "assistant", "Corrige, a [b]verifier[/b].", "waiting_validation")
	panel.selected_id = existing_id
	panel.refresh()
	_add(results, "panneau : fil a valider dans la seconde liste, reponse de l'agent affichee sans balise interpretee", panel.waiting_list.item_count == 1 and panel.open_list.item_count == 1 and panel.thread_view.get_parsed_text().contains("Agent : Corrige, a [b]verifier[/b]."))
	panel.reply_input.text = "Toujours present"
	_add(results, "panneau : reponse du joueur remet le fil en analyse", panel.save_reply() and panel.store.get_note(existing_id)["status"] == "in_analysis" and panel.reply_input.text.is_empty())
	_add(results, "panneau : validation retire le fil des listes", panel.validate_selected() and panel.selected_id.is_empty() and panel.open_list.item_count + panel.waiting_list.item_count == 1 and panel.store.get_note(existing_id)["status"] == "resolved")
	panel.selected_id = ""
	_add(results, "panneau : reponse et validation sans fil selectionne refusees", not panel.save_reply() and not panel.validate_selected())
	panel.note_input.text = ""
	var before: int = panel.store.get_notes().size()
	_add(results, "panneau : capture rattachee a un nouveau retour", panel.attach_capture("user://retours_captures/essai.png", true) and panel.store.get_notes().size() == before + 1 and str(panel.store.get_note(panel.selected_id)["messages"][-1]["content"]).ends_with("essai.png") and panel.store.get_note(panel.selected_id)["status"] == "in_analysis")
	panel.selected_id = ""
	_add(results, "panneau : capture vers fil selectionne refusee sans selection", not panel.attach_capture("user://retours_captures/essai.png", false))
	var closed := [false]
	panel.closed.connect(func() -> void: closed[0] = true)
	panel.close_button.pressed.emit()
	_add(results, "panneau : bouton Retour emet la fermeture", closed[0])
	panel.free()

func _remove(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))

func _add(results: Array, test_name: String, condition: bool, detail: String = "") -> void:
	results.append({"name": test_name, "ok": condition, "detail": "" if condition else (detail if not detail.is_empty() else "condition fausse")})
