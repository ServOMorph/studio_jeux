class_name Menu
extends Control

signal heberger_demande
signal rejoindre_demande(adresse: String)
signal quitter_salon_demande

var _accueil: VBoxContainer
var _salon: VBoxContainer
var _adresse: LineEdit
var _etat: Label
var _info_salon: Label
var _boutons: Array = []
var _pret: Button

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fond := ColorRect.new()
	fond.color = Color(0.07, 0.13, 0.08)
	fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fond)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var colonne := VBoxContainer.new()
	colonne.custom_minimum_size = Vector2(620, 0)
	colonne.add_theme_constant_override("separation", 14)
	centre.add_child(colonne)
	var titre := Label.new()
	titre.text = "Duel de la Clairiere"
	titre.add_theme_font_size_override("font_size", 46)
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	colonne.add_child(titre)
	_etat = Label.new()
	_etat.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_etat.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	colonne.add_child(_etat)
	_accueil = VBoxContainer.new()
	_accueil.add_theme_constant_override("separation", 10)
	colonne.add_child(_accueil)
	var heberger := Button.new()
	heberger.text = "Heberger une partie"
	heberger.custom_minimum_size = Vector2(0, 48)
	heberger.pressed.connect(func() -> void: heberger_demande.emit())
	_accueil.add_child(heberger)
	var ligne := HBoxContainer.new()
	_accueil.add_child(ligne)
	_adresse = LineEdit.new()
	_adresse.placeholder_text = "Adresse IP de l'hote (ZeroTier)"
	_adresse.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_adresse.custom_minimum_size = Vector2(0, 48)
	ligne.add_child(_adresse)
	var rejoindre := Button.new()
	rejoindre.text = "Rejoindre"
	rejoindre.custom_minimum_size = Vector2(160, 48)
	rejoindre.pressed.connect(func() -> void: rejoindre_demande.emit(_adresse.text.strip_edges()))
	ligne.add_child(rejoindre)
	var quitter := Button.new()
	quitter.text = "Quitter"
	quitter.pressed.connect(func() -> void: get_tree().quit())
	_accueil.add_child(quitter)
	_salon = VBoxContainer.new()
	_salon.add_theme_constant_override("separation", 8)
	_salon.visible = false
	colonne.add_child(_salon)
	_info_salon = Label.new()
	_info_salon.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_salon.add_child(_info_salon)
	for indice in Regles.PERSONNAGES.size():
		var bouton := Button.new()
		bouton.custom_minimum_size = Vector2(0, 42)
		bouton.pressed.connect(func() -> void: Partie.choisir(indice))
		_salon.add_child(bouton)
		_boutons.append(bouton)
	_pret = Button.new()
	_pret.custom_minimum_size = Vector2(0, 52)
	_pret.pressed.connect(func() -> void: Partie.se_declarer_pret(not Partie.prets.get(Reseau.mon_id(), false)))
	_salon.add_child(_pret)
	var retour := Button.new()
	retour.text = "Quitter le salon"
	retour.pressed.connect(func() -> void: quitter_salon_demande.emit())
	_salon.add_child(retour)
	Partie.salon_change.connect(rafraichir)

func memoriser_adresse(adresse: String) -> void:
	_adresse.text = adresse

func afficher_accueil(message: String = "") -> void:
	_accueil.visible = true
	_salon.visible = false
	_etat.text = message

func afficher_salon() -> void:
	_accueil.visible = false
	_salon.visible = true
	rafraichir()

func etat(message: String) -> void:
	_etat.text = message

func rafraichir() -> void:
	if not _salon.visible:
		return
	var moi := Reseau.mon_id()
	var adversaire := Reseau.adversaire()
	if Reseau.est_hote:
		var adresses := ", ".join(PackedStringArray(Reseau.adresses_locales()))
		_info_salon.text = "Vous hebergez (port %d). Adresses de cette machine : %s\n%s" % [Regles.PORT, adresses, "Adversaire connecte." if adversaire != 0 else "En attente de l'adversaire..."]
	else:
		_info_salon.text = "Connecte a l'hote. Choisissez un personnage."
	for indice in _boutons.size():
		var fiche: Dictionary = Regles.PERSONNAGES[indice]
		var texte := "%s - %s - ulti : %s" % [fiche["nom"], fiche["role"], fiche["ulti"]]
		var bouton: Button = _boutons[indice]
		bouton.disabled = false
		if Partie.choix.get(moi, -1) == indice:
			texte = "[VOUS] " + texte
		elif adversaire != 0 and Partie.choix.get(adversaire, -1) == indice:
			texte = "[ADVERSAIRE] " + texte
			bouton.disabled = true
		if Partie.prets.get(moi, false):
			bouton.disabled = true
		bouton.text = texte
	var je_suis_pret: bool = Partie.prets.get(moi, false)
	_pret.disabled = not Partie.choix.has(moi)
	_pret.text = "Annuler (pret, en attente de l'adversaire)" if je_suis_pret else "Pret"
