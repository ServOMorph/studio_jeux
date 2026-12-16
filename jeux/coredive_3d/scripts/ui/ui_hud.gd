class_name UiHud
extends Control

class JaugeSegments extends Control:
	var pv := 0
	var pv_max := 1
	var fantome := 0.0
	var flash := 0.0
	var secousse := 0.0
	var _temps := 0.0

	func regler(nouveau_pv: int, nouveau_max: int) -> void:
		nouveau_max = maxi(1, nouveau_max)
		if nouveau_pv == pv and nouveau_max == pv_max:
			return
		if nouveau_pv < pv:
			fantome = maxf(fantome, float(pv))
			flash = 1.0
			secousse = 1.0
		else:
			fantome = minf(fantome, float(nouveau_pv))
		pv = nouveau_pv
		pv_max = nouveau_max
		custom_minimum_size = Vector2(_largeur_totale(), 26.0)
		queue_redraw()

	func _pas() -> float:
		return clampf(440.0 / float(pv_max), 18.0, 32.0)

	func _largeur_totale() -> float:
		return _pas() * float(pv_max) + 8.0

	func _process(delta: float) -> void:
		_temps += delta
		var anime := false
		if fantome > float(pv):
			fantome = move_toward(fantome, float(pv), delta * (2.5 if flash <= 0.0 else 0.0))
			anime = true
		if flash > 0.0:
			flash = maxf(0.0, flash - delta * 2.2)
			anime = true
		if secousse > 0.0:
			secousse = maxf(0.0, secousse - delta * 4.0)
			anime = true
		if pv > 0 and pv <= maxi(1, pv_max / 4):
			anime = true
		if anime:
			queue_redraw()

	func _draw() -> void:
		var pas := _pas()
		var largeur := pas - 5.0
		var hauteur := 20.0
		var biais := 6.0
		var decalage := Vector2(sin(_temps * 70.0) * secousse * 5.0, 3.0)
		var critique := pv > 0 and pv <= maxi(1, pv_max / 4)
		var plein := UiStyle.SANG
		if critique:
			plein = UiStyle.SANG.lerp(Color(1.0, 0.55, 0.45), 0.5 + 0.5 * sin(_temps * 7.0))
		for i in pv_max:
			var x := float(i) * pas + biais + decalage.x
			var y := decalage.y
			var points := PackedVector2Array([
				Vector2(x, y + hauteur), Vector2(x + biais, y), Vector2(x + biais + largeur, y), Vector2(x + largeur, y + hauteur)
			])
			var couleur := Color(1, 1, 1, 0.07)
			if i < pv:
				couleur = plein
			elif float(i) < fantome:
				couleur = Color(1.0, 0.9, 0.8, 0.85).lerp(Color(1, 1, 1, 1), flash)
			draw_colored_polygon(points, couleur)
			if i < pv:
				var reflet := PackedVector2Array([
					Vector2(x + biais * 0.75, y + 4.0), Vector2(x + biais, y), Vector2(x + biais + largeur, y), Vector2(x + biais * 0.75 + largeur, y + 4.0)
				])
				draw_colored_polygon(reflet, Color(1, 1, 1, 0.22))
			var contour := points.duplicate()
			contour.append(points[0])
			draw_polyline(contour, Color(0, 0, 0, 0.55) if i < pv else Color(1, 1, 1, 0.16), 1.2, true)

class JaugeBarre extends Control:
	var ratio := 1.0
	var fantome := 1.0
	var couleur := UiStyle.SANG
	var couleur_fond := Color(1, 1, 1, 0.08)
	var _attente := 0.0

	func regler(valeur: float) -> void:
		valeur = clampf(valeur, 0.0, 1.0)
		if is_equal_approx(valeur, ratio):
			return
		if valeur < ratio:
			fantome = maxf(fantome, ratio)
			_attente = 0.35
		else:
			fantome = valeur
		ratio = valeur
		queue_redraw()

	func _process(delta: float) -> void:
		if fantome > ratio:
			if _attente > 0.0:
				_attente -= delta
			else:
				fantome = move_toward(fantome, ratio, delta * 0.7)
			queue_redraw()

	func _draw() -> void:
		var s := size
		draw_rect(Rect2(Vector2.ZERO, s), couleur_fond)
		if fantome > ratio:
			draw_rect(Rect2(Vector2(s.x * ratio, 0), Vector2(s.x * (fantome - ratio), s.y)), Color(1.0, 0.88, 0.72, 0.75))
		draw_rect(Rect2(Vector2.ZERO, Vector2(s.x * ratio, s.y)), couleur)
		draw_rect(Rect2(Vector2.ZERO, Vector2(s.x * ratio, s.y * 0.4)), Color(1, 1, 1, 0.14))
		draw_rect(Rect2(Vector2.ZERO, s), Color(1, 1, 1, 0.22), false, 1.0)

class ReticuleHud extends Control:
	func _draw() -> void:
		var c := size * 0.5
		draw_arc(c, 9.0, 0.0, TAU, 32, Color(0, 0, 0, 0.35), 3.0, true)
		draw_arc(c, 9.0, 0.0, TAU, 32, Color(1, 1, 1, 0.55), 1.4, true)
		draw_circle(c, 2.0, Color(1, 1, 1, 0.9))

var _segments: JaugeSegments
var _pv_texte: Label
var _lieu: Label
var _etoiles: Label
var _pc: Label
var _bloc_cicatrices: VBoxContainer
var _cicatrices: HBoxContainer
var _arme: Label
var _ligne_conso: HBoxContainer
var _conso: Label
var _ligne_bonus: HBoxContainer
var _bonus_barre: JaugeBarre
var _bonus_texte: Label
var _outils: HBoxContainer
var _grappin: PanelContainer
var _torche: PanelContainer
var _boss: VBoxContainer
var _boss_nom: Label
var _boss_barre: JaugeBarre
var _boss_pv: Label
var _invite: PanelContainer
var _invite_texte: Label
var _reticule: ReticuleHud
var _run: EtatRun = null
var _sale := true
var _minuterie := 0.0
var _signature_cicatrices := "?"
var _bonus_max := 0.0

func _init() -> void:
	UiStyle.plein(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_construire_haut_gauche()
	_construire_haut_droite()
	_construire_bas_gauche()
	_construire_boss()
	_construire_invite()
	_reticule = ReticuleHud.new()
	_reticule.custom_minimum_size = Vector2(24, 24)
	UiStyle.ancrer(_reticule, 0.5, 0.5, 0, 0, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_BOTH)
	add_child(_reticule)
	UiStyle.ignorer_souris(self)

func _construire_haut_gauche() -> void:
	var carte := UiStyle.panneau("CarteHud")
	UiStyle.ancrer(carte, 0, 0, 36, 30, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_END)
	add_child(carte)
	var v := UiStyle.vbox(6)
	carte.add_child(v)
	var ligne := UiStyle.hbox(14)
	v.add_child(ligne)
	_segments = JaugeSegments.new()
	_segments.custom_minimum_size = Vector2(200, 26)
	_segments.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ligne.add_child(_segments)
	_pv_texte = UiStyle.texte("", "Petit", UiStyle.TEXTE, 20)
	_pv_texte.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ligne.add_child(_pv_texte)
	var lieu := UiStyle.hbox(12)
	v.add_child(lieu)
	_lieu = UiStyle.texte("", "Entete", UiStyle.TEXTE_DOUX, 16)
	lieu.add_child(_lieu)
	_etoiles = UiStyle.texte("", "Entete", UiStyle.NOYAU, 16)
	lieu.add_child(_etoiles)

func _construire_haut_droite() -> void:
	var v := UiStyle.vbox(8)
	UiStyle.ancrer(v, 1, 0, -36, 30, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_END)
	add_child(v)
	var carte := UiStyle.panneau("CarteHud")
	carte.size_flags_horizontal = Control.SIZE_SHRINK_END
	v.add_child(carte)
	_pc = UiStyle.texte("", "Valeur", UiStyle.NOYAU_CLAIR, 26)
	_pc.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	carte.add_child(_pc)
	_bloc_cicatrices = UiStyle.vbox(6)
	v.add_child(_bloc_cicatrices)
	var titre := UiStyle.texte("CICATRICES", "Entete", UiStyle.SANG, 14)
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_bloc_cicatrices.add_child(titre)
	_cicatrices = UiStyle.hbox(8)
	_cicatrices.alignment = BoxContainer.ALIGNMENT_END
	_bloc_cicatrices.add_child(_cicatrices)

func _construire_bas_gauche() -> void:
	var carte := UiStyle.panneau("CarteHud")
	carte.custom_minimum_size = Vector2(360, 0)
	UiStyle.ancrer(carte, 0, 1, 36, -32, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BEGIN)
	add_child(carte)
	var v := UiStyle.vbox(8)
	carte.add_child(v)
	var ligne_arme := UiStyle.hbox(12)
	v.add_child(ligne_arme)
	var etiquette := UiStyle.texte("ARME", "Entete", UiStyle.NOYAU, 14)
	etiquette.custom_minimum_size.x = 64
	etiquette.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ligne_arme.add_child(etiquette)
	_arme = UiStyle.texte("", "Grand", UiStyle.TEXTE, 24)
	ligne_arme.add_child(_arme)
	_ligne_conso = UiStyle.hbox(12)
	v.add_child(_ligne_conso)
	var t := UiStyle.touche("R")
	t.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var conteneur_touche := UiStyle.hbox(0)
	conteneur_touche.custom_minimum_size.x = 64
	conteneur_touche.add_child(t)
	_ligne_conso.add_child(conteneur_touche)
	_conso = UiStyle.texte("", "", UiStyle.TEXTE, 20)
	_ligne_conso.add_child(_conso)
	_ligne_bonus = UiStyle.hbox(12)
	v.add_child(_ligne_bonus)
	_bonus_texte = UiStyle.texte("", "Petit", UiStyle.NOYAU_CLAIR, 17)
	_ligne_bonus.add_child(_bonus_texte)
	_bonus_barre = JaugeBarre.new()
	_bonus_barre.couleur = UiStyle.NOYAU
	_bonus_barre.custom_minimum_size = Vector2(140, 6)
	_bonus_barre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bonus_barre.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_ligne_bonus.add_child(_bonus_barre)
	_outils = UiStyle.hbox(8)
	v.add_child(_outils)
	_grappin = _pastille("Grappin", UiStyle.VOILE)
	_outils.add_child(_grappin)
	_torche = _pastille("Torche", UiStyle.NOYAU)
	_outils.add_child(_torche)

func _construire_boss() -> void:
	_boss = UiStyle.vbox(6)
	_boss.custom_minimum_size = Vector2(760, 0)
	UiStyle.ancrer(_boss, 0.5, 0, 0, 34, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_END)
	add_child(_boss)
	var tete := UiStyle.hbox(10)
	_boss.add_child(tete)
	_boss_nom = UiStyle.texte("", "Entete", UiStyle.TEXTE, 22)
	_boss_nom.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tete.add_child(_boss_nom)
	_boss_pv = UiStyle.texte("", "Petit", UiStyle.TEXTE_DOUX, 17)
	_boss_pv.size_flags_vertical = Control.SIZE_SHRINK_END
	tete.add_child(_boss_pv)
	_boss_barre = JaugeBarre.new()
	_boss_barre.couleur = Color(0.85, 0.22, 0.16)
	_boss_barre.couleur_fond = Color(0, 0, 0, 0.55)
	_boss_barre.custom_minimum_size = Vector2(760, 16)
	_boss.add_child(_boss_barre)
	_boss.visible = false

func _construire_invite() -> void:
	_invite = UiStyle.panneau("CarteHud")
	UiStyle.ancrer(_invite, 0.5, 1, 0, -170, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_BEGIN)
	add_child(_invite)
	var h := UiStyle.hbox(12)
	_invite.add_child(h)
	var t := UiStyle.touche("E / Y")
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(t)
	_invite_texte = UiStyle.texte("", "", UiStyle.TEXTE, 22)
	h.add_child(_invite_texte)
	_invite.visible = false

func _pastille(contenu: String, couleur: Color) -> PanelContainer:
	var p := UiStyle.panneau("Pastille")
	var h := UiStyle.hbox(6)
	p.add_child(h)
	var point := ColorRect.new()
	point.color = couleur
	point.custom_minimum_size = Vector2(8, 8)
	point.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(point)
	h.add_child(UiStyle.texte(contenu, "", UiStyle.TEXTE, 16))
	return p

func marquer() -> void:
	_sale = true

func _surveiller_run() -> void:
	if Flux.run == _run:
		return
	if _run != null and _run.change.is_connected(marquer):
		_run.change.disconnect(marquer)
	_run = Flux.run
	if _run != null:
		_run.change.connect(marquer)
	_sale = true

func _process(delta: float) -> void:
	_surveiller_run()
	if not visible or _run == null:
		return
	_minuterie -= delta
	if _sale or _minuterie <= 0.0:
		_sale = false
		_minuterie = 0.25
		_rafraichir()
	_maj_bonus()
	_maj_boss()
	_maj_invite()

func _rafraichir() -> void:
	var run := _run
	_segments.regler(run.pv, run.pv_max())
	_pv_texte.text = "%d / %d" % [run.pv, run.pv_max()]
	var id_arme := String(run.equipement.get("arme", ""))
	_arme.text = Donnees.nom_objet(id_arme) if id_arme != "" else "Mains nues"
	var id_conso := String(run.equipement.get("consommable", ""))
	_ligne_conso.visible = id_conso != ""
	if id_conso != "":
		_conso.text = "%s  ×%d" % [Donnees.nom_objet(id_conso), int(run.consommables.get(id_conso, 0))]
	_grappin.visible = run.a_grappin()
	_torche.visible = run.a_torche()
	_outils.visible = _grappin.visible or _torche.visible
	_pc.text = "✦ %d PC" % Flux.meta.pc
	_lieu.text = nom_lieu().to_upper()
	_etoiles.text = ""
	if Flux.biome_courant != "":
		_etoiles.text = "★".repeat(int(Donnees.biome(Flux.biome_courant).get("etoiles", 0)))
	var signature := ",".join(PackedStringArray(run.cicatrices))
	if signature != _signature_cicatrices:
		_signature_cicatrices = signature
		_reconstruire_cicatrices(run)

func _reconstruire_cicatrices(run: EtatRun) -> void:
	for enfant in _cicatrices.get_children():
		_cicatrices.remove_child(enfant)
		enfant.queue_free()
	_bloc_cicatrices.visible = not run.cicatrices.is_empty()
	var types: Dictionary = Donnees.dico("cicatrices").get("types", {})
	var comptes := {}
	for id in run.cicatrices:
		comptes[id] = int(comptes.get(id, 0)) + 1
	for cle in comptes:
		var id := String(cle)
		var infos: Dictionary = types.get(id, {})
		var nom := UiStyle.nom_court_cicatrice(String(infos.get("nom", id)))
		if int(comptes[cle]) > 1:
			nom += " ×%d" % int(comptes[cle])
		var p := _pastille(nom, UiStyle.couleur_cicatrice(id))
		p.tooltip_text = "%s\n%s" % [String(infos.get("nom", id)), String(infos.get("texte", ""))]
		_cicatrices.add_child(p)
	UiStyle.ignorer_souris(_cicatrices)

func _maj_bonus() -> void:
	var restant := _run.bonus_restant
	if restant <= 0.0:
		_bonus_max = 0.0
		_ligne_bonus.visible = false
		return
	_bonus_max = maxf(_bonus_max, restant)
	_ligne_bonus.visible = true
	_bonus_texte.text = "Dégâts ×%s · %d s" % [str(snappedf(_run.bonus_degats, 0.1)), int(ceil(restant))]
	_bonus_barre.regler(restant / maxf(0.01, _bonus_max))

func _maj_boss() -> void:
	if not is_instance_valid(Flux.boss_actif):
		_boss.visible = false
		return
	var b: Node = Flux.boss_actif
	var pv := int(b.get("pv"))
	var pv_max := maxi(1, int(b.get("pv_max")))
	_boss.visible = true
	_boss_nom.text = String(b.get("nom")).to_upper()
	_boss_pv.text = "%d / %d" % [maxi(0, pv), pv_max]
	_boss_barre.regler(float(pv) / float(pv_max))

func _maj_invite() -> void:
	var texte := ""
	var j: Node = Flux.joueur()
	if j != null and j.has_method("interactif_proche"):
		var cible: Variant = j.call("interactif_proche")
		if cible is Object and is_instance_valid(cible) and (cible as Object).has_method("invite"):
			texte = String((cible as Object).call("invite"))
	_invite.visible = texte != ""
	if texte != "":
		_invite_texte.text = texte

func nom_lieu() -> String:
	if Flux.biome_courant != "":
		return String(Donnees.biome(Flux.biome_courant).get("nom", Flux.biome_courant))
	match Flux.lieu:
		"hub":
			return "Le Hub"
		"voile":
			return "L'Arène du Voile"
		"miroir":
			return String(Donnees.dico("miroir").get("base", {}).get("nom", "Le Miroir du Noyau"))
		"titre":
			return "Écran titre"
		"fin":
			return "Fin du run"
	return Flux.lieu
