extends Node

signal evenement(nom: String, donnees: Dictionary)

const FICHIER_REGLAGES := "user://settings.json"
const INTERFACE_JEU := "res://scripts/ui/interface_jeu.gd"

var meta: EtatMeta
var run: EtatRun
var alea := RandomNumberGenerator.new()
var options := {}
var reglages := {"volume_musique": 0.7, "volume_effets": 0.9, "plein_ecran": true}
var menu_ouvert := false
var boss_actif: Boss
var racine: Node
var scene: Node
var scene_suspendue: Node
var interface: InterfaceBase
var lieu := "titre"
var biome_courant := ""
var rapide := false
var dev := {"infini": false, "degats": 0}
var compteur_evenements := {}
var derniere_fin := {}
var _transition := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	alea.randomize()
	meta = EtatMeta.new()
	run = EtatRun.new()

func demarrer(noeud_racine: Node, arguments: Dictionary) -> void:
	racine = noeud_racine
	options = arguments
	rapide = DisplayServer.get_name() == "headless" or options.has("rapide") or options.has("robot")
	if options.has("graine"):
		alea.seed = int(options["graine"])
	if options.has("sauvegarde"):
		meta.chemin = String(options["sauvegarde"])
	if options.has("sans-sauvegarde"):
		meta.persistant = false
	else:
		meta.charger()
	charger_reglages()
	if options.has("fenetre") or options.has("robot") or options.has("capture"):
		reglages["plein_ecran"] = false
	var script_interface: GDScript = null
	if ResourceLoader.exists(INTERFACE_JEU) and not options.has("interface-minimale"):
		script_interface = load(INTERFACE_JEU) as GDScript
	if script_interface != null and script_interface.can_instantiate():
		interface = script_interface.new() as InterfaceBase
	if interface == null:
		interface = InterfaceBase.new()
	interface.name = "Interface"
	racine.add_child(interface)
	appliquer_reglages()

func emettre(nom: String, donnees: Dictionary = {}) -> void:
	compteur_evenements[nom] = int(compteur_evenements.get(nom, 0)) + 1
	if options.has("journal"):
		print("EVT ", nom, " ", JSON.stringify(donnees))
	evenement.emit(nom, donnees)

func message(texte: String) -> void:
	if interface != null:
		interface.message(texte)

func secousse(force: float) -> void:
	for c in get_tree().get_nodes_in_group("controle"):
		(c as Controle).secouer(force)

func joueur() -> Joueur:
	for j in get_tree().get_nodes_in_group("joueur"):
		if j is Joueur:
			return j
	return null

func charger_reglages() -> void:
	if not FileAccess.file_exists(FICHIER_REGLAGES):
		return
	var analyse: Variant = JSON.parse_string(FileAccess.get_file_as_string(FICHIER_REGLAGES))
	if analyse is Dictionary:
		for cle in analyse:
			if reglages.has(cle):
				reglages[cle] = analyse[cle]

func sauvegarder_reglages() -> void:
	if options.has("sans-sauvegarde"):
		return
	var f := FileAccess.open(FICHIER_REGLAGES, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(reglages, "  "))

func appliquer_reglages() -> void:
	Son.regler(float(reglages["volume_musique"]), float(reglages["volume_effets"]))
	if DisplayServer.get_name() == "headless":
		return
	var voulu := DisplayServer.WINDOW_MODE_FULLSCREEN if bool(reglages["plein_ecran"]) else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != voulu:
		DisplayServer.window_set_mode(voulu)

func _changer(nouvelle: Node, nom_lieu: String) -> void:
	if _transition:
		nouvelle.queue_free()
		return
	_transition = true
	menu_ouvert = false
	interface.fermer()
	if not rapide:
		await interface.fondu(true, 0.3)
	if scene_suspendue != null and nom_lieu != "voile" and nom_lieu != "reprise":
		scene_suspendue.queue_free()
		scene_suspendue = null
	if scene != null and is_instance_valid(scene) and scene != scene_suspendue:
		scene.queue_free()
	boss_actif = null
	scene = nouvelle
	lieu = nom_lieu
	get_tree().paused = false
	if nouvelle.get_parent() == null:
		racine.add_child(nouvelle)
	interface.afficher_hud(nom_lieu != "titre")
	emettre("lieu", {"lieu": nom_lieu, "biome": biome_courant})
	_transition = false
	if not rapide:
		await interface.fondu(false, 0.35)

func aller_titre() -> void:
	biome_courant = ""
	Son.musique("titre")
	var vide := Node3D.new()
	vide.name = "Titre"
	vide.set_script(load("res://scripts/decor_titre.gd"))
	await _changer(vide, "titre")
	interface.ouvrir("titre", {})

func nouvelle_partie() -> void:
	meta.effacer()
	nouveau_run()

func continuer() -> void:
	nouveau_run()

func nouveau_run() -> void:
	run = EtatRun.new()
	run.graine = int(alea.randi())
	meta.runs += 1
	meta.sauvegarder()
	emettre("run_debut", {})
	aller_hub()

func aller_hub() -> void:
	biome_courant = ""
	run.soin_complet()
	Son.musique("hub")
	var hub := Hub.new()
	hub.name = "Hub"
	await _changer(hub, "hub")

func entrer_biome(id: String) -> void:
	var premiere := run.visiter_biome(id)
	biome_courant = id
	var config := Donnees.biome(id)
	Son.jouer("portail")
	Son.musique(String(config.get("theme", {}).get("musique", id)))
	var niveau := Niveau.new()
	niveau.name = "Niveau"
	niveau.biome_id = id
	niveau.graine = int(alea.randi())
	await _changer(niveau, "biome")
	interface.annonce(String(config["nom"]), "★".repeat(int(config.get("etoiles", 1))), 2.2)
	emettre("biome", {"id": id, "premiere": premiere})

func entrer_miroir() -> void:
	biome_courant = ""
	Son.musique("miroir")
	var arene := Arene.new()
	arene.name = "Miroir"
	arene.mode = "miroir"
	await _changer(arene, "miroir")
	interface.annonce(String(Donnees.dico("miroir")["base"]["nom"]), Donnees.texte("miroir"), 3.0)

func boss_de_biome_vaincu(id_boss: String, id_biome: String) -> void:
	run.vaincre_boss(id_boss)
	var recette := meta.decouvrir_par_source(String(Donnees.biome(id_biome).get("decouvertes", "")), alea)
	if recette != "":
		Son.jouer("decouverte_recette")
		message("Recette découverte : %s" % Donnees.nom_objet(recette))
	if id_boss == "gardien_noyau":
		message("Le Miroir du Noyau s'est ouvert au HUB")
	Son.musique(String(Donnees.biome(id_biome).get("theme", {}).get("musique", id_biome)))

func mort_joueur() -> void:
	if lieu == "voile":
		fin_run(false)
		return
	run.morts += 1
	emettre("mort", {"morts": run.morts, "lieu": lieu})
	if not rapide:
		await get_tree().create_timer(1.4, false).timeout
	var texte := Donnees.texte("premiere_mort") if run.morts == 1 else Donnees.texte("arene")
	scene_suspendue = scene
	var lieu_precedent := lieu
	var arene := Arene.new()
	arene.name = "Voile"
	arene.mode = "voile"
	arene.lieu_retour = lieu_precedent
	if scene_suspendue != null and scene_suspendue.get_parent() != null:
		scene_suspendue.get_parent().remove_child(scene_suspendue)
	scene = null
	run.soin_complet()
	Son.musique("voile")
	await _changer(arene, "voile")
	interface.annonce("L'Arène du Voile", texte, 3.0)

func resurrection(lieu_retour: String) -> void:
	run.resurrections += 1
	var cicatrice := run.tirer_cicatrice(alea)
	var recette := meta.decouvrir_par_source("Victoire Gardien du Voile", alea)
	run.ajouter_materiau("essence_voile", 1)
	meta.sauvegarder()
	var infos: Dictionary = Donnees.dico("cicatrices")["types"][cicatrice]
	Son.jouer("cicatrice")
	emettre("resurrection", {"cicatrice": cicatrice, "recette": recette})
	if not rapide:
		await interface.annonce(String(infos["nom"]), String(infos["texte"]) + "\n" + Donnees.texte("resurrection"), 3.6)
	var retour := scene_suspendue
	scene_suspendue = null
	if retour == null or not is_instance_valid(retour):
		aller_hub()
		return
	run.soin_complet()
	if biome_courant != "":
		Son.musique(String(Donnees.biome(biome_courant).get("theme", {}).get("musique", biome_courant)))
	elif lieu_retour == "miroir":
		Son.musique("miroir")
	else:
		Son.musique("hub")
	await _changer(retour, lieu_retour)
	if retour.has_method("reprendre"):
		retour.call("reprendre")
	Son.jouer("resurrection")
	if recette != "":
		message("Recette découverte : %s" % Donnees.nom_objet(recette))

func abandonner_run() -> void:
	fin_run(false)

func fin_run(victoire: bool) -> void:
	if run.termine:
		return
	run.termine = true
	var detail := run.pc_run(victoire)
	meta.gagner_pc(int(detail["total"]))
	if victoire:
		meta.victoires += 1
	meta.sauvegarder()
	detail["victoire"] = victoire
	detail["pc_total"] = meta.pc
	detail["cicatrices"] = run.cicatrices.size()
	detail["morts"] = run.morts
	derniere_fin = detail
	emettre("fin_run", detail)
	Son.musique("victoire" if victoire else "defaite")
	if not rapide:
		await interface.annonce("Victoire" if victoire else "Fin du run", Donnees.texte("victoire") if victoire else Donnees.texte("fin_definitive"), 3.2)
	biome_courant = ""
	var vide := Node3D.new()
	vide.name = "Fin"
	vide.set_script(load("res://scripts/decor_titre.gd"))
	await _changer(vide, "fin")
	interface.afficher_hud(false)
	interface.ouvrir("fin", detail)

func quitter() -> void:
	meta.sauvegarder()
	get_tree().quit()
