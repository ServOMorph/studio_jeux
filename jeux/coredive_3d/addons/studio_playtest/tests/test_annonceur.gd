extends RefCounted

const Annonceur := preload("../annonceur.gd")

func run() -> Array:
	var results: Array = []
	var tree := Engine.get_main_loop() as SceneTree
	var folder := "user://test_annonces_%d" % Time.get_ticks_usec()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	var music_bus := AudioServer.bus_count
	AudioServer.add_bus(music_bus)
	AudioServer.set_bus_name(music_bus, "MusiqueTest")
	var music := AudioServer.get_bus_index("MusiqueTest")
	var music_db := AudioServer.get_bus_volume_db(music)
	var effects := AudioServer.get_bus_effect_count(music)
	var buses := AudioServer.bus_count
	var was_paused := tree.paused

	var announcer = Annonceur.new()
	announcer.folder = folder
	announcer.bus_musique = "MusiqueTest"
	var events: Array = []
	announcer.debut.connect(func(id: String, texte: String) -> void: events.append(["debut", id, texte]))
	announcer.fin.connect(func(id: String, interrompue: bool) -> void: events.append(["fin", id, interrompue]))
	tree.root.add_child(announcer)
	announcer.set_process(false)
	tree.paused = true
	Annonceur.beep([440.0]).save_to_wav(folder + "/002.wav")
	_write(folder + "/001.json", {"id": "vieille", "texte": "périmée", "audio": "", "expire": 1.0})
	_write(folder + "/002.json", {"id": "a1", "texte": "Fonction prête", "audio": "002.wav", "expire": Time.get_unix_time_from_system() + 60.0})
	announcer.advance(0.1)
	_add(results, "annonce : la plus ancienne valide est prise, les fichiers consommes", announcer.current.get("id") == "a1" and announcer.current.get("flux") != null and DirAccess.get_files_at(folder).is_empty(), str(DirAccess.get_files_at(folder)))
	announcer.advance(Annonceur.FADE_DOWN)
	_add(results, "annonce : musique baissee, sous-titre affiche, meme en pause", is_equal_approx(announcer.duck_db(), Annonceur.DUCK_DB) and announcer.phase == Annonceur.Phase.BIP and announcer.subtitle.text.contains("Fonction prête") and announcer.can_process())
	for i in range(80):
		announcer.advance(0.1)
	_add(results, "annonce : musique remontee et repos sans toucher au reglage", announcer.phase == Annonceur.Phase.REPOS and announcer.duck_db() == 0.0 and AudioServer.get_bus_volume_db(music) == music_db)
	_add(results, "annonce : signaux debut et fin", events == [["debut", "a1", "Fonction prête"], ["fin", "a1", false]], str(events))

	_write(folder + "/003.json", {"id": "a2", "texte": "Sans voix", "audio": "", "expire": Time.get_unix_time_from_system() + 60.0})
	announcer.advance(1.0)
	announcer.advance(Annonceur.FADE_DOWN)
	announcer.interrupt()
	_add(results, "annonce : sous-titre seul possible, interruption rend la musique", announcer.phase == Annonceur.Phase.REPOS and announcer.duck_db() == 0.0 and announcer.current.is_empty() and events.back() == ["fin", "a2", true])

	announcer.free()
	_add(results, "annonce : effet retire de la musique, bus de voix retire", AudioServer.bus_count == buses and AudioServer.get_bus_effect_count(music) == effects)

	var without_music = Annonceur.new()
	without_music.folder = folder
	without_music.bus_musique = "BusInexistant"
	tree.root.add_child(without_music)
	without_music.set_process(false)
	_write(folder + "/004.json", {"id": "a3", "texte": "Sans bus musique", "audio": "", "expire": Time.get_unix_time_from_system() + 60.0})
	without_music.advance(0.1)
	without_music.advance(Annonceur.FADE_DOWN)
	_add(results, "annonce : bus de musique absent toleré", without_music.phase == Annonceur.Phase.BIP)
	without_music.free()

	AudioServer.remove_bus(AudioServer.get_bus_index("MusiqueTest"))
	tree.paused = was_paused
	for name in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(folder + "/" + name))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
	return results

func _write(path: String, data: Dictionary) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()

func _add(results: Array, name: String, ok: bool, detail: String = "") -> void:
	results.append({"name": name, "ok": ok, "detail": detail})
