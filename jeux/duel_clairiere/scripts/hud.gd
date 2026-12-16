class_name Hud
extends CanvasLayer

var _pv_moi: ProgressBar
var _pv_adv: ProgressBar
var _nom_moi: Label
var _nom_adv: Label
var _score: Label
var _endurance: ProgressBar
var _jauge: ProgressBar
var _stats: Label
var _message: Label
var _note: Label
var _voile: ColorRect
var _message_reste := 0.0
var _note_reste := 0.0

func _ready() -> void:
	var racine := Control.new()
	racine.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	racine.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(racine)
	_voile = ColorRect.new()
	_voile.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_voile.color = Color(0.8, 0.0, 0.0, 0.0)
	_voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	racine.add_child(_voile)
	_nom_moi = _texte(racine, Vector2(24, 14), 20)
	_pv_moi = _barre(racine, Vector2(24, 44), Vector2(380, 24), Color(0.25, 0.75, 0.3))
	_nom_adv = _texte(racine, Vector2(-404, 14), 20, Control.PRESET_TOP_RIGHT)
	_pv_adv = _barre(racine, Vector2(-24, 44), Vector2(380, 24), Color(0.8, 0.3, 0.25), Control.PRESET_TOP_RIGHT)
	_score = _texte(racine, Vector2(-120, 14), 30, Control.PRESET_CENTER_TOP)
	_score.custom_minimum_size = Vector2(240, 0)
	_score.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_texte(racine, Vector2(24, -138), 14, Control.PRESET_BOTTOM_LEFT).text = "Endurance"
	_endurance = _barre(racine, Vector2(24, -116), Vector2(320, 16), Color(0.9, 0.8, 0.25), Control.PRESET_BOTTOM_LEFT)
	_endurance.max_value = Regles.ENDURANCE_PLAFOND
	_texte(racine, Vector2(24, -96), 14, Control.PRESET_BOTTOM_LEFT).text = "Jauge d'ulti (E)"
	_jauge = _barre(racine, Vector2(24, -74), Vector2(320, 16), Color(0.55, 0.4, 0.95), Control.PRESET_BOTTOM_LEFT)
	_jauge.max_value = Regles.JAUGE_MAX
	_stats = _texte(racine, Vector2(24, -50), 16, Control.PRESET_BOTTOM_LEFT)
	var aide := _texte(racine, Vector2(-470, -50), 13, Control.PRESET_BOTTOM_RIGHT)
	aide.text = "ZQSD bouger  Maj courir  Espace sauter  Clic G poing  Clic D arc\nCtrl parade  A esquive  E ulti  Echap souris"
	_message = _texte(racine, Vector2(-400, -160), 40, Control.PRESET_CENTER)
	_message.custom_minimum_size = Vector2(800, 0)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_note = _texte(racine, Vector2(-200, 60), 20, Control.PRESET_CENTER)
	_note.custom_minimum_size = Vector2(400, 0)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var viseur := _texte(racine, Vector2(-6, -16), 22, Control.PRESET_CENTER)
	viseur.text = "+"

func _texte(parent: Control, decalage: Vector2, taille: int, ancre: int = Control.PRESET_TOP_LEFT) -> Label:
	var etiquette := Label.new()
	etiquette.set_anchors_preset(ancre)
	etiquette.position = decalage
	etiquette.add_theme_font_size_override("font_size", taille)
	etiquette.add_theme_color_override("font_outline_color", Color.BLACK)
	etiquette.add_theme_constant_override("outline_size", 5)
	etiquette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(etiquette)
	etiquette.set_anchors_and_offsets_preset(ancre, Control.PRESET_MODE_KEEP_SIZE)
	etiquette.position += decalage
	return etiquette

func _barre(parent: Control, decalage: Vector2, taille: Vector2, couleur: Color, ancre: int = Control.PRESET_TOP_LEFT) -> ProgressBar:
	var barre := ProgressBar.new()
	barre.custom_minimum_size = taille
	barre.size = taille
	barre.show_percentage = false
	barre.max_value = Regles.PV_MAX
	var fond := StyleBoxFlat.new()
	fond.bg_color = Color(0.05, 0.05, 0.05, 0.7)
	var plein := StyleBoxFlat.new()
	plein.bg_color = couleur
	barre.add_theme_stylebox_override("background", fond)
	barre.add_theme_stylebox_override("fill", plein)
	barre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(barre)
	barre.set_anchors_and_offsets_preset(ancre, Control.PRESET_MODE_KEEP_SIZE)
	barre.position += decalage
	return barre

func maj(moi: Joueur, adversaire: Joueur) -> void:
	_pv_moi.value = moi.stats.pv
	_nom_moi.text = "%s (vous)  %d PV" % [Partie.nom_personnage(moi.id_pair), int(ceil(moi.stats.pv))]
	_endurance.value = moi.stats.endurance
	_jauge.value = moi.stats.jauge
	_stats.text = "Mains %.1f   Arc %.1f   Course %d %%   Endurance max %d%s" % [moi.stats.degats_poing, moi.stats.degats_arc, int(round(moi.stats.facteur_course * 100.0)), int(moi.stats.endurance_max), "   ULTI PRET" if moi.stats.ulti_pret() else ""]
	var miennes: int = Partie.score.manches.get(moi.id_pair, 0)
	var siennes := 0
	if adversaire != null:
		_pv_adv.value = adversaire.stats.pv
		_nom_adv.text = "%s  %d PV" % [Partie.nom_personnage(adversaire.id_pair), int(ceil(adversaire.stats.pv))]
		siennes = Partie.score.manches.get(adversaire.id_pair, 0)
	_score.text = "%d - %d" % [miennes, siennes]

func message(texte: String, duree: float = 2.5) -> void:
	if _message == null:
		return
	_message.text = texte
	_message_reste = duree

func note(texte: String) -> void:
	if _note == null:
		return
	_note.text = texte
	_note_reste = 1.2

func eclair() -> void:
	if _voile != null:
		_voile.color.a = 0.35

func _process(delta: float) -> void:
	if _message_reste > 0.0:
		_message_reste -= delta
		if _message_reste <= 0.0:
			_message.text = ""
	if _note_reste > 0.0:
		_note_reste -= delta
		if _note_reste <= 0.0:
			_note.text = ""
	if _voile.color.a > 0.0:
		_voile.color.a = maxf(0.0, _voile.color.a - delta * 1.2)
