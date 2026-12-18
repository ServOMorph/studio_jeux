class_name Scenario
extends Node

var nom := "run_complet"
var temps := 0.0
var limite := 2400.0
var ordre: Array[String] = ["biome1", "biome2", "biome3", "biome4"]
var mort_forcee_faite := false
var _trace := 0.0
var fabrications := 0
var _salle_vue := -1
var _niveau_vu: Node
var _a_miner: Array = []
var _temps_cible := 0.0
var _hub_prepare: Node
var _fini := false
var _attente := 0.0
var _captures: Array = []
var _capture_index := 0
var _dernier_lieu := ""
var _assistances := 0

func lancer(scenario: String) -> void:
	nom = scenario
	if Flux.options.has("limite"):
		limite = float(Flux.options["limite"])
	if Flux.options.has("biomes"):
		ordre.clear()
		for b in String(Flux.options["biomes"]).split(","):
			ordre.append(b)
	process_mode = Node.PROCESS_MODE_ALWAYS
	if nom == "captures":
		_preparer_captures()
		return
	Flux.nouveau_run()

func _robot() -> Robot:
	var j := Flux.joueur()
	if j == null or not j.is_inside_tree():
		return null
	return j.pilote as Robot

func _prochain_biome() -> String:
	for id in ordre:
		if not Flux.run.boss_vaincu(String(Donnees.biome(id)["boss"])):
			return id
	return ""

func _physics_process(delta: float) -> void:
	if _fini:
		return
	if nom == "captures":
		_avancer_captures(delta)
		return
	temps += delta
	if temps > limite:
		_terminer(false, "temps depasse dans : " + Flux.lieu)
		return
	if Flux.lieu != _dernier_lieu:
		_dernier_lieu = Flux.lieu
		_attente = 0.4
	_attente -= delta
	if _attente > 0.0:
		return
	if Flux.lieu == "fin":
		var victoire := bool(Flux.derniere_fin.get("victoire", false))
		_terminer(victoire, "fin du run")
		return
	var robot := _robot()
	if robot == null:
		return
	if Flux.interface.menu_courant != "":
		Flux.interface.fermer()
		get_tree().paused = false
	var joueur := Flux.joueur()
	if joueur.etat == "mort":
		return
	if mort_forcee_faite and Flux.run.resurrections >= 1 and Flux.options.has("dev-infini") and not joueur.infini:
		Flux.dev["infini"] = true
		joueur.infini = true
	_trace -= delta
	if _trace <= 0.0 and Flux.options.has("trace"):
		_trace = 10.0
		var but: Variant = robot.chemin[robot.indice] if not robot.arrive() else null
		print("TRACE t=", int(temps), " pos=", joueur.global_position.snapped(Vector3.ONE * 0.1), " etat=", joueur.etat, " sol=", joueur.is_on_floor(), " but=", but, " i=", robot.indice, "/", robot.chemin.size(), " cible=", robot.cible, " inter=", robot.interactif)
	match Flux.lieu:
		"hub":
			_dans_hub(robot)
		"biome":
			_dans_biome(robot, joueur, delta)
		"voile", "miroir":
			var arene := Flux.scene as Arene
			if arene != null and arene.boss != null and is_instance_valid(arene.boss) and arene.boss.pv > 0:
				if robot.cible != arene.boss:
					robot.viser(arene.boss)

func _dans_hub(robot: Robot) -> void:
	var hub := Flux.scene as Hub
	if hub == null:
		return
	if _hub_prepare != hub:
		_hub_prepare = hub
		robot.suivre([Vector3(0, 0, 9.0), Vector3.ZERO])
		_fabriquer()
		if not bool(Flux.dev.get("infini", false)) and Flux.options.has("dev-infini"):
			Flux.dev["infini"] = true
	var biome := _prochain_biome()
	var but: Node3D = null
	if biome != "":
		but = hub.portails.get(biome, null)
	elif hub.portail_miroir != null:
		but = hub.portail_miroir
	else:
		_terminer(true, "parcours partiel termine")
		return
	if but != null and robot.interactif != but and robot.arrive():
		robot.utiliser(but)

func _fabriquer() -> void:
	var run: EtatRun = Flux.run
	var meta: EtatMeta = Flux.meta
	for r in Donnees.recettes():
		var id := String(r["id"])
		if meta.etat_recette(id) == "decouverte" and meta.maitriser(id):
			Flux.emettre("maitrise", {"id": id})
	var priorites: Array[String] = ["epee_bois", "pioche_renforcee", "corde", "armure_bois", "torche", "potion_petite", "etabli_portable"]
	for r in Donnees.recettes():
		if not String(r["id"]) in priorites:
			priorites.append(String(r["id"]))
	for id in priorites:
		if Artisanat.fabriquer(id, run, meta, maxi(1, run.etabli_max)):
			fabrications += 1
			Flux.emettre("fabrication", {"id": id})
	var meilleure := ""
	var maximum := 0
	for id in run.objets_pour("arme"):
		var a: Dictionary = Donnees.dico("armes").get(id, {})
		if String(a.get("type", "melee")) == "melee" and int(a.get("degats", 0)) > maximum:
			maximum = int(a["degats"])
			meilleure = id
	if meilleure != "":
		run.equiper("arme", meilleure)
	var armure := ""
	maximum = 0
	for id in run.objets_pour("armure"):
		var a: Dictionary = Donnees.dico("armures").get(id, {})
		if int(a.get("pv_max", 0)) > maximum:
			maximum = int(a["pv_max"])
			armure = id
	if armure != "":
		run.equiper("armure", armure)
	if run.possede("torche"):
		run.equiper("outil", "torche")

func _dans_biome(robot: Robot, joueur: Joueur, delta: float) -> void:
	var niveau := Flux.scene as Niveau
	if niveau == null:
		return
	if niveau != _niveau_vu:
		_niveau_vu = niveau
		_salle_vue = -1
	if niveau.salle_id != _salle_vue:
		_salle_vue = niveau.salle_id
		_a_miner.clear()
		_temps_cible = 0.0
		robot.suivre([])
		if int(niveau.config.get("etabli", 0)) > 0 and String(niveau.salle()["type"]) == "etabli":
			Flux.run.etabli_max = maxi(Flux.run.etabli_max, int(niveau.config["etabli"]))
		if Flux.options.has("mort-forcee") and not mort_forcee_faite and String(niveau.salle()["type"]) == "normale":
			mort_forcee_faite = true
			Flux.dev["infini"] = false
			joueur.infini = false
			joueur.invulnerable = 0.0
			joueur.subir(999, joueur.global_position + Vector3(1, 0, 0))
			Flux.dev["infini"] = Flux.options.has("dev-infini")
			return
		for g in get_tree().get_nodes_in_group("gisements"):
			var gisement := g as Gisement
			if gisement == null or not niveau.contenu.is_ancestor_of(gisement):
				continue
			if gisement.position.y < 0.6 and gisement.position.y > -0.6 and gisement.niveau <= Flux.run.niveau_pioche() and _a_miner.size() < 3:
				_a_miner.append(gisement)
	if niveau.boss != null and is_instance_valid(niveau.boss) and niveau.boss.pv > 0:
		if robot.cible != niveau.boss:
			robot.viser(niveau.boss)
		return
	if String(niveau.salle()["type"]) == "boss":
		if niveau.portail_retour != null and is_instance_valid(niveau.portail_retour):
			if robot.interactif != niveau.portail_retour:
				robot.utiliser(niveau.portail_retour)
		return
	_a_miner = _a_miner.filter(func(g: Variant) -> bool: return is_instance_valid(g))
	if not _a_miner.is_empty():
		var cible: Gisement = _a_miner[0]
		_temps_cible += delta
		if _temps_cible > 14.0:
			_a_miner.pop_front()
			_temps_cible = 0.0
			robot.viser(null)
			return
		if robot.cible != cible:
			robot.viser(cible)
			_temps_cible = 0.0
		return
	if robot.cible != null and robot.cible is Gisement:
		robot.viser(null)
	if robot.arrive() and robot.cible == null:
		robot.suivre(niveau.chemin_vers(String(niveau.graphe["direction"])))

func _terminer(succes: bool, raison: String) -> void:
	_fini = true
	var robot := _robot()
	var c: Dictionary = Flux.compteur_evenements
	var resume := {
		"succes": succes, "raison": raison, "graine": Flux.alea.seed, "temps_jeu_s": int(temps), "lieu": Flux.lieu,
		"boss_vaincus": Flux.run.boss_vaincus.keys(), "biomes": Flux.run.biomes_visites.keys(),
		"morts": Flux.run.morts, "resurrections": Flux.run.resurrections, "cicatrices": Flux.run.cicatrices,
		"fabrications": fabrications, "materiaux": Flux.run.materiaux, "equipement": Flux.run.equipement,
		"salles": int(c.get("salle", 0)), "minages": int(c.get("minage", 0)), "ennemis_morts": int(c.get("ennemi_mort", 0)),
		"chutes": int(c.get("chute", 0)), "assistances": int(c.get("robot_assistance", 0)), "coups_recus": int(c.get("coup_recu", 0)),
		"fin": Flux.derniere_fin, "pc": Flux.meta.pc, "recettes": Flux.meta.recettes,
		"dev_infini": Flux.options.has("dev-infini"), "dev_degats": int(Flux.dev.get("degats", 0)),
	}
	var complet := succes
	if nom == "run_complet" and succes:
		complet = Flux.run.boss_vaincus.size() >= ordre.size() and (not Flux.options.has("mort-forcee") or Flux.run.resurrections >= 1)
	print("ROBOT ", "OK" if complet else "ECHEC", " ", JSON.stringify(resume))
	get_tree().quit(0 if complet else 1)

func _preparer_captures() -> void:
	Flux.meta.persistant = false
	Flux.run = EtatRun.new()
	for lieu in ["titre", "hub", "biome1", "biome1:boss", "biome2", "biome2:boss", "biome3", "biome3:boss", "biome4", "biome4:boss", "voile", "miroir"]:
		_captures.append(lieu)
	if Flux.options.has("lieux"):
		_captures.clear()
		for l in String(Flux.options["lieux"]).split(","):
			_captures.append(l)
	_capture_index = -1
	_attente = 0.0

func _avancer_captures(delta: float) -> void:
	_attente -= delta
	if _attente > 0.0:
		return
	if _capture_index >= 0 and _capture_index < _captures.size():
		var dossier := String(Flux.options.get("capture", "user://captures"))
		DirAccess.make_dir_recursive_absolute(dossier)
		var image := get_viewport().get_texture().get_image()
		var fichier := dossier.path_join(String(_captures[_capture_index]).replace(":", "_") + ".png")
		image.save_png(fichier)
		print("CAPTURE ", fichier)
	_capture_index += 1
	if _capture_index >= _captures.size():
		_fini = true
		get_tree().quit(0)
		return
	_montrer(String(_captures[_capture_index]))
	_attente = 3.0

func _montrer(lieu: String) -> void:
	Flux.dev["infini"] = true
	Flux.interface.fermer()
	Flux.run.termine = false
	var base := lieu.get_slice(":", 0)
	if base == "titre":
		Flux.aller_titre()
	elif base == "hub":
		Flux.run.vaincre_boss("gardien_noyau")
		Flux.run.acquerir("epee_fer")
		Flux.aller_hub()
	elif base == "voile":
		Flux.run.morts = 1
		Flux.lieu = "hub"
		Flux.mort_joueur()
	elif base == "miroir":
		for id in Donnees.BIOMES:
			Flux.run.visiter_biome(id)
		Flux.run.cicatrices = ["sang", "peur", "noyau"]
		Flux.entrer_miroir()
	else:
		Flux.run.acquerir("torche")
		Flux.run.acquerir("corde")
		await Flux.entrer_biome(base)
		var niveau := Flux.scene as Niveau
		if niveau != null and lieu.ends_with(":boss"):
			niveau.charger_salle(int(niveau.graphe["boss"]), "")
			niveau.joueur.placer(Vector3(0, 0.3, 8.0), 0.0)
		elif niveau != null and lieu.contains(":"):
			niveau.charger_salle(int(lieu.get_slice(":", 1)), "")
