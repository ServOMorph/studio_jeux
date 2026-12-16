class_name UiStyle
extends RefCounted

const NOYAU := Color(1.0, 0.541, 0.227)
const NOYAU_CLAIR := Color(1.0, 0.78, 0.56)
const VOILE := Color(0.498, 0.839, 1.0)
const TEXTE := Color(0.93, 0.905, 0.865)
const TEXTE_DOUX := Color(0.71, 0.68, 0.64)
const TEXTE_FAIBLE := Color(0.47, 0.45, 0.43)
const FOND := Color(0.045, 0.041, 0.052, 0.9)
const FOND_CARTE := Color(0.09, 0.083, 0.098, 0.92)
const DANGER := Color(0.9, 0.36, 0.32)
const SUCCES := Color(0.6, 0.85, 0.55)
const SANG := Color(0.88, 0.25, 0.21)

const RARETES: Array[String] = ["starter", "common", "uncommon", "rare", "epic", "legendary", "veil"]
const NOMS_RARETE := {"starter": "Départ", "common": "Commune", "uncommon": "Peu commune", "rare": "Rare", "epic": "Épique", "legendary": "Légendaire", "veil": "Voile"}
const COULEURS_RARETE := {
	"starter": Color(0.74, 0.72, 0.68),
	"common": Color(0.9, 0.89, 0.86),
	"uncommon": Color(0.5, 0.84, 0.46),
	"rare": Color(0.42, 0.66, 1.0),
	"epic": Color(0.76, 0.52, 1.0),
	"legendary": Color(1.0, 0.68, 0.22),
	"veil": Color(0.498, 0.839, 1.0),
}
const NOMS_EMPLACEMENT := {"arme": "Arme", "armure": "Armure", "accessoire": "Accessoire", "outil": "Outil", "consommable": "Consommable", "utilitaire": "Utilitaire"}
const COULEURS_CICATRICE := {
	"sang": Color(0.88, 0.25, 0.21),
	"os": Color(0.86, 0.82, 0.7),
	"ame": Color(0.66, 0.5, 0.95),
	"peur": Color(0.55, 0.75, 0.55),
	"noyau": Color(1.0, 0.541, 0.227),
}

static var _theme: Theme = null
static var _police_titre: FontVariation = null
static var _police_espacee: FontVariation = null

static func theme() -> Theme:
	if _theme == null:
		_theme = _construire_theme()
	return _theme

static func police_titre() -> FontVariation:
	if _police_titre == null:
		_police_titre = FontVariation.new()
		_police_titre.base_font = ThemeDB.fallback_font
		_police_titre.variation_embolden = 0.55
		_police_titre.spacing_glyph = 10
	return _police_titre

static func police_espacee() -> FontVariation:
	if _police_espacee == null:
		_police_espacee = FontVariation.new()
		_police_espacee.base_font = ThemeDB.fallback_font
		_police_espacee.variation_embolden = 0.3
		_police_espacee.spacing_glyph = 4
	return _police_espacee

static func boite(fond: Color, bord: Color = Color(0, 0, 0, 0), rayon: int = 8, epaisseur: int = 0, marge_h: float = 16.0, marge_v: float = 10.0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fond
	s.border_color = bord
	s.set_border_width_all(epaisseur)
	s.set_corner_radius_all(rayon)
	s.content_margin_left = marge_h
	s.content_margin_right = marge_h
	s.content_margin_top = marge_v
	s.content_margin_bottom = marge_v
	s.anti_aliasing = true
	return s

static func _construire_theme() -> Theme:
	var t := Theme.new()
	t.default_font = ThemeDB.fallback_font
	t.default_font_size = 22

	t.set_color("font_color", "Label", TEXTE)
	t.set_color("font_shadow_color", "Label", Color(0, 0, 0, 0.55))
	t.set_constant("shadow_offset_x", "Label", 1)
	t.set_constant("shadow_offset_y", "Label", 2)
	t.set_constant("line_spacing", "Label", 4)

	_variation_label(t, "Titre", 64, TEXTE, police_titre())
	_variation_label(t, "SousTitre", 22, TEXTE_DOUX, null)
	_variation_label(t, "Entete", 17, NOYAU, police_espacee())
	_variation_label(t, "EnteteVoile", 17, VOILE, police_espacee())
	_variation_label(t, "Petit", 18, TEXTE_DOUX, null)
	_variation_label(t, "Faible", 18, TEXTE_FAIBLE, null)
	_variation_label(t, "Valeur", 28, TEXTE, police_espacee())
	_variation_label(t, "Grand", 26, TEXTE, null)

	var normal := boite(Color(0.11, 0.1, 0.115, 0.92), Color(1, 1, 1, 0.09), 6, 1, 22, 11)
	var survol := boite(Color(0.17, 0.135, 0.12, 0.96), Color(NOYAU, 0.55), 6, 1, 22, 11)
	var appui := boite(Color(NOYAU, 0.28), NOYAU, 6, 1, 22, 11)
	var inactif := boite(Color(0.07, 0.066, 0.075, 0.7), Color(1, 1, 1, 0.04), 6, 1, 22, 11)
	var focus := boite(Color(0, 0, 0, 0), Color(NOYAU, 0.95), 7, 2, 22, 11)
	focus.draw_center = false
	focus.set_expand_margin_all(2)
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", survol)
	t.set_stylebox("pressed", "Button", appui)
	t.set_stylebox("hover_pressed", "Button", appui)
	t.set_stylebox("disabled", "Button", inactif)
	t.set_stylebox("focus", "Button", focus)
	t.set_color("font_color", "Button", TEXTE)
	t.set_color("font_hover_color", "Button", NOYAU_CLAIR)
	t.set_color("font_focus_color", "Button", NOYAU_CLAIR)
	t.set_color("font_pressed_color", "Button", Color.WHITE)
	t.set_color("font_hover_pressed_color", "Button", Color.WHITE)
	t.set_color("font_disabled_color", "Button", TEXTE_FAIBLE)
	t.set_font_size("font_size", "Button", 22)

	t.set_type_variation("BoutonMenu", "Button")
	t.set_font_size("font_size", "BoutonMenu", 26)
	t.set_font("font", "BoutonMenu", police_espacee())
	var menu_normal := boite(Color(0.08, 0.075, 0.085, 0.78), Color(1, 1, 1, 0.07), 4, 1, 28, 14)
	menu_normal.border_width_left = 3
	menu_normal.border_color = Color(1, 1, 1, 0.1)
	var menu_survol := boite(Color(0.2, 0.13, 0.09, 0.92), Color(NOYAU, 0.6), 4, 1, 28, 14)
	menu_survol.border_width_left = 3
	menu_survol.border_color = NOYAU
	var menu_focus := menu_survol.duplicate() as StyleBoxFlat
	menu_focus.draw_center = false
	menu_focus.set_border_width_all(2)
	menu_focus.border_width_left = 3
	menu_focus.set_expand_margin_all(0)
	t.set_stylebox("normal", "BoutonMenu", menu_normal)
	t.set_stylebox("hover", "BoutonMenu", menu_survol)
	t.set_stylebox("focus", "BoutonMenu", menu_focus)
	t.set_stylebox("pressed", "BoutonMenu", boite(Color(NOYAU, 0.32), NOYAU, 4, 1, 28, 14))
	t.set_stylebox("disabled", "BoutonMenu", boite(Color(0.06, 0.055, 0.06, 0.6), Color(1, 1, 1, 0.04), 4, 1, 28, 14))

	t.set_type_variation("BoutonDanger", "Button")
	t.set_stylebox("hover", "BoutonDanger", boite(Color(0.24, 0.08, 0.07, 0.95), DANGER, 6, 1, 22, 11))
	var danger_focus := boite(Color(0, 0, 0, 0), DANGER, 7, 2, 22, 11)
	danger_focus.draw_center = false
	danger_focus.set_expand_margin_all(2)
	t.set_stylebox("focus", "BoutonDanger", danger_focus)
	t.set_color("font_hover_color", "BoutonDanger", Color(1.0, 0.75, 0.7))
	t.set_color("font_focus_color", "BoutonDanger", Color(1.0, 0.75, 0.7))

	t.set_type_variation("BoutonChoix", "Button")
	t.set_font_size("font_size", "BoutonChoix", 19)
	t.set_stylebox("normal", "BoutonChoix", boite(Color(1, 1, 1, 0.035), Color(1, 1, 1, 0.06), 5, 1, 14, 8))
	t.set_stylebox("hover", "BoutonChoix", boite(Color(NOYAU, 0.12), Color(NOYAU, 0.5), 5, 1, 14, 8))
	t.set_stylebox("pressed", "BoutonChoix", boite(Color(NOYAU, 0.25), NOYAU, 5, 1, 14, 8))
	t.set_stylebox("disabled", "BoutonChoix", boite(Color(1, 1, 1, 0.02), Color(1, 1, 1, 0.03), 5, 1, 14, 8))
	var choix_focus := boite(Color(0, 0, 0, 0), Color(NOYAU, 0.95), 6, 2, 14, 8)
	choix_focus.draw_center = false
	choix_focus.set_expand_margin_all(1)
	t.set_stylebox("focus", "BoutonChoix", choix_focus)

	t.set_type_variation("BoutonActif", "BoutonChoix")
	t.set_stylebox("normal", "BoutonActif", boite(Color(NOYAU, 0.22), Color(NOYAU, 0.85), 5, 1, 14, 8))
	t.set_stylebox("hover", "BoutonActif", boite(Color(NOYAU, 0.3), NOYAU, 5, 1, 14, 8))
	t.set_color("font_color", "BoutonActif", NOYAU_CLAIR)

	var panneau := boite(FOND, Color(NOYAU, 0.28), 12, 1, 40, 34)
	panneau.shadow_color = Color(0, 0, 0, 0.55)
	panneau.shadow_size = 24
	t.set_stylebox("panel", "PanelContainer", panneau)

	t.set_type_variation("Carte", "PanelContainer")
	t.set_stylebox("panel", "Carte", boite(FOND_CARTE, Color(1, 1, 1, 0.06), 8, 1, 20, 14))

	t.set_type_variation("CarteHud", "PanelContainer")
	t.set_stylebox("panel", "CarteHud", boite(Color(0.03, 0.028, 0.035, 0.62), Color(1, 1, 1, 0.07), 10, 1, 18, 12))

	t.set_type_variation("Touche", "PanelContainer")
	var touche := boite(Color(1, 1, 1, 0.08), Color(1, 1, 1, 0.3), 5, 1, 10, 3)
	touche.border_width_bottom = 3
	t.set_stylebox("panel", "Touche", touche)

	t.set_type_variation("Pastille", "PanelContainer")
	t.set_stylebox("panel", "Pastille", boite(Color(0.05, 0.045, 0.055, 0.7), Color(1, 1, 1, 0.12), 12, 1, 10, 4))

	t.set_constant("separation", "VBoxContainer", 10)
	t.set_constant("separation", "HBoxContainer", 10)
	t.set_constant("h_separation", "GridContainer", 18)
	t.set_constant("v_separation", "GridContainer", 8)

	var ligne := StyleBoxLine.new()
	ligne.color = Color(NOYAU, 0.25)
	ligne.thickness = 1
	t.set_stylebox("separator", "HSeparator", ligne)
	t.set_constant("separation", "HSeparator", 12)
	var ligne_v := StyleBoxLine.new()
	ligne_v.color = Color(1, 1, 1, 0.08)
	ligne_v.thickness = 1
	ligne_v.vertical = true
	t.set_stylebox("separator", "VSeparator", ligne_v)
	t.set_constant("separation", "VSeparator", 30)

	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("scroll", "VScrollBar", boite(Color(1, 1, 1, 0.04), Color(0, 0, 0, 0), 4, 0, 4, 4))
	t.set_stylebox("grabber", "VScrollBar", boite(Color(NOYAU, 0.4), Color(0, 0, 0, 0), 4, 0, 4, 4))
	t.set_stylebox("grabber_highlight", "VScrollBar", boite(Color(NOYAU, 0.7), Color(0, 0, 0, 0), 4, 0, 4, 4))
	t.set_stylebox("grabber_pressed", "VScrollBar", boite(NOYAU, Color(0, 0, 0, 0), 4, 0, 4, 4))

	var piste := boite(Color(1, 1, 1, 0.1), Color(0, 0, 0, 0), 3, 0, 0, 3)
	t.set_stylebox("slider", "HSlider", piste)
	t.set_stylebox("grabber_area", "HSlider", boite(Color(NOYAU, 0.85), Color(0, 0, 0, 0), 3, 0, 0, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", boite(NOYAU, Color(0, 0, 0, 0), 3, 0, 0, 3))
	var slider_focus := boite(Color(0, 0, 0, 0), Color(NOYAU, 0.9), 6, 2, 0, 0)
	slider_focus.draw_center = false
	slider_focus.set_expand_margin_all(8)
	t.set_stylebox("focus", "HSlider", slider_focus)

	t.set_color("font_color", "CheckButton", TEXTE)
	t.set_color("font_hover_color", "CheckButton", NOYAU_CLAIR)
	t.set_color("font_focus_color", "CheckButton", NOYAU_CLAIR)
	t.set_color("font_pressed_color", "CheckButton", TEXTE)
	t.set_color("font_hover_pressed_color", "CheckButton", NOYAU_CLAIR)
	t.set_font_size("font_size", "CheckButton", 22)
	t.set_stylebox("normal", "CheckButton", boite(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 6, 0, 10, 6))
	t.set_stylebox("hover", "CheckButton", boite(Color(1, 1, 1, 0.04), Color(0, 0, 0, 0), 6, 0, 10, 6))
	t.set_stylebox("pressed", "CheckButton", boite(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 6, 0, 10, 6))
	t.set_stylebox("hover_pressed", "CheckButton", boite(Color(1, 1, 1, 0.04), Color(0, 0, 0, 0), 6, 0, 10, 6))
	var check_focus := boite(Color(0, 0, 0, 0), Color(NOYAU, 0.9), 6, 2, 10, 6)
	check_focus.draw_center = false
	t.set_stylebox("focus", "CheckButton", check_focus)

	t.set_stylebox("panel", "TooltipPanel", boite(Color(0.06, 0.055, 0.065, 0.96), Color(NOYAU, 0.4), 6, 1, 12, 8))
	t.set_color("font_color", "TooltipLabel", TEXTE)
	t.set_font_size("font_size", "TooltipLabel", 18)
	return t

static func _variation_label(t: Theme, nom: String, taille: int, couleur: Color, police: Font) -> void:
	t.set_type_variation(nom, "Label")
	t.set_font_size("font_size", nom, taille)
	t.set_color("font_color", nom, couleur)
	if police != null:
		t.set_font("font", nom, police)

static func texte(contenu: String, variation: String = "", couleur: Variant = null, taille: int = 0) -> Label:
	var l := Label.new()
	l.text = contenu
	if variation != "":
		l.theme_type_variation = variation
	if couleur is Color:
		l.add_theme_color_override("font_color", couleur)
	if taille > 0:
		l.add_theme_font_size_override("font_size", taille)
	return l

static func paragraphe(contenu: String, variation: String = "", largeur: float = 0.0) -> Label:
	var l := texte(contenu, variation)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if largeur > 0.0:
		l.custom_minimum_size.x = largeur
	return l

static func bouton(contenu: String, variation: String = "") -> Button:
	var b := Button.new()
	b.text = contenu
	if variation != "":
		b.theme_type_variation = variation
	b.focus_mode = Control.FOCUS_ALL
	return b

static func panneau(variation: String = "") -> PanelContainer:
	var p := PanelContainer.new()
	if variation != "":
		p.theme_type_variation = variation
	return p

static func vbox(separation: int = -1) -> VBoxContainer:
	var b := VBoxContainer.new()
	if separation >= 0:
		b.add_theme_constant_override("separation", separation)
	return b

static func hbox(separation: int = -1) -> HBoxContainer:
	var b := HBoxContainer.new()
	if separation >= 0:
		b.add_theme_constant_override("separation", separation)
	return b

static func espaceur(horizontal: bool = true) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if horizontal:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

static func vide(largeur: float, hauteur: float) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.custom_minimum_size = Vector2(largeur, hauteur)
	return c

static func filet(largeur: float, couleur: Color, epaisseur: float = 2.0) -> TextureRect:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	g.colors = PackedColorArray([Color(couleur, 0.0), couleur, Color(couleur, 0.0)])
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.width = 256
	tex.height = 2
	var r := TextureRect.new()
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_SCALE
	r.custom_minimum_size = Vector2(largeur, epaisseur)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

static func degrade(couleurs: PackedColorArray, positions: PackedFloat32Array, depuis: Vector2, vers: Vector2, radial: bool = false) -> TextureRect:
	var g := Gradient.new()
	g.offsets = positions
	g.colors = couleurs
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.width = 256
	tex.height = 256
	tex.fill_from = depuis
	tex.fill_to = vers
	if radial:
		tex.fill = GradientTexture2D.FILL_RADIAL
	var r := TextureRect.new()
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_SCALE
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plein(r)
	return r

static func plein(c: Control) -> void:
	c.anchor_left = 0.0
	c.anchor_top = 0.0
	c.anchor_right = 1.0
	c.anchor_bottom = 1.0
	c.offset_left = 0.0
	c.offset_top = 0.0
	c.offset_right = 0.0
	c.offset_bottom = 0.0

static func ancrer(c: Control, ax: float, ay: float, ox: float, oy: float, gx: Control.GrowDirection, gy: Control.GrowDirection) -> void:
	c.anchor_left = ax
	c.anchor_right = ax
	c.anchor_top = ay
	c.anchor_bottom = ay
	c.offset_left = ox
	c.offset_right = ox
	c.offset_top = oy
	c.offset_bottom = oy
	c.grow_horizontal = gx
	c.grow_vertical = gy

static func ignorer_souris(n: Node) -> void:
	if n is Control:
		(n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for enfant in n.get_children():
		ignorer_souris(enfant)

static func touche(contenu: String) -> PanelContainer:
	var p := panneau("Touche")
	var l := texte(contenu, "", TEXTE, 17)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	return p

static func majuscule_initiale(s: String) -> String:
	if s.is_empty():
		return s
	return s.substr(0, 1).to_upper() + s.substr(1)

static func nom_court_cicatrice(nom: String) -> String:
	var s := nom
	for prefixe in ["Cicatrice de la ", "Cicatrice de l'", "Cicatrice du ", "Cicatrice des ", "Cicatrice de ", "Cicatrice "]:
		if s.begins_with(String(prefixe)):
			return s.substr(String(prefixe).length())
	return s

static func couleur_rarete(rarete: String) -> Color:
	return COULEURS_RARETE.get(rarete, TEXTE)

static func couleur_cicatrice(id: String) -> Color:
	return COULEURS_CICATRICE.get(id, SANG)
