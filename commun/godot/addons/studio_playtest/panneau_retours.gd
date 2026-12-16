extends PanelContainer

const Store := preload("retours_store.gd")

signal closed

const CAPTURE_DIR := "user://studio_playtest/retours_captures"
const BUTTON_FONT_SIZE := 20

var store = Store.new()
var capture_layer: CanvasLayer
var close_button: Button
var note_input: TextEdit
var reply_input: TextEdit
var status_label: Label
var capture_target: OptionButton
var open_list: ItemList
var waiting_list: ItemList
var thread_view: RichTextLabel
var selected_id := ""

func _ready() -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.03, 0.04, 0.06, 0.94)
	style.border_color = Color(1, 1, 1, 0.09)
	style.set_border_width_all(1)
	style.set_corner_radius_all(18)
	style.shadow_color = Color(0, 0, 0, 0.6)
	style.shadow_size = 28
	style.set_content_margin_all(24)
	add_theme_stylebox_override("panel", style)
	custom_minimum_size = Vector2(680, 0)
	var outer := VBoxContainer.new()
	outer.add_theme_constant_override("separation", 12)
	add_child(outer)
	var title := Label.new()
	title.text = "Retours"
	title.add_theme_font_size_override("font_size", 30)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	outer.add_child(title)
	var help := Label.new()
	help.text = "Partie en pause. Décrivez un problème ou une idée : le retour est enregistré sur cet ordinateur, la réponse apparaît dans son fil."
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	help.add_theme_font_size_override("font_size", 15)
	help.add_theme_color_override("font_color", Color(0.72, 0.76, 0.8))
	outer.add_child(help)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0, 440)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	outer.add_child(scroll)
	var box := VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 10)
	scroll.add_child(box)
	_section(box, "Nouveau retour", Color(0.95, 0.42, 0.32))
	note_input = _text_edit(box, "Décrivez le problème, le moment de la partie et ce que vous attendiez.")
	var capture_row := HBoxContainer.new()
	capture_row.add_theme_constant_override("separation", 10)
	box.add_child(capture_row)
	var save_button := _button(capture_row, "Enregistrer", _on_save_pressed)
	save_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var capture_button := _button(capture_row, "Capturer l'écran", _on_capture_pressed)
	capture_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	capture_target = OptionButton.new()
	capture_target.add_item("Capture : nouveau retour")
	capture_target.add_item("Capture : fil sélectionné")
	capture_target.add_theme_font_size_override("font_size", 16)
	box.add_child(capture_target)
	status_label = Label.new()
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status_label.add_theme_font_size_override("font_size", 15)
	status_label.add_theme_color_override("font_color", Color(0.65, 0.8, 0.9))
	box.add_child(status_label)
	_section(box, "Nouveaux et en analyse", Color(1.0, 0.64, 0.28))
	open_list = _item_list(box)
	_section(box, "En attente de votre validation", Color(1.0, 0.84, 0.32))
	waiting_list = _item_list(box)
	thread_view = RichTextLabel.new()
	thread_view.bbcode_enabled = true
	thread_view.fit_content = true
	thread_view.selection_enabled = true
	thread_view.custom_minimum_size = Vector2(0, 120)
	thread_view.add_theme_font_size_override("normal_font_size", 15)
	thread_view.add_theme_font_size_override("bold_font_size", 15)
	box.add_child(thread_view)
	reply_input = _text_edit(box, "Ajouter une précision au fil sélectionné.")
	var reply_row := HBoxContainer.new()
	reply_row.add_theme_constant_override("separation", 10)
	box.add_child(reply_row)
	_button(reply_row, "Ajouter ma réponse", _on_reply_pressed).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(reply_row, "Valider et retirer", _on_validate_pressed).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	close_button = _button(outer, "Retour", func() -> void: closed.emit())
	refresh()

func refresh() -> void:
	open_list.clear()
	waiting_list.clear()
	for note: Dictionary in store.get_notes():
		var status := str(note["status"])
		if status == "resolved":
			continue
		var target := waiting_list if Store.is_awaiting_player(status) else open_list
		var index := target.add_item("[%s] %s" % [Store.status_name(status), str(note["title"]).left(52)])
		target.set_item_metadata(index, str(note["id"]))
		if str(note["id"]) == selected_id:
			target.select(index)
	if not store.get_note(selected_id).is_empty() and store.get_note(selected_id)["status"] != "resolved":
		show_thread(selected_id)
	else:
		selected_id = ""
		thread_view.text = "Sélectionnez un fil pour consulter son historique."
	_show_count()

func show_thread(note_id: String) -> void:
	selected_id = note_id
	var note: Dictionary = store.get_note(note_id)
	if note.is_empty():
		thread_view.text = ""
		return
	var lines := PackedStringArray(["[b]Statut : %s[/b]" % Store.status_name(str(note["status"]))])
	for message: Dictionary in note["messages"]:
		var author := "Vous" if str(message.get("role", "user")) == "user" else "Agent"
		lines.append("[b]%s[/b] : %s" % [author, str(message.get("content", "")).replace("[", "[lb]")])
	thread_view.text = "\n\n".join(lines)

func save_note() -> bool:
	var note_id: String = store.add_note(note_input.text)
	if note_id.is_empty():
		status_label.text = "Écrivez d'abord votre retour."
		return false
	note_input.clear()
	selected_id = note_id
	refresh()
	status_label.text = "Retour enregistré."
	return true

func save_reply() -> bool:
	if selected_id.is_empty():
		status_label.text = "Sélectionnez d'abord un fil."
		return false
	if not store.add_message(selected_id, "user", reply_input.text, "in_analysis"):
		status_label.text = "Écrivez d'abord votre réponse."
		return false
	reply_input.clear()
	refresh()
	status_label.text = "Réponse ajoutée, le fil repasse en analyse."
	return true

func validate_selected() -> bool:
	if selected_id.is_empty() or not store.set_status(selected_id, "resolved"):
		status_label.text = "Sélectionnez d'abord un fil."
		return false
	selected_id = ""
	reply_input.clear()
	refresh()
	status_label.text = "Fil validé et retiré."
	return true

func attach_capture(file_path: String, to_new_note: bool) -> bool:
	var message := "Capture d'écran : %s" % ProjectSettings.globalize_path(file_path)
	if to_new_note:
		var content := note_input.text.strip_edges()
		var note_id: String = store.add_note(content if not content.is_empty() else "Retour avec capture d'écran")
		if note_id.is_empty():
			return false
		selected_id = note_id
		note_input.clear()
	elif selected_id.is_empty():
		return false
	if not store.add_message(selected_id, "user", message, "in_analysis"):
		return false
	refresh()
	return true

func capture() -> void:
	var to_new_note := capture_target.selected == 0
	if not to_new_note and selected_id.is_empty():
		status_label.text = "Sélectionnez un fil ou choisissez « Capture : nouveau retour »."
		return
	status_label.text = "Capture en cours..."
	var layer_was_visible := capture_layer != null and capture_layer.visible
	if layer_was_visible:
		capture_layer.visible = false
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	if layer_was_visible:
		capture_layer.visible = true
	if image == null or image.is_empty():
		status_label.text = "Échec de la capture : image indisponible."
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(CAPTURE_DIR))
	var file_path := "%s/%s_%d.png" % [CAPTURE_DIR, "nouveau" if to_new_note else selected_id, Time.get_unix_time_from_system()]
	var error := image.save_png(file_path)
	if error != OK:
		status_label.text = "Échec de la capture : code %d." % error
		return
	if attach_capture(file_path, to_new_note):
		status_label.text = "Capture enregistrée dans le fil sélectionné."
	else:
		status_label.text = "Capture enregistrée, mais non rattachée à un fil."

func _show_count() -> void:
	status_label.text = "%d fil(s) actif(s) enregistré(s) sur cet ordinateur." % store.active_count()

func _on_save_pressed() -> void:
	save_note()

func _on_reply_pressed() -> void:
	save_reply()

func _on_validate_pressed() -> void:
	validate_selected()

func _on_capture_pressed() -> void:
	capture()

func _on_item_selected(index: int, list: ItemList) -> void:
	var other := waiting_list if list == open_list else open_list
	other.deselect_all()
	show_thread(str(list.get_item_metadata(index)))

func _section(box: VBoxContainer, text: String, color: Color) -> void:
	var label := Label.new()
	label.text = text.to_upper()
	label.add_theme_font_size_override("font_size", 16)
	label.add_theme_color_override("font_color", color)
	box.add_child(label)

func _text_edit(box: VBoxContainer, placeholder: String) -> TextEdit:
	var edit := TextEdit.new()
	edit.placeholder_text = placeholder
	edit.custom_minimum_size = Vector2(0, 76)
	edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	edit.add_theme_font_size_override("font_size", 16)
	box.add_child(edit)
	return edit

func _item_list(box: VBoxContainer) -> ItemList:
	var list := ItemList.new()
	list.custom_minimum_size = Vector2(0, 96)
	list.add_theme_font_size_override("font_size", 15)
	list.item_selected.connect(_on_item_selected.bind(list))
	box.add_child(list)
	return list

func _button(parent: Control, text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(0, 44)
	button.add_theme_font_size_override("font_size", BUTTON_FONT_SIZE)
	button.pressed.connect(action)
	parent.add_child(button)
	return button
