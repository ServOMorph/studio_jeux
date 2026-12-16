class_name UiMenus
extends Control

const VERBES: Array[String] = ["bouger", "courir", "sauter", "attaquer", "miner", "interagir", "consommable", "établi", "équipement", "pause", "grappin", "caméra"]

var interface: InterfaceJeu
var _fond: Control
var _contenu: Control
var _confirmation: Control
var _question: Label
var _bouton_annuler: Button
var _bouton_confirmer: Button
var _action_confirmee: Callable
var _focus_avant: Control
var _premier: Control
var _groupes: Array[Dictionary] = []
var _menu := ""
var _donnees := {}
var _fond_menu := ""
var _verrou := false

func _init() -> void:
	UiStyle.plein(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_fond = Control.new()
	UiStyle.plein(_fond)
	_fond.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_fond)
	_contenu = Control.new()
	UiStyle.plein(_contenu)
	_contenu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_contenu)
	_construire_confirmation()

func menu() -> String:
	return _menu

func construire(nom: String, donnees: Dictionary) -> void:
	var cle := ""
	if nom == _menu and visible:
		cle = _cle_focus()
	var nouveau := nom != _menu or not visible
	_menu = nom
	_donnees = donnees
	_verrou = false
	_confirmation.visible = false
	_vider_contenu()
	_construire_fond(nom)
	_premier = null
	_groupes.clear()
	match nom:
		"titre":
			_menu_titre()
		"pause":
			_menu_pause()
		"equipement":
			_menu_equipement()
		"artisanat":
			_menu_artisanat()
		"grimoire":
			_menu_grimoire()
		"options":
			_menu_options()
		"controles":
			_menu_controles()
		"fin":
			_menu_fin()
		_:
			_menu_inconnu(nom)
	visible = true
	_appliquer_chaines()
	if nouveau:
		_animer_entree()
	_appliquer_focus(cle)

func rafraichir() -> void:
	if visible and _menu != "":
		construire(_menu, _donnees)

func vider() -> void:
	_menu = ""
	_donnees = {}
	_confirmation.visible = false
	_vider_contenu()
	visible = false

func confirmation_ouverte() -> bool:
	return _confirmation.visible

func annuler_confirmation() -> void:
	_confirmation.visible = false
	if _focus_avant != null and is_instance_valid(_focus_avant) and _focus_avant.is_inside_tree():
		_focus_avant.grab_focus()
	else:
		_appliquer_focus("")

func _vider_contenu() -> void:
	for enfant in _contenu.get_children():
		_contenu.remove_child(enfant)
		enfant.queue_free()

func _construire_fond(nom: String) -> void:
	var genre := "titre" if nom == "titre" else ("fin" if nom == "fin" else "jeu")
	if genre == _fond_menu:
		return
	_fond_menu = genre
	for enfant in _fond.get_children():
		_fond.remove_child(enfant)
		enfant.queue_free()
	if genre == "titre":
		_fond.add_child(UiStyle.degrade(
			PackedColorArray([Color(0.01, 0.008, 0.012, 0.88), Color(0.01, 0.008, 0.012, 0.6), Color(0.01, 0.008, 0.012, 0.0)]),
			PackedFloat32Array([0.0, 0.32, 0.62]), Vector2(0, 0.5), Vector2(1, 0.5)))
		_fond.add_child(UiStyle.degrade(
			PackedColorArray([Color(0, 0, 0, 0.0), Color(0, 0, 0, 0.55)]),
			PackedFloat32Array([0.55, 1.0]), Vector2(0.5, 0.5), Vector2(1.05, 1.05), true))
	else:
		var voile := ColorRect.new()
		voile.color = Color(0.012, 0.01, 0.016, 0.62 if genre == "jeu" else 0.5)
		voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiStyle.plein(voile)
		_fond.add_child(voile)
		_fond.add_child(UiStyle.degrade(
			PackedColorArray([Color(0, 0, 0, 0.0), Color(0, 0, 0, 0.7)]),
			PackedFloat32Array([0.45, 1.0]), Vector2(0.5, 0.5), Vector2(1.05, 1.05), true))

func _animer_entree() -> void:
	if not is_inside_tree():
		return
	_contenu.modulate.a = 0.0
	_contenu.position.y = 18.0
	var tw := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_parallel(true)
	tw.tween_property(_contenu, "modulate:a", 1.0, 0.18)
	tw.tween_property(_contenu, "position:y", 0.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _cle_focus() -> String:
	if not is_inside_tree():
		return ""
	var f := get_viewport().gui_get_focus_owner()
	if f != null and _contenu.is_ancestor_of(f) and f.has_meta("cle"):
		return String(f.get_meta("cle"))
	return ""

func _trouver_cle(n: Node, cle: String) -> Control:
	for enfant in n.get_children():
		if enfant is Control and enfant.has_meta("cle") and String(enfant.get_meta("cle")) == cle:
			return enfant as Control
		var trouve := _trouver_cle(enfant, cle)
		if trouve != null:
			return trouve
	return null

func _premier_focusable(n: Node) -> Control:
	for enfant in n.get_children():
		if enfant is Control and _focusable(enfant as Control):
			return enfant as Control
		var trouve := _premier_focusable(enfant)
		if trouve != null:
			return trouve
	return null

func _focusable(c: Control) -> bool:
	if c.focus_mode == Control.FOCUS_NONE or not c.visible:
		return false
	if c is BaseButton and (c as BaseButton).disabled:
		return false
	return true

func _appliquer_focus(cle: String) -> void:
	var cible: Control = null
	if cle != "":
		cible = _trouver_cle(_contenu, cle)
		if cible != null and not _focusable(cible):
			cible = null
	if cible == null and _premier != null and _focusable(_premier):
		cible = _premier
	if cible == null:
		cible = _premier_focusable(_contenu)
	if cible != null and is_inside_tree():
		_focus_differe.call_deferred(cible)

func _focus_differe(cible: Control) -> void:
	if is_instance_valid(cible) and cible.is_inside_tree() and cible.is_visible_in_tree():
		cible.grab_focus()

func _chainer(liste: Array, vertical: bool = true) -> void:
	_groupes.append({"liste": liste, "vertical": vertical})

func _appliquer_chaines() -> void:
	for groupe in _groupes:
		var liste: Array[Control] = []
		for element in groupe["liste"]:
			if element is Control and is_instance_valid(element) and _focusable(element as Control):
				liste.append(element as Control)
		var n := liste.size()
		if n == 0:
			continue
		var vertical := bool(groupe["vertical"])
		for i in n:
			var a := liste[i]
			var suivant := a.get_path_to(liste[(i + 1) % n])
			var precedent := a.get_path_to(liste[(i - 1 + n) % n])
			if vertical:
				a.focus_neighbor_bottom = suivant
				a.focus_neighbor_top = precedent
			else:
				a.focus_neighbor_right = suivant
				a.focus_neighbor_left = precedent
			a.focus_next = suivant
			a.focus_previous = precedent

func _bouton(texte: String, cle: String, action: Callable, variation: String = "BoutonMenu", son_valider: bool = true) -> Button:
	var b := UiStyle.bouton(texte, variation)
	b.set_meta("cle", cle)
	b.pressed.connect(_activer.bind(action, son_valider))
	return b

func _activer(action: Callable, son_valider: bool) -> void:
	if _verrou or _confirmation.visible:
		return
	if son_valider:
		interface.son("menu_valider")
	action.call()

func _desactiver(b: Button, raison: String = "") -> void:
	b.disabled = true
	b.focus_mode = Control.FOCUS_NONE
	if raison != "":
		b.tooltip_text = raison

func _centre(largeur: float) -> PanelContainer:
	var centre := CenterContainer.new()
	UiStyle.plein(centre)
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_contenu.add_child(centre)
	var p := UiStyle.panneau()
	p.custom_minimum_size.x = largeur
	centre.add_child(p)
	return p

func _entete(titre: String, sous_titre: String = "", couleur: Color = UiStyle.TEXTE) -> VBoxContainer:
	var v := UiStyle.vbox(6)
	var t := UiStyle.texte(titre.to_upper(), "Titre", couleur, 46)
	v.add_child(t)
	if sous_titre != "":
		v.add_child(UiStyle.texte(sous_titre, "SousTitre"))
	v.add_child(UiStyle.filet(420, Color(UiStyle.NOYAU, 0.7)))
	return v

func _pied(boutons: Array, aide: String = "Échap / B : retour") -> HBoxContainer:
	var h := UiStyle.hbox(16)
	var a := UiStyle.texte(aide, "Faible", null, 17)
	a.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(a)
	h.add_child(UiStyle.espaceur())
	for b in boutons:
		h.add_child(b as Control)
	return h

func _bouton_retour(libelle: String = "Retour") -> Button:
	var b := _bouton(libelle, "retour", interface.retour, "")
	b.custom_minimum_size.x = 200
	return b

func _menu_inconnu(nom: String) -> void:
	var p := _centre(600)
	var v := UiStyle.vbox(18)
	p.add_child(v)
	v.add_child(_entete(nom))
	var r := _bouton_retour("Fermer")
	v.add_child(_pied([r]))
	_premier = r

func _menu_titre() -> void:
	var colonne := UiStyle.vbox(0)
	colonne.anchor_left = 0.0
	colonne.anchor_right = 0.0
	colonne.anchor_top = 0.0
	colonne.anchor_bottom = 1.0
	colonne.offset_left = 150.0
	colonne.offset_right = 790.0
	colonne.alignment = BoxContainer.ALIGNMENT_CENTER
	_contenu.add_child(colonne)

	var titre := UiStyle.texte("COREDIVE", "Titre", UiStyle.NOYAU, 104)
	titre.add_theme_color_override("font_shadow_color", Color(1.0, 0.35, 0.05, 0.35))
	titre.add_theme_constant_override("shadow_outline_size", 18)
	titre.add_theme_constant_override("shadow_offset_x", 0)
	titre.add_theme_constant_override("shadow_offset_y", 0)
	colonne.add_child(titre)
	var sous := UiStyle.texte("C H A L L E N G E", "Entete", UiStyle.TEXTE, 30)
	colonne.add_child(sous)
	colonne.add_child(UiStyle.vide(0, 18))
	colonne.add_child(UiStyle.filet(520, Color(UiStyle.NOYAU, 0.8)))
	colonne.add_child(UiStyle.vide(0, 14))
	colonne.add_child(UiStyle.texte("Descends vers le Noyau. Meurs. Reviens marqué.", "SousTitre", UiStyle.TEXTE_DOUX, 22))
	colonne.add_child(UiStyle.vide(0, 54))

	var boutons := UiStyle.vbox(12)
	boutons.custom_minimum_size.x = 440
	boutons.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	colonne.add_child(boutons)
	var liste: Array = []
	var existe := Flux.meta.existe()
	if existe:
		var continuer := _bouton("Continuer", "continuer", _lancer.bind(Flux.continuer))
		boutons.add_child(continuer)
		liste.append(continuer)
	var nouvelle := _bouton("Nouvelle partie", "nouvelle", _nouvelle_partie.bind(existe))
	boutons.add_child(nouvelle)
	liste.append(nouvelle)
	var options := _bouton("Options", "options", interface.ouvrir.bind("options", {}))
	boutons.add_child(options)
	liste.append(options)
	var controles := _bouton("Contrôles", "controles", interface.ouvrir.bind("controles", {}))
	boutons.add_child(controles)
	liste.append(controles)
	var quitter := _bouton("Quitter", "quitter", Flux.quitter)
	boutons.add_child(quitter)
	liste.append(quitter)
	for b in liste:
		(b as Button).alignment = HORIZONTAL_ALIGNMENT_LEFT
	_chainer(liste)
	_premier = liste[0]

	colonne.add_child(UiStyle.vide(0, 48))
	var stats := UiStyle.hbox(28)
	colonne.add_child(stats)
	stats.add_child(_stat("PC", "✦ %d" % Flux.meta.pc, UiStyle.NOYAU_CLAIR))
	stats.add_child(_stat("RUNS", str(Flux.meta.runs), UiStyle.TEXTE))
	stats.add_child(_stat("VICTOIRES", str(Flux.meta.victoires), UiStyle.VOILE))

func _stat(etiquette: String, valeur: String, couleur: Color) -> VBoxContainer:
	var v := UiStyle.vbox(2)
	v.add_child(UiStyle.texte(etiquette, "Entete", UiStyle.TEXTE_FAIBLE, 14))
	v.add_child(UiStyle.texte(valeur, "Valeur", couleur, 28))
	return v

func _lancer(action: Callable) -> void:
	_verrou = true
	action.call()

func _nouvelle_partie(existe: bool) -> void:
	if not existe:
		_lancer(Flux.nouvelle_partie)
		return
	_confirmer("Commencer une nouvelle partie effacera définitivement ta progression : PC, recettes découvertes et maîtrisées, runs et victoires.", "Tout effacer", _lancer.bind(Flux.nouvelle_partie))

func _menu_pause() -> void:
	var p := _centre(1240)
	var v := UiStyle.vbox(24)
	p.add_child(v)
	v.add_child(_entete("Pause", interface.hud.nom_lieu()))
	var h := UiStyle.hbox(0)
	v.add_child(h)
	var boutons := UiStyle.vbox(12)
	boutons.custom_minimum_size.x = 400
	h.add_child(boutons)
	var liste: Array = []
	var reprendre := _bouton("Reprendre", "reprendre", interface.fermer)
	var equipement := _bouton("Équipement", "equipement", interface.ouvrir.bind("equipement", {}))
	var options := _bouton("Options", "options", interface.ouvrir.bind("options", {}))
	var controles := _bouton("Contrôles", "controles", interface.ouvrir.bind("controles", {}))
	var abandonner := _bouton("Abandonner le run", "abandonner", _confirmer.bind("Abandonner ce run ? Tes PC seront comptés avec la pénalité d'échec.", "Abandonner", _quitter_jeu.bind(Flux.abandonner_run)), "BoutonMenu")
	var titre := _bouton("Écran titre", "titre", _confirmer.bind("Revenir à l'écran titre ? Le run en cours sera perdu.", "Écran titre", _quitter_jeu.bind(Flux.aller_titre)), "BoutonMenu")
	for b in [reprendre, equipement, options, controles, abandonner, titre]:
		(b as Button).alignment = HORIZONTAL_ALIGNMENT_LEFT
		boutons.add_child(b as Button)
		liste.append(b)
	_chainer(liste)
	_premier = reprendre
	h.add_child(VSeparator.new())
	var infos := UiStyle.vbox(14)
	infos.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(infos)
	infos.add_child(UiStyle.texte("MATÉRIAUX", "Entete"))
	infos.add_child(_grille_materiaux(3))
	infos.add_child(UiStyle.vide(0, 8))
	infos.add_child(UiStyle.texte("CICATRICES", "Entete", UiStyle.SANG))
	infos.add_child(_liste_cicatrices())
	v.add_child(_pied([], "Échap / Start : reprendre"))

func _quitter_jeu(action: Callable) -> void:
	_verrou = true
	interface.fermer_sans_reprendre()
	action.call()

func _grille_materiaux(colonnes: int) -> Control:
	var run := Flux.run
	var ids: Array[String] = []
	for id in Donnees.dico("materiaux"):
		if run.quantite(String(id)) > 0:
			ids.append(String(id))
	for id in run.materiaux:
		if not String(id) in ids and run.quantite(String(id)) > 0:
			ids.append(String(id))
	if ids.is_empty():
		return UiStyle.texte("Aucun matériau pour l'instant.", "Faible")
	var g := GridContainer.new()
	g.columns = colonnes
	g.add_theme_constant_override("h_separation", 26)
	for id in ids:
		var ligne := UiStyle.hbox(8)
		ligne.custom_minimum_size.x = 220
		var nom := UiStyle.texte(Donnees.nom_objet(id), "", UiStyle.TEXTE, 20)
		nom.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ligne.add_child(nom)
		ligne.add_child(UiStyle.texte("×%d" % run.quantite(id), "", UiStyle.NOYAU_CLAIR, 20))
		g.add_child(ligne)
	return g

func _liste_cicatrices() -> Control:
	var run := Flux.run
	if run.cicatrices.is_empty():
		return UiStyle.texte("Aucune cicatrice.", "Faible")
	var v := UiStyle.vbox(8)
	var types: Dictionary = Donnees.dico("cicatrices").get("types", {})
	for id in run.cicatrices:
		var infos: Dictionary = types.get(id, {})
		var ligne := UiStyle.hbox(12)
		var point := ColorRect.new()
		point.color = UiStyle.couleur_cicatrice(id)
		point.custom_minimum_size = Vector2(10, 10)
		point.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ligne.add_child(point)
		ligne.add_child(UiStyle.texte(String(infos.get("nom", id)), "", UiStyle.TEXTE, 20))
		var effet := UiStyle.texte(String(infos.get("texte", "")), "Petit")
		effet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		effet.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		ligne.add_child(effet)
		v.add_child(ligne)
	return v

func _menu_equipement() -> void:
	var run := Flux.run
	var p := _centre(1640)
	var v := UiStyle.vbox(22)
	p.add_child(v)
	v.add_child(_entete("Équipement"))
	var stats := UiStyle.hbox(14)
	v.add_child(stats)
	stats.add_child(_chip_stat("Vie", "%d / %d" % [run.pv, run.pv_max()], UiStyle.SANG))
	stats.add_child(_chip_stat("Dégâts", str(run.degats()), UiStyle.NOYAU))
	stats.add_child(_chip_stat("Réduction", str(run.reduction()), UiStyle.TEXTE))
	stats.add_child(_chip_stat("Pioche", "niv. %d" % run.niveau_pioche(), UiStyle.TEXTE))
	if run.bonus_restant > 0.0:
		stats.add_child(_chip_stat("Bonus", "×%s · %d s" % [str(snappedf(run.bonus_degats, 0.1)), int(ceil(run.bonus_restant))], UiStyle.NOYAU_CLAIR))
	var colonnes := UiStyle.hbox(14)
	v.add_child(colonnes)
	var fermer := _bouton_retour("Retour" if interface.a_precedent() else "Fermer")
	var premier: Control = null
	for emplacement in EtatRun.EMPLACEMENTS:
		var carte := UiStyle.panneau("Carte")
		carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		carte.custom_minimum_size.x = 290
		colonnes.add_child(carte)
		var col := UiStyle.vbox(8)
		carte.add_child(col)
		col.add_child(UiStyle.texte(String(UiStyle.NOMS_EMPLACEMENT.get(emplacement, emplacement)).to_upper(), "Entete"))
		col.add_child(UiStyle.vide(0, 2))
		var equipe := String(run.equipement.get(emplacement, ""))
		var groupe: Array = []
		for id in run.objets_pour(emplacement):
			var texte := Donnees.nom_objet(id)
			if emplacement == "consommable":
				texte += "  ×%d" % int(run.consommables.get(id, 0))
			var b := _bouton(("✦ " if id == equipe else "") + texte, "equip:%s:%s" % [emplacement, id], _equiper.bind(emplacement, id), "BoutonActif" if id == equipe else "BoutonChoix")
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			b.tooltip_text = _description_objet(id)
			col.add_child(b)
			groupe.append(b)
			if id == equipe and premier == null and emplacement == "arme":
				premier = b
		var aucun := _bouton(("✦ " if equipe == "" else "") + "Aucun", "equip:%s:" % emplacement, _equiper.bind(emplacement, ""), "BoutonActif" if equipe == "" else "BoutonChoix")
		aucun.alignment = HORIZONTAL_ALIGNMENT_LEFT
		col.add_child(aucun)
		groupe.append(aucun)
		if premier == null:
			premier = groupe[0]
		groupe.append(fermer)
		_chainer(groupe)
	var utilitaires: Array[String] = []
	for r in Donnees.recettes():
		if String(r.get("emplacement", "")) == "utilitaire" and run.possedes.has(String(r["id"])):
			utilitaires.append(String(r["nom"]))
	var ligne := UiStyle.hbox(12)
	v.add_child(ligne)
	ligne.add_child(UiStyle.texte("UTILITAIRES", "Entete", UiStyle.TEXTE_DOUX, 15))
	ligne.add_child(UiStyle.texte(" · ".join(PackedStringArray(utilitaires)) if not utilitaires.is_empty() else "Aucun", "Petit" if not utilitaires.is_empty() else "Faible"))
	v.add_child(_pied([fermer], "Échap / B : retour   ·   Tab : fermer"))
	_premier = premier

func _chip_stat(etiquette: String, valeur: String, couleur: Color) -> PanelContainer:
	var p := UiStyle.panneau("Carte")
	var h := UiStyle.hbox(10)
	p.add_child(h)
	var e := UiStyle.texte(etiquette.to_upper(), "Entete", UiStyle.TEXTE_FAIBLE, 14)
	e.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(e)
	h.add_child(UiStyle.texte(valeur, "Valeur", couleur, 24))
	return p

func _description_objet(id: String) -> String:
	var r := Donnees.recette(id)
	if r.is_empty():
		return ""
	return "%s · %s" % [String(UiStyle.NOMS_RARETE.get(String(r.get("rarete", "")), "")), String(UiStyle.NOMS_EMPLACEMENT.get(String(r.get("emplacement", "")), ""))]

func _equiper(emplacement: String, id: String) -> void:
	if not Flux.run.equiper(emplacement, id):
		interface.son("menu_refus")
	rafraichir()

func _menu_artisanat() -> void:
	var niveau := int(_donnees.get("niveau", 1))
	var run := Flux.run
	var p := _centre(1500)
	var v := UiStyle.vbox(20)
	p.add_child(v)
	var tete := UiStyle.hbox(20)
	v.add_child(tete)
	tete.add_child(_entete("Établi", "Niveau %d" % niveau))
	var h := UiStyle.hbox(0)
	v.add_child(h)
	var defile := ScrollContainer.new()
	defile.custom_minimum_size = Vector2(980, 600)
	defile.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	defile.follow_focus = true
	h.add_child(defile)
	var liste := UiStyle.vbox(10)
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	defile.add_child(liste)
	var ids := Artisanat.liste(Flux.meta, niveau)
	var groupe: Array = []
	if ids.is_empty():
		liste.add_child(UiStyle.texte("Aucune recette maîtrisée pour cet établi.", "Faible"))
	for id in ids:
		var r := Donnees.recette(id)
		var carte := UiStyle.panneau("Carte")
		carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		liste.add_child(carte)
		var ligne := UiStyle.hbox(16)
		carte.add_child(ligne)
		var gauche := UiStyle.vbox(6)
		gauche.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ligne.add_child(gauche)
		var nom_ligne := UiStyle.hbox(12)
		gauche.add_child(nom_ligne)
		nom_ligne.add_child(UiStyle.texte(String(r.get("nom", id)), "Grand", UiStyle.couleur_rarete(String(r.get("rarete", ""))), 24))
		var place := UiStyle.texte("%s · %s" % [String(UiStyle.NOMS_EMPLACEMENT.get(String(r.get("emplacement", "")), "")), String(UiStyle.NOMS_RARETE.get(String(r.get("rarete", "")), ""))], "Faible", null, 16)
		place.size_flags_vertical = Control.SIZE_SHRINK_END
		nom_ligne.add_child(place)
		var mats := UiStyle.hbox(18)
		gauche.add_child(mats)
		var besoins: Dictionary = r.get("materiaux", {})
		for mat in besoins:
			var requis := int(besoins[mat])
			var possede := run.quantite(String(mat))
			var couleur := UiStyle.SUCCES if possede >= requis else UiStyle.DANGER
			var m := UiStyle.hbox(6)
			m.add_child(UiStyle.texte(Donnees.nom_objet(String(mat)), "Petit", UiStyle.TEXTE_DOUX, 18))
			m.add_child(UiStyle.texte("%d/%d" % [possede, requis], "", couleur, 18))
			mats.add_child(m)
		var raison := Artisanat.raison_refus(id, run, Flux.meta, niveau)
		var droite := UiStyle.vbox(4)
		droite.custom_minimum_size.x = 230
		droite.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ligne.add_child(droite)
		var b := _bouton("Fabriquer", "fab:%s" % id, _fabriquer.bind(id, niveau), "", false)
		droite.add_child(b)
		if raison != "":
			_desactiver(b, raison)
			var l := UiStyle.texte(raison, "Petit", UiStyle.DANGER if raison == "Matériaux manquants" else UiStyle.TEXTE_FAIBLE, 16)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			droite.add_child(l)
		else:
			groupe.append(b)
	h.add_child(VSeparator.new())
	var cote := UiStyle.vbox(12)
	cote.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(cote)
	cote.add_child(UiStyle.texte("MATÉRIAUX", "Entete"))
	cote.add_child(_grille_materiaux(1))
	var fermer := _bouton_retour("Fermer")
	groupe.append(fermer)
	_chainer(groupe)
	v.add_child(_pied([fermer], "Échap / B : fermer"))
	_premier = groupe[0]

func _fabriquer(id: String, niveau: int) -> void:
	if Artisanat.fabriquer(id, Flux.run, Flux.meta, niveau):
		interface.son("fabrication")
		Flux.emettre("fabrication", {"id": id})
	else:
		interface.son("menu_refus")
	rafraichir()

func _menu_grimoire() -> void:
	var meta := Flux.meta
	var p := _centre(1400)
	var v := UiStyle.vbox(20)
	p.add_child(v)
	var tete := UiStyle.hbox(20)
	v.add_child(tete)
	var total := Donnees.recettes().size()
	var maitrisees := 0
	for r in Donnees.recettes():
		if meta.maitrisee(String(r["id"])):
			maitrisees += 1
	tete.add_child(_entete("Grimoire", "%d / %d recettes maîtrisées" % [maitrisees, total]))
	tete.add_child(UiStyle.espaceur())
	var pc := _stat("PC DISPONIBLES", "✦ %d" % meta.pc, UiStyle.NOYAU_CLAIR)
	pc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tete.add_child(pc)
	var defile := ScrollContainer.new()
	defile.custom_minimum_size = Vector2(1300, 600)
	defile.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	defile.follow_focus = true
	v.add_child(defile)
	var liste := UiStyle.vbox(8)
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	defile.add_child(liste)
	var groupe: Array = []
	for rarete in UiStyle.RARETES:
		var recettes: Array = []
		for r in Donnees.recettes():
			if String(r.get("rarete", "")) == rarete:
				recettes.append(r)
		if recettes.is_empty():
			continue
		var couleur := UiStyle.couleur_rarete(rarete)
		var section := UiStyle.hbox(12)
		if liste.get_child_count() > 0:
			liste.add_child(UiStyle.vide(0, 8))
		liste.add_child(section)
		var losange := ColorRect.new()
		losange.color = couleur
		losange.custom_minimum_size = Vector2(10, 10)
		losange.pivot_offset = Vector2(5, 5)
		losange.rotation_degrees = 45
		losange.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		section.add_child(losange)
		section.add_child(UiStyle.texte(String(UiStyle.NOMS_RARETE.get(rarete, rarete)).to_upper(), "Entete", couleur, 18))
		var compte := 0
		for r in recettes:
			if meta.maitrisee(String(r["id"])):
				compte += 1
		section.add_child(UiStyle.texte("%d / %d" % [compte, recettes.size()], "Faible", null, 16))
		for r in recettes:
			var b := _ligne_grimoire(r as Dictionary, liste)
			if b != null:
				groupe.append(b)
	var fermer := _bouton_retour("Retour" if interface.a_precedent() else "Fermer")
	groupe.append(fermer)
	_chainer(groupe)
	v.add_child(_pied([fermer]))
	_premier = groupe[0]

func _ligne_grimoire(r: Dictionary, liste: VBoxContainer) -> Button:
	var meta := Flux.meta
	var id := String(r["id"])
	var etat := meta.etat_recette(id)
	var couleur := UiStyle.couleur_rarete(String(r.get("rarete", "")))
	var carte := UiStyle.panneau("Carte")
	carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	liste.add_child(carte)
	var ligne := UiStyle.hbox(16)
	carte.add_child(ligne)
	var gauche := UiStyle.vbox(2)
	gauche.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(gauche)
	var emplacement := String(UiStyle.NOMS_EMPLACEMENT.get(String(r.get("emplacement", "")), ""))
	var bouton: Button = null
	if etat == "inconnue":
		gauche.add_child(UiStyle.texte("? ? ?", "Grand", UiStyle.TEXTE_FAIBLE, 22))
		gauche.add_child(UiStyle.texte("Source : %s" % _source(String(r.get("decouverte", ""))), "Faible", null, 16))
	else:
		gauche.add_child(UiStyle.texte(String(r.get("nom", id)), "Grand", couleur, 22))
		var details := "%s · Établi niv. %d" % [emplacement, int(r.get("niveau_etabli", 1))]
		gauche.add_child(UiStyle.texte(details, "Faible", null, 16))
	var droite := UiStyle.hbox(10)
	droite.custom_minimum_size.x = 300
	droite.alignment = BoxContainer.ALIGNMENT_END
	droite.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ligne.add_child(droite)
	match etat:
		"inconnue":
			droite.add_child(UiStyle.texte("Non découverte", "Faible", null, 17))
		"decouverte":
			var cout := int(r.get("cout_pc", 0))
			bouton = _bouton("Maîtriser — %d PC" % cout, "maitrise:%s" % id, _maitriser.bind(id), "", false)
			bouton.custom_minimum_size.x = 280
			droite.add_child(bouton)
			if meta.pc < cout:
				_desactiver(bouton, "PC insuffisants")
				bouton = null
		_:
			droite.add_child(UiStyle.texte("✦ Maîtrisée", "Entete", UiStyle.SUCCES, 17))
	return bouton

func _source(source: String) -> String:
	if source == "starter":
		return "recette de départ"
	return source

func _maitriser(id: String) -> void:
	if Flux.meta.maitriser(id):
		interface.son("maitrise_recette")
		Flux.emettre("maitrise", {"id": id})
	else:
		interface.son("menu_refus")
	rafraichir()

func _menu_options() -> void:
	var p := _centre(900)
	var v := UiStyle.vbox(22)
	p.add_child(v)
	v.add_child(_entete("Options"))
	var grille := GridContainer.new()
	grille.columns = 3
	grille.add_theme_constant_override("h_separation", 28)
	grille.add_theme_constant_override("v_separation", 22)
	v.add_child(grille)
	var musique := _ligne_volume(grille, "Volume de la musique", "volume_musique")
	var effets := _ligne_volume(grille, "Volume des effets", "volume_effets")
	var etiquette_plein := UiStyle.texte("Plein écran", "Grand", UiStyle.TEXTE, 22)
	grille.add_child(etiquette_plein)
	var plein := CheckButton.new()
	plein.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_surligner(plein, etiquette_plein)
	plein.button_pressed = bool(Flux.reglages.get("plein_ecran", true))
	plein.text = "Activé" if plein.button_pressed else "Désactivé"
	plein.set_meta("cle", "plein_ecran")
	plein.focus_mode = Control.FOCUS_ALL
	plein.toggled.connect(_basculer_plein_ecran.bind(plein))
	grille.add_child(plein)
	grille.add_child(Control.new())
	var retour := _bouton_retour()
	_chainer([musique, effets, plein, retour])
	v.add_child(UiStyle.vide(0, 6))
	v.add_child(_pied([retour], "Flèches : régler   ·   Échap / B : retour"))
	_premier = musique

func _ligne_volume(grille: GridContainer, libelle: String, cle: String) -> HSlider:
	var etiquette := UiStyle.texte(libelle, "Grand", UiStyle.TEXTE, 22)
	grille.add_child(etiquette)
	var s := HSlider.new()
	_surligner(s, etiquette)
	s.min_value = 0.0
	s.max_value = 1.0
	s.step = 0.05
	s.value = float(Flux.reglages.get(cle, 0.8))
	s.custom_minimum_size = Vector2(380, 28)
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.focus_mode = Control.FOCUS_ALL
	s.set_meta("cle", cle)
	grille.add_child(s)
	var valeur := UiStyle.texte("%d %%" % int(round(s.value * 100.0)), "Valeur", UiStyle.NOYAU_CLAIR, 22)
	valeur.custom_minimum_size.x = 80
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	grille.add_child(valeur)
	s.value_changed.connect(_changer_volume.bind(cle, valeur))
	return s

func _surligner(c: Control, etiquette: Label) -> void:
	c.focus_entered.connect(func() -> void: etiquette.add_theme_color_override("font_color", UiStyle.NOYAU_CLAIR))
	c.focus_exited.connect(func() -> void: etiquette.add_theme_color_override("font_color", UiStyle.TEXTE))
	c.mouse_entered.connect(func() -> void: etiquette.add_theme_color_override("font_color", UiStyle.NOYAU_CLAIR))
	c.mouse_exited.connect(func() -> void:
		if not c.has_focus():
			etiquette.add_theme_color_override("font_color", UiStyle.TEXTE))

func _changer_volume(valeur: float, cle: String, etiquette: Label) -> void:
	Flux.reglages[cle] = valeur
	etiquette.text = "%d %%" % int(round(valeur * 100.0))
	Flux.appliquer_reglages()

func _basculer_plein_ecran(actif: bool, bouton: CheckButton) -> void:
	Flux.reglages["plein_ecran"] = actif
	bouton.text = "Activé" if actif else "Désactivé"
	interface.son("menu_valider")
	Flux.appliquer_reglages()
	Flux.sauvegarder_reglages()

func _menu_controles() -> void:
	var p := _centre(1500)
	var v := UiStyle.vbox(22)
	p.add_child(v)
	v.add_child(_entete("Contrôles"))
	var colonnes := UiStyle.hbox(20)
	v.add_child(colonnes)
	for ligne: String in Donnees.texte("controles").split("\n", false):
		var pos := ligne.find(" : ")
		var titre := ligne.substr(0, pos) if pos >= 0 else ""
		var corps := ligne.substr(pos + 3) if pos >= 0 else ligne
		var carte := UiStyle.panneau("Carte")
		carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		carte.size_flags_stretch_ratio = 1.0
		colonnes.add_child(carte)
		var col := UiStyle.vbox(12)
		carte.add_child(col)
		col.add_child(UiStyle.texte((titre if titre != "" else "Commandes").to_upper(), "Entete" if colonnes.get_child_count() == 1 else "EnteteVoile", null, 18))
		col.add_child(UiStyle.vide(0, 4))
		var grille := GridContainer.new()
		grille.columns = 2
		grille.add_theme_constant_override("h_separation", 20)
		grille.add_theme_constant_override("v_separation", 12)
		col.add_child(grille)
		for element: String in corps.split(" · ", false):
			var parts := _decouper(element)
			var touches := UiStyle.hbox(0)
			touches.custom_minimum_size.x = 170
			var cap := UiStyle.touche(parts[0] if parts[0] != "" else "—")
			cap.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			touches.add_child(cap)
			grille.add_child(touches)
			var action := UiStyle.texte(UiStyle.majuscule_initiale(parts[1]), "", UiStyle.TEXTE, 20)
			action.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			grille.add_child(action)
	var retour := _bouton_retour()
	_chainer([retour])
	v.add_child(_pied([retour]))
	_premier = retour

func _decouper(entree: String) -> Array[String]:
	var mots := entree.strip_edges().split(" ", false)
	for i in range(1, mots.size()):
		if mots[i].to_lower() in VERBES:
			return [" ".join(mots.slice(0, i)), " ".join(mots.slice(i))]
	return ["", entree.strip_edges()]

func _menu_fin() -> void:
	var d := _donnees
	var victoire := bool(d.get("victoire", false))
	var p := _centre(980)
	var v := UiStyle.vbox(18)
	p.add_child(v)
	var couleur := UiStyle.NOYAU if victoire else UiStyle.VOILE
	var titre := UiStyle.texte("VICTOIRE" if victoire else "FIN DU RUN", "Titre", couleur, 64)
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(titre)
	var phrase := UiStyle.paragraphe(Donnees.texte("victoire" if victoire else "fin_definitive"), "SousTitre")
	phrase.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(phrase)
	var filet := UiStyle.filet(600, Color(couleur, 0.8))
	filet.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(filet)
	v.add_child(UiStyle.vide(0, 4))
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("v_separation", 10)
	grille.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(grille)
	var lignes := [["Biomes explorés", "biomes"], ["Salles secrètes", "secretes"], ["Élites vaincus", "elites"], ["Boss vaincus", "boss"], ["Résurrections", "resurrections"]]
	for l in lignes:
		var paire: Array = l
		var nom := UiStyle.texte(String(paire[0]), "", UiStyle.TEXTE_DOUX, 22)
		nom.custom_minimum_size.x = 420
		grille.add_child(nom)
		var valeur := UiStyle.texte("+%d PC" % int(d.get(String(paire[1]), 0)), "", UiStyle.TEXTE, 22)
		valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		valeur.custom_minimum_size.x = 200
		grille.add_child(valeur)
	var progression := Donnees.dico("progression")
	if victoire:
		grille.add_child(UiStyle.texte("Bonus de victoire", "", UiStyle.NOYAU_CLAIR, 22))
		var bonus := UiStyle.texte("+%d PC" % int(progression.get("bonus_victoire", 0)), "", UiStyle.NOYAU_CLAIR, 22)
		bonus.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		grille.add_child(bonus)
	else:
		grille.add_child(UiStyle.texte("Pénalité d'échec", "", UiStyle.DANGER, 22))
		var penalite := UiStyle.texte("×%s" % str(float(progression.get("multiplicateur_echec", 1.0))), "", UiStyle.DANGER, 22)
		penalite.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		grille.add_child(penalite)
	var sep := HSeparator.new()
	v.add_child(sep)
	var totaux := UiStyle.hbox(60)
	totaux.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(totaux)
	totaux.add_child(_stat("PC GAGNÉS", "+%d" % int(d.get("total", 0)), UiStyle.NOYAU_CLAIR))
	totaux.add_child(_stat("PC DISPONIBLES", "✦ %d" % int(d.get("pc_total", Flux.meta.pc)), UiStyle.TEXTE))
	totaux.add_child(_stat("MORTS", str(int(d.get("morts", 0))), UiStyle.TEXTE_DOUX))
	totaux.add_child(_stat("CICATRICES", str(int(d.get("cicatrices", 0))), UiStyle.SANG))
	v.add_child(UiStyle.vide(0, 8))
	var boutons := UiStyle.hbox(18)
	boutons.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(boutons)
	var nouveau := _bouton("Nouveau run", "nouveau_run", _lancer.bind(Flux.nouveau_run))
	nouveau.custom_minimum_size.x = 320
	var ecran := _bouton("Écran titre", "titre", _lancer.bind(Flux.aller_titre))
	ecran.custom_minimum_size.x = 320
	boutons.add_child(nouveau)
	boutons.add_child(ecran)
	_chainer([nouveau, ecran], false)
	_premier = nouveau

func _construire_confirmation() -> void:
	_confirmation = Control.new()
	UiStyle.plein(_confirmation)
	_confirmation.mouse_filter = Control.MOUSE_FILTER_STOP
	_confirmation.visible = false
	add_child(_confirmation)
	var voile := ColorRect.new()
	voile.color = Color(0, 0, 0, 0.6)
	voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiStyle.plein(voile)
	_confirmation.add_child(voile)
	var centre := CenterContainer.new()
	UiStyle.plein(centre)
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_confirmation.add_child(centre)
	var p := UiStyle.panneau()
	p.custom_minimum_size.x = 720
	centre.add_child(p)
	var v := UiStyle.vbox(22)
	p.add_child(v)
	v.add_child(UiStyle.texte("CONFIRMATION", "Entete", UiStyle.DANGER, 18))
	_question = UiStyle.paragraphe("", "Grand", 640)
	_question.add_theme_font_size_override("font_size", 24)
	v.add_child(_question)
	var h := UiStyle.hbox(16)
	h.alignment = BoxContainer.ALIGNMENT_END
	v.add_child(h)
	_bouton_annuler = UiStyle.bouton("Annuler")
	_bouton_annuler.custom_minimum_size.x = 220
	_bouton_annuler.pressed.connect(_annuler_clic)
	h.add_child(_bouton_annuler)
	_bouton_confirmer = UiStyle.bouton("Confirmer", "BoutonDanger")
	_bouton_confirmer.custom_minimum_size.x = 220
	_bouton_confirmer.pressed.connect(_confirmer_clic)
	h.add_child(_bouton_confirmer)
	var chemin_a := _bouton_annuler.get_path_to(_bouton_confirmer)
	var chemin_c := _bouton_confirmer.get_path_to(_bouton_annuler)
	for cote in ["left", "right", "top", "bottom"]:
		_bouton_annuler.set("focus_neighbor_" + String(cote), chemin_a if cote in ["left", "right"] else NodePath("."))
		_bouton_confirmer.set("focus_neighbor_" + String(cote), chemin_c if cote in ["left", "right"] else NodePath("."))
	_bouton_annuler.focus_next = chemin_a
	_bouton_annuler.focus_previous = chemin_a
	_bouton_confirmer.focus_next = chemin_c
	_bouton_confirmer.focus_previous = chemin_c

func _confirmer(question: String, libelle: String, action: Callable) -> void:
	if is_inside_tree():
		_focus_avant = get_viewport().gui_get_focus_owner()
	_question.text = question
	_bouton_confirmer.text = libelle
	_action_confirmee = action
	_confirmation.visible = true
	interface.son("menu_ouvrir")
	if is_inside_tree():
		_focus_differe.call_deferred(_bouton_annuler)

func _annuler_clic() -> void:
	interface.son("menu_valider")
	annuler_confirmation()

func _confirmer_clic() -> void:
	_confirmation.visible = false
	interface.son("menu_valider")
	if _action_confirmee.is_valid():
		_action_confirmee.call()
