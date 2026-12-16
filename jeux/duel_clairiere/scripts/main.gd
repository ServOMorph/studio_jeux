extends Node

var menu: Menu
var arene: Arene
var options := {"bot": false, "perso": "", "quitter_fin": false, "heberger": false, "rejoindre": "", "vitesse": 1.0}
var _auto := 0.0
var _termine := false
var _fichier_reglages := "user://reglages.cfg"

func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument == "--bot":
			options["bot"] = true
		elif argument == "--quitter-fin":
			options["quitter_fin"] = true
		elif argument == "--heberger":
			options["heberger"] = true
		elif argument.begins_with("--rejoindre="):
			options["rejoindre"] = argument.get_slice("=", 1)
		elif argument.begins_with("--perso="):
			options["perso"] = argument.get_slice("=", 1)
		elif argument.begins_with("--capture="):
			options["capture"] = argument.get_slice("=", 1)
		elif argument == "--jauge-pleine":
			Partie.jauge_pleine = true
		elif argument.begins_with("--vitesse="):
			options["vitesse"] = maxf(0.1, argument.get_slice("=", 1).to_float())
	Engine.time_scale = float(options["vitesse"])
	menu = Menu.new()
	menu.name = "Menu"
	add_child(menu)
	menu.heberger_demande.connect(_heberger)
	menu.rejoindre_demande.connect(_rejoindre)
	menu.quitter_salon_demande.connect(func() -> void: _retour_accueil(""))
	Reseau.connexion_reussie.connect(_sur_connexion)
	Reseau.connexion_echouee.connect(func() -> void: _retour_accueil("Connexion impossible. Verifiez l'adresse, ZeroTier et le pare-feu (port UDP %d)." % Regles.PORT))
	Reseau.serveur_perdu.connect(func() -> void: _retour_accueil("L'hote s'est deconnecte."))
	Reseau.pair_arrive.connect(func(_id: int) -> void: menu.rafraichir())
	Reseau.pair_parti.connect(_sur_pair_parti)
	Partie.match_lance.connect(_sur_match_lance)
	Partie.retour_salon_demande.connect(_sur_retour_salon)
	Partie.manche_fin.connect(func(gagnant: int) -> void: print("MANCHE_FIN gagnant=", gagnant, " manches=", Partie.score.manches))
	Partie.match_fin.connect(_sur_match_fin)
	Partie.evenement.connect(_sur_evenement)
	var reglages := ConfigFile.new()
	if reglages.load(_fichier_reglages) == OK:
		menu.memoriser_adresse(String(reglages.get_value("reseau", "adresse", "")))
	menu.afficher_accueil("")
	if options["heberger"]:
		_heberger()
	elif String(options["rejoindre"]) != "":
		_rejoindre(String(options["rejoindre"]))

func _heberger() -> void:
	var erreur := Reseau.heberger()
	if erreur != OK:
		menu.afficher_accueil("Impossible d'heberger (port %d deja utilise ?). Code %d." % [Regles.PORT, erreur])
		print("ERREUR_HEBERGEMENT code=", erreur)
		if options["quitter_fin"]:
			get_tree().quit(3)
		return
	Partie.ouvrir_salon()
	menu.afficher_salon()
	menu.etat("")

func _rejoindre(adresse: String) -> void:
	if adresse == "":
		menu.etat("Saisissez l'adresse IP de l'hote.")
		return
	var erreur := Reseau.rejoindre(adresse)
	if erreur != OK:
		menu.etat("Adresse invalide.")
		return
	var reglages := ConfigFile.new()
	reglages.set_value("reseau", "adresse", adresse)
	reglages.save(_fichier_reglages)
	menu.etat("Connexion a %s..." % adresse)

func _sur_connexion() -> void:
	Partie.ouvrir_salon()
	Partie.demander_etat_salon()
	menu.afficher_salon()
	menu.etat("")

func _retour_accueil(message: String) -> void:
	_fermer_arene()
	Reseau.fermer()
	Partie.fermer()
	menu.visible = true
	menu.afficher_accueil(message)
	if message != "":
		print("RETOUR_ACCUEIL ", message)
		if options["quitter_fin"] and not _termine:
			get_tree().quit(2)

func _sur_pair_parti(_id: int) -> void:
	if arene != null:
		_retour_accueil("L'adversaire s'est deconnecte.")
	else:
		Partie.ouvrir_salon()
		menu.rafraichir()

func _sur_match_lance(graine: int) -> void:
	_fermer_arene()
	menu.visible = false
	arene = Arene.new()
	arene.name = "Arene"
	add_child(arene)
	arene.construire(graine, bool(options["bot"]))

func _sur_retour_salon() -> void:
	_fermer_arene()
	menu.visible = true
	menu.afficher_salon()

func _fermer_arene() -> void:
	if arene != null:
		arene.queue_free()
		arene = null
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _sur_match_fin(vainqueur: int) -> void:
	var moi := arene.joueur_local() if arene != null else null
	if moi != null:
		print("STATS moi=", Reseau.mon_id(), " perso=", moi.perso, " arbres=", moi.stats.arbres_frappes, " tirs=", moi.tirs, " ultis=", moi.ultis_lances, " fleches_au_but=", moi.stats.fleches_au_but, " lapins=", moi.stats.lapins_touches, " mains=", moi.stats.degats_poing, " arc=", moi.stats.degats_arc, " endurance_max=", moi.stats.endurance_max, " course=", moi.stats.facteur_course)
	print("RESULTAT_MATCH vainqueur=", vainqueur, " manches=", Partie.score.manches, " moi=", Reseau.mon_id())
	if options["quitter_fin"]:
		_termine = true
		await get_tree().create_timer(1.0, true, false, true).timeout
		print("FERMETURE")
		_fermer_arene()
		Reseau.fermer()
		await get_tree().process_frame
		await get_tree().process_frame
		get_tree().quit(0)

func _sur_evenement(nom: String, donnees: Dictionary) -> void:
	var enregistreur := get_node_or_null("/root/StudioPlaytest")
	if enregistreur != null and enregistreur.has_method("evenement"):
		enregistreur.call("evenement", nom, donnees)

var _diag := 0.0
var _capture_temps := 0.0
var _capture_numero := 0

func _process(delta: float) -> void:
	if options.has("capture"):
		_capture_temps += delta / Engine.time_scale
		if _capture_temps >= 3.0 and _capture_numero < 4:
			_capture_temps = 0.0
			_capture_numero += 1
			var image := get_viewport().get_texture().get_image()
			image.save_png("%s_%d.png" % [String(options["capture"]), _capture_numero])
	if options["bot"] and arene != null:
		_diag += delta
		if _diag >= 6.0:
			_diag = 0.0
			for id in arene.joueurs:
				var j: Joueur = arene.joueurs[id]
				print("DIAG partie=", Partie.etat, " j=", id, " local=", j.est_local(), " etat=", j.etat, " pos=", j.global_position.snapped(Vector3.ONE * 0.1), " pv=", j.stats.pv, " end=", snappedf(j.stats.endurance, 0.1), " arbres=", j.stats.arbres_frappes, " tirs=", j.tirs, " jauge=", j.stats.jauge, " sol=", j.is_on_floor())
	if String(options["perso"]) == "" and not options["bot"]:
		return
	_auto += delta
	if _auto < 0.3 or Partie.etat != "salon" or not Reseau.actif() or Reseau.adversaire() == 0:
		return
	_auto = 0.0
	var moi := Reseau.mon_id()
	if not Partie.choix.has(moi):
		var voulu := maxi(Regles.index_personnage(String(options["perso"])), 0)
		for decalage in Regles.PERSONNAGES.size():
			var indice := (voulu + decalage) % Regles.PERSONNAGES.size()
			if Partie.choix.get(Reseau.adversaire(), -1) != indice:
				Partie.choisir(indice)
				break
	elif not Partie.prets.get(moi, false):
		Partie.se_declarer_pret(true)
