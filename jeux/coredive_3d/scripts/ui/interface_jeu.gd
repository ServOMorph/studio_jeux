class_name InterfaceJeu
extends InterfaceBase

const MENUS_PAUSE: Array[String] = ["pause", "equipement", "artisanat", "grimoire", "options", "controles"]
const SOUS_MENUS: Array[String] = ["options", "controles", "equipement", "grimoire"]
const LIEUX_JEU: Array[String] = ["hub", "biome", "voile", "miroir"]
const MAX_MESSAGES := 5
const DUREE_MESSAGE := 3.0

var racine: Control
var hud: UiHud
var menus: UiMenus
var _couche_annonce: Control
var _annonce_titre: Label
var _annonce_texte: Label
var _annonce_filet: TextureRect
var _annonce_id := 0
var _pile_messages: VBoxContainer
var _noir: ColorRect
var _fondu_id := 0
var _pile: Array[Dictionary] = []
var _pause_par_menu := false

func _init() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	racine = Control.new()
	racine.name = "Racine"
	UiStyle.plein(racine)
	racine.mouse_filter = Control.MOUSE_FILTER_IGNORE
	racine.theme = UiStyle.theme()
	add_child(racine)
	hud = UiHud.new()
	hud.name = "Hud"
	hud.visible = false
	racine.add_child(hud)
	_construire_annonce()
	menus = UiMenus.new()
	menus.name = "Menus"
	menus.interface = self
	racine.add_child(menus)
	_pile_messages = UiStyle.vbox(8)
	_pile_messages.name = "Messages"
	_pile_messages.custom_minimum_size.x = 460
	UiStyle.ancrer(_pile_messages, 1, 0, -36, 190, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_END)
	_pile_messages.mouse_filter = Control.MOUSE_FILTER_IGNORE
	racine.add_child(_pile_messages)
	_noir = ColorRect.new()
	_noir.name = "Fondu"
	_noir.color = Color(0, 0, 0, 0)
	_noir.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_noir.visible = false
	UiStyle.plein(_noir)
	racine.add_child(_noir)

func _construire_annonce() -> void:
	_couche_annonce = Control.new()
	_couche_annonce.name = "Annonce"
	UiStyle.plein(_couche_annonce)
	_couche_annonce.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_couche_annonce.visible = false
	racine.add_child(_couche_annonce)
	var voile := ColorRect.new()
	voile.color = Color(0, 0, 0, 0.28)
	voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiStyle.plein(voile)
	_couche_annonce.add_child(voile)
	_couche_annonce.add_child(UiStyle.degrade(
		PackedColorArray([Color(0, 0, 0, 0), Color(0.01, 0.008, 0.012, 0.82), Color(0.01, 0.008, 0.012, 0.82), Color(0, 0, 0, 0)]),
		PackedFloat32Array([0.22, 0.42, 0.58, 0.78]), Vector2(0.5, 0), Vector2(0.5, 1)))
	var centre := CenterContainer.new()
	UiStyle.plein(centre)
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_couche_annonce.add_child(centre)
	var v := UiStyle.vbox(16)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	centre.add_child(v)
	_annonce_titre = UiStyle.texte("", "Titre", UiStyle.TEXTE, 80)
	_annonce_titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_annonce_titre.add_theme_constant_override("shadow_outline_size", 12)
	_annonce_titre.add_theme_constant_override("shadow_offset_x", 0)
	_annonce_titre.add_theme_constant_override("shadow_offset_y", 0)
	v.add_child(_annonce_titre)
	_annonce_filet = UiStyle.filet(640, Color.WHITE)
	_annonce_filet.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(_annonce_filet)
	_annonce_texte = UiStyle.paragraphe("", "SousTitre", 1100)
	_annonce_texte.add_theme_font_size_override("font_size", 30)
	_annonce_texte.add_theme_color_override("font_color", UiStyle.TEXTE)
	_annonce_texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(_annonce_texte)

func son(nom: String) -> void:
	if Son != null and Son.has_method("jouer"):
		Son.call("jouer", nom)

func a_precedent() -> bool:
	return not _pile.is_empty()

func afficher_hud(visible_hud: bool) -> void:
	hud_visible = visible_hud
	hud.visible = hud_visible and menu_courant == ""

func message(texte: String) -> void:
	super.message(texte)
	var carte := UiStyle.panneau("CarteHud")
	carte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	carte.size_flags_horizontal = Control.SIZE_SHRINK_END
	var h := UiStyle.hbox(12)
	carte.add_child(h)
	var liseret := ColorRect.new()
	liseret.color = UiStyle.VOILE if texte.to_lower().contains("recette") or texte.to_lower().contains("voile") else UiStyle.NOYAU
	liseret.custom_minimum_size = Vector2(3, 0)
	h.add_child(liseret)
	var l := UiStyle.texte(texte, "", UiStyle.TEXTE, 20)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 380
	h.add_child(l)
	UiStyle.ignorer_souris(carte)
	_pile_messages.add_child(carte)
	_pile_messages.move_child(carte, 0)
	while _pile_messages.get_child_count() > MAX_MESSAGES:
		var ancien := _pile_messages.get_child(_pile_messages.get_child_count() - 1)
		_pile_messages.remove_child(ancien)
		ancien.queue_free()
	if not is_inside_tree():
		return
	carte.modulate.a = 0.0
	var tw := carte.create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_property(carte, "modulate:a", 1.0, 0.2)
	tw.tween_interval(DUREE_MESSAGE)
	tw.tween_property(carte, "modulate:a", 0.0, 0.5)
	tw.tween_callback(carte.queue_free)

func annonce(titre: String, texte: String, duree: float) -> void:
	_annonce_id += 1
	var id := _annonce_id
	var voile := titre.to_lower().contains("voile") or Flux.lieu == "voile"
	var accent := UiStyle.VOILE if voile else UiStyle.NOYAU
	_annonce_titre.text = titre.to_upper()
	_annonce_titre.add_theme_color_override("font_shadow_color", Color(accent, 0.22))
	_annonce_titre.add_theme_color_override("font_color", UiStyle.TEXTE.lerp(accent, 0.25))
	_annonce_filet.modulate = accent
	_annonce_texte.text = texte
	_annonce_texte.visible = texte != ""
	_couche_annonce.visible = true
	_couche_annonce.pivot_offset = racine.size * 0.5
	var entree := minf(0.45, duree * 0.25)
	var sortie := minf(0.6, duree * 0.3)
	var t := 0.0
	_appliquer_annonce(0.0, entree, sortie, duree)
	if not is_inside_tree():
		return
	while t < duree and id == _annonce_id:
		await get_tree().process_frame
		t += get_process_delta_time()
		if id == _annonce_id:
			_appliquer_annonce(t, entree, sortie, duree)
	if id != _annonce_id:
		return
	_couche_annonce.visible = false
	annonce_finie.emit()

func _appliquer_annonce(t: float, entree: float, sortie: float, duree: float) -> void:
	var alpha := 1.0
	if entree > 0.0 and t < entree:
		alpha = t / entree
	elif sortie > 0.0 and t > duree - sortie:
		alpha = clampf((duree - t) / sortie, 0.0, 1.0)
	alpha = ease(alpha, 0.6)
	_couche_annonce.modulate.a = alpha
	var progression := clampf(t / maxf(0.01, entree), 0.0, 1.0)
	var echelle := lerpf(1.06, 1.0, ease(progression, 0.4))
	_couche_annonce.scale = Vector2(echelle, echelle)

func fondu(vers_noir: bool, duree: float) -> void:
	_fondu_id += 1
	var id := _fondu_id
	var depart := _noir.color.a
	var cible := 1.0 if vers_noir else 0.0
	_noir.visible = true
	var t := 0.0
	if is_inside_tree():
		while t < duree and id == _fondu_id:
			await get_tree().process_frame
			t += get_process_delta_time()
			if id == _fondu_id:
				_noir.color.a = lerpf(depart, cible, smoothstep(0.0, 1.0, clampf(t / maxf(0.001, duree), 0.0, 1.0)))
	if id == _fondu_id:
		_noir.color.a = cible
		_noir.visible = cible > 0.0
	fondu_fini.emit()

func ouvrir(menu: String, donnees: Dictionary = {}) -> void:
	var precedent := menu_courant
	if precedent == "options" and menu != "options":
		Flux.sauvegarder_reglages()
	if precedent != "" and precedent != menu and menu in SOUS_MENUS:
		_pile.append({"menu": precedent, "donnees": donnees_menu})
	elif not menu in SOUS_MENUS:
		_pile.clear()
	_afficher(menu, donnees)

func _afficher(menu: String, donnees: Dictionary) -> void:
	var nouveau := menu != menu_courant
	menu_courant = menu
	donnees_menu = donnees
	Flux.menu_ouvert = true
	if menu in MENUS_PAUSE:
		if is_inside_tree() and not get_tree().paused:
			get_tree().paused = true
			_pause_par_menu = true
	elif _pause_par_menu:
		_pause_par_menu = false
		if is_inside_tree():
			get_tree().paused = false
	_souris(true)
	hud.visible = false
	menus.construire(menu, donnees)
	if nouveau:
		son("menu_ouvrir")

func retour() -> void:
	if menu_courant == "options":
		Flux.sauvegarder_reglages()
	if _pile.is_empty():
		if menu_courant == "titre" or menu_courant == "fin":
			return
		fermer()
		return
	var precedent: Dictionary = _pile.pop_back()
	_afficher(String(precedent["menu"]), precedent["donnees"])

func fermer() -> void:
	_fermer(true)

func fermer_sans_reprendre() -> void:
	_fermer(false)

func _fermer(reprendre: bool) -> void:
	if menu_courant == "options":
		Flux.sauvegarder_reglages()
	menu_courant = ""
	donnees_menu = {}
	_pile.clear()
	Flux.menu_ouvert = false
	menus.vider()
	if _pause_par_menu:
		_pause_par_menu = false
		if reprendre and is_inside_tree():
			get_tree().paused = false
	if Flux.lieu != "titre" and Flux.lieu != "fin":
		_souris(false)
	hud.visible = hud_visible

func _souris(visible_souris: bool) -> void:
	if DisplayServer.get_name() == "headless" or Flux.options.has("robot"):
		return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if visible_souris else Input.MOUSE_MODE_CAPTURED

func _touche(evenement: InputEvent, code: Key) -> bool:
	if not evenement is InputEventKey:
		return false
	var k := evenement as InputEventKey
	return k.keycode == code or k.physical_keycode == code

func _bouton_manette(evenement: InputEvent, bouton: JoyButton) -> bool:
	return evenement is InputEventJoypadButton and (evenement as InputEventJoypadButton).button_index == bouton

func _input(evenement: InputEvent) -> void:
	if not (evenement is InputEventKey or evenement is InputEventJoypadButton):
		return
	if not evenement.is_pressed() or evenement.is_echo():
		return
	var echap := _touche(evenement, KEY_ESCAPE)
	var start := _bouton_manette(evenement, JOY_BUTTON_START)
	var tab := _touche(evenement, KEY_TAB) or _bouton_manette(evenement, JOY_BUTTON_BACK)
	var annuler := echap or evenement.is_action_pressed("ui_cancel")
	if menu_courant != "":
		if menus.confirmation_ouverte():
			if annuler or start:
				menus.annuler_confirmation()
				_consommer()
			return
		if menu_courant == "titre" or menu_courant == "fin":
			return
		if start and menu_courant in MENUS_PAUSE:
			fermer()
			_consommer()
		elif tab and menu_courant == "equipement":
			retour()
			_consommer()
		elif _touche(evenement, KEY_C) and menu_courant == "artisanat" and Flux.lieu in LIEUX_JEU:
			fermer()
			_consommer()
		elif annuler:
			retour()
			_consommer()
		return
	if not Flux.lieu in LIEUX_JEU or _noir.visible or Flux.run.termine:
		return
	if echap or start:
		ouvrir("pause")
		_consommer()
	elif tab:
		ouvrir("equipement")
		_consommer()
	elif _touche(evenement, KEY_C):
		if Flux.run.a_etabli_portable():
			ouvrir("artisanat", {"niveau": 1})
		else:
			son("menu_refus")
			message("Fabrique d'abord un Établi Portable")
		_consommer()

func _consommer() -> void:
	if is_inside_tree():
		get_viewport().set_input_as_handled()
