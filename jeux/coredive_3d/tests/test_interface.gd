extends SceneTree

const MENUS: Array[String] = ["titre", "pause", "equipement", "artisanat", "grimoire", "options", "controles", "fin"]
const MENUS_PAUSE: Array[String] = ["pause", "equipement", "artisanat", "grimoire", "options", "controles"]

var echecs := 0
var reussis := 0

func _init() -> void:
	_lancer.call_deferred()

func verifier(condition: bool, nom: String) -> void:
	if condition:
		reussis += 1
	else:
		echecs += 1
		print("ECHEC : ", nom)

func images(n: int) -> void:
	for i in n:
		await process_frame

func touche(code: Key) -> InputEventKey:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = true
	return e

func _lancer() -> void:
	var racine := Node.new()
	racine.name = "RacineTest"
	root.add_child(racine)
	await process_frame
	var flux = root.get_node_or_null("Flux")
	if flux == null:
		print("ECHEC : autoload Flux absent")
		quit(1)
		return
	flux.options = {"sans-sauvegarde": true}
	flux.meta.persistant = false
	flux.racine = racine
	var script_ui: GDScript = load("res://scripts/ui/interface_jeu.gd")
	if script_ui == null or not script_ui.can_instantiate():
		print("ECHEC : interface_jeu.gd non instanciable")
		quit(1)
		return
	var ui = script_ui.new()
	ui.name = "Interface"
	racine.add_child(ui)
	flux.interface = ui
	await process_frame
	verifier(String(script_ui.get_base_script().resource_path) == "res://scripts/interface_base.gd", "herite de InterfaceBase")
	verifier(ui.process_mode == Node.PROCESS_MODE_ALWAYS, "process_mode always")

	flux.run.ajouter_materiau("bois", 6)
	flux.run.ajouter_materiau("pierre", 3)
	flux.run.ajouter_materiau("cuir", 2)
	flux.run.acquerir("epee_bois")
	flux.run.acquerir("potion_petite")
	flux.run.cicatrices.append("sang")
	flux.meta.decouvrir("epee_fer")
	flux.meta.gagner_pc(6)

	var donnees := {
		"artisanat": {"niveau": 1},
		"fin": {"victoire": false, "biomes": 2, "secretes": 1, "elites": 1, "boss": 2, "resurrections": 1, "total": 3, "pc_total": 9, "cicatrices": 1, "morts": 2},
	}
	for menu in MENUS:
		ui.ouvrir(menu, donnees.get(menu, {}))
		await images(3)
		verifier(ui.menu_courant == menu, "menu courant " + menu)
		verifier(flux.menu_ouvert, "menu_ouvert " + menu)
		verifier(paused == (menu in MENUS_PAUSE), "pause coherente " + menu)
		verifier(not ui.hud.visible, "hud masque " + menu)
		ui.fermer()
		await images(2)
		verifier(ui.menu_courant == "", "fermeture " + menu)
		verifier(not flux.menu_ouvert, "menu_ouvert faux apres " + menu)
		verifier(not paused, "pause levee apres " + menu)

	ui.ouvrir("fin", {"victoire": true, "biomes": 4, "secretes": 2, "elites": 3, "boss": 8, "resurrections": 2, "total": 22, "pc_total": 31, "cicatrices": 2, "morts": 2})
	await images(2)
	ui.fermer()

	ui.ouvrir("pause")
	ui.ouvrir("options")
	await images(2)
	verifier(ui.a_precedent(), "pile pause -> options")
	ui.retour()
	await images(2)
	verifier(ui.menu_courant == "pause", "retour vers pause")
	verifier(paused, "toujours en pause")
	ui.ouvrir("equipement")
	await images(2)
	ui.menus.call("_equiper", "arme", "")
	await images(2)
	verifier(String(flux.run.equipement["arme"]) == "", "desequiper arme")
	ui.menus.call("_equiper", "arme", "epee_bois")
	await images(2)
	verifier(String(flux.run.equipement["arme"]) == "epee_bois", "equiper arme")
	ui.fermer()
	verifier(not paused, "pause levee apres pile")

	ui.ouvrir("artisanat", {"niveau": 1})
	await images(2)
	ui.menus.call("_fabriquer", "torche", 1)
	await images(2)
	verifier(flux.run.possede("torche"), "fabrication torche")
	ui.fermer()

	ui.ouvrir("grimoire")
	await images(2)
	ui.menus.call("_maitriser", "epee_fer")
	await images(2)
	verifier(flux.meta.maitrisee("epee_fer"), "maitrise epee_fer")
	ui.fermer()

	ui.ouvrir("options")
	await images(2)
	var etiquette := Label.new()
	ui.menus.call("_changer_volume", 0.65, "volume_musique", etiquette)
	etiquette.free()
	verifier(is_equal_approx(float(flux.reglages["volume_musique"]), 0.65), "reglage volume musique")
	ui.retour()
	await images(2)
	verifier(ui.menu_courant == "", "retour options sans precedent ferme")

	flux.lieu = "hub"
	ui.ouvrir("pause")
	await images(2)
	ui.menus.call("_confirmer", "Question ?", "Oui", func() -> void: pass)
	await images(2)
	verifier(ui.menus.confirmation_ouverte(), "confirmation ouverte")
	ui._input(touche(KEY_ESCAPE))
	await images(2)
	verifier(not ui.menus.confirmation_ouverte() and ui.menu_courant == "pause", "Echap annule la confirmation")
	ui.fermer()
	await images(2)

	ui._input(touche(KEY_ESCAPE))
	await images(2)
	verifier(ui.menu_courant == "pause", "Echap ouvre pause")
	ui._input(touche(KEY_ESCAPE))
	await images(2)
	verifier(ui.menu_courant == "", "Echap ferme pause")
	ui._input(touche(KEY_TAB))
	await images(2)
	verifier(ui.menu_courant == "equipement", "Tab ouvre equipement")
	ui._input(touche(KEY_TAB))
	await images(2)
	verifier(ui.menu_courant == "", "Tab ferme equipement")
	ui._input(touche(KEY_C))
	await images(2)
	verifier(ui.menu_courant == "", "C sans etabli refuse")
	flux.run.possedes["etabli_portable"] = true
	ui._input(touche(KEY_C))
	await images(2)
	verifier(ui.menu_courant == "artisanat", "C ouvre artisanat")
	ui.fermer()
	flux.lieu = "titre"

	ui.message("Recette découverte : Épée de Fer")
	ui.message("Fabrique d'abord un Établi Portable")
	ui.afficher_hud(true)
	verifier(ui.hud.visible, "hud visible")
	flux.run.subir(2)
	await images(10)
	await ui.annonce("Galeries Verdoyantes", "★★", 0.3)
	ui.annonce("Premiere", "remplacee", 2.0)
	await ui.annonce("Seconde", "finale", 0.2)
	await ui.fondu(true, 0.1)
	verifier(ui._noir.visible, "fondu au noir")
	await ui.fondu(false, 0.1)
	verifier(not ui._noir.visible, "fondu depuis le noir")
	await images(10)
	ui.afficher_hud(false)
	print("TESTS INTERFACE reussis=", reussis, " echecs=", echecs)
	if echecs > 0:
		quit(1)
		return
	print("INTERFACE OK")
	quit(0)
