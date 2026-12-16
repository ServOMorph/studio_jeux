extends SceneTree

func _init() -> void:
	_lancer.call_deferred()

func attendre(s: float) -> void:
	await create_timer(s).timeout

func capturer(nom: String) -> void:
	await attendre(0.5)
	await process_frame
	var img := root.get_texture().get_image()
	img.save_png("user://ui_%s.png" % nom)
	print("capture ", nom)

func _lancer() -> void:
	var fond_couche := CanvasLayer.new()
	fond_couche.layer = -1
	root.add_child(fond_couche)
	var fond := ColorRect.new()
	fond.color = Color(0.22, 0.23, 0.25)
	fond.set_anchors_preset(Control.PRESET_FULL_RECT)
	fond_couche.add_child(fond)
	var racine := Node.new()
	root.add_child(racine)
	await process_frame
	var flux = root.get_node("Flux")
	flux.options = {"sans-sauvegarde": true, "robot": true}
	flux.meta.persistant = false
	flux.racine = racine
	var ui = load("res://scripts/ui/interface_jeu.gd").new()
	racine.add_child(ui)
	flux.interface = ui
	flux.run.ajouter_materiau("bois", 5)
	flux.run.ajouter_materiau("pierre", 4)
	flux.run.ajouter_materiau("cuir", 1)
	flux.run.ajouter_materiau("cuivre", 3)
	flux.run.ajouter_materiau("fer", 2)
	flux.run.ajouter_materiau("essence_voile", 1)
	flux.run.acquerir("epee_bois")
	flux.run.acquerir("armure_bois")
	flux.run.acquerir("potion_petite")
	flux.run.acquerir("potion_petite")
	flux.run.acquerir("corde")
	flux.run.acquerir("torche")
	flux.run.acquerir("etabli_portable")
	flux.run.cicatrices.append("sang")
	flux.run.cicatrices.append("noyau")
	flux.meta.decouvrir("epee_fer")
	flux.meta.decouvrir("lame_spectrale")
	flux.meta.decouvrir("epee_cuivre")
	flux.meta.gagner_pc(8)
	flux.meta.maitriser("epee_cuivre")
	flux.lieu = "biome"
	flux.biome_courant = "biome1"
	for menu in ["titre", "pause", "equipement", "artisanat", "grimoire", "options", "controles"]:
		ui.ouvrir(menu, {"niveau": 2} if menu == "artisanat" else {})
		await capturer(menu)
		ui.fermer()
	ui.ouvrir("pause")
	ui.menus.call("_confirmer", "Abandonner ce run ? Tes PC seront comptés avec la pénalité d'échec.", "Abandonner", func() -> void: pass)
	await capturer("confirmation")
	ui.fermer()
	ui.ouvrir("fin", {"victoire": false, "biomes": 2, "secretes": 1, "elites": 1, "boss": 2, "resurrections": 1, "total": 3, "pc_total": 9, "cicatrices": 2, "morts": 2})
	await capturer("fin")
	ui.fermer()
	ui.ouvrir("fin", {"victoire": true, "biomes": 4, "secretes": 2, "elites": 3, "boss": 8, "resurrections": 2, "total": 22, "pc_total": 31, "cicatrices": 2, "morts": 2})
	await capturer("fin_victoire")
	ui.fermer()
	var boss = load("res://scripts/boss.gd").new()
	boss.nom = "Gardien des Galeries"
	boss.pv_max = 60
	boss.pv = 60
	flux.boss_actif = boss
	flux.run.bonus_degats = 1.5
	flux.run.bonus_restant = 8.0
	ui.afficher_hud(true)
	await attendre(0.3)
	boss.pv = 38
	flux.run.subir(2)
	ui.message("Recette découverte : Épée de Fer")
	ui.message("Fabrique d'abord un Établi Portable")
	await attendre(0.1)
	await capturer("hud")
	ui.annonce("Galeries Verdoyantes", "★", 3.0)
	await capturer("annonce")
	flux.boss_actif = null
	boss.free()
	quit(0)
