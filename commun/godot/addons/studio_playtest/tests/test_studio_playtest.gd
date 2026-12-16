extends RefCounted

const Recorder := preload("../studio_playtest.gd")
const Indicateur := preload("../indicateur.gd")

func run() -> Array:
	var results: Array = []
	var tree := Engine.get_main_loop() as SceneTree
	_add(results, "argument --playtest seul declencheur", Recorder.requested(PackedStringArray(["--playtest"])) and not Recorder.requested(PackedStringArray(["--dev", "playtest"])))
	var inactive = Recorder.new()
	tree.root.add_child(inactive)
	_add(results, "sans argument : inactif, sans enfant, sans bus audio, sans traitement par image", not inactive.actif and inactive.get_child_count() == 0 and AudioServer.get_bus_index("Micro") == -1 and not inactive.is_processing())
	inactive.evenement("ignore", {"a": 1})
	_add(results, "sans argument : evenement et annoncer sans effet", not FileAccess.file_exists(inactive.journal_path()) and not inactive.annoncer("texte"))
	inactive.free()

	var name := Recorder.session_name({"year": 2026, "month": 12, "day": 3, "hour": 9, "minute": 5})
	_add(results, "nom de session AAAA-MM-JJ_HHhMM", name == "2026-12-03_09h05")
	_add(results, "segments numerotes sur deux chiffres", Recorder.segment_file(name, 1) == "2026-12-03_09h05_01.wav" and Recorder.segment_file(name, 12) == "2026-12-03_09h05_12.wav")

	var folder := "user://test_studio_playtest_%d" % Time.get_ticks_usec()
	var recorder = Recorder.new()
	recorder.nom_jeu = "Jeu de test"
	var started: Array = []
	var stopped: Array = []
	recorder.enregistrement_demarre.connect(func(session: String) -> void: started.append(session))
	recorder.enregistrement_arrete.connect(func(session: String) -> void: stopped.append(session))
	recorder.evenement("ignore")
	recorder.demarrer(folder, false)
	recorder.evenement("vague", {"numero": 3, "t": 999, "evenement": "usurpe"})
	recorder.evenement("libre", {"cle": "valeur"})
	recorder.arreter()
	var lines: Array = []
	var file := FileAccess.open(recorder.journal_path(), FileAccess.READ)
	if file != null:
		while not file.eof_reached():
			var line := file.get_line().strip_edges()
			if not line.is_empty():
				lines.append(JSON.parse_string(line))
		file.close()
	var kinds: Array = lines.map(func(entry) -> String: return str(entry.get("evenement", "")) if entry is Dictionary else "")
	_add(results, "journal jsonl au bon nom", recorder.journal_path() == "%s/%s.jsonl" % [folder, recorder.nom_session] and recorder.nom_session.length() == 16)
	_add(results, "journal ordonne avec horodatage et nom du jeu", kinds == ["enregistrement_debut", "segment", "vague", "libre", "enregistrement_fin"] and lines.all(func(entry) -> bool: return entry is Dictionary and (entry.get("t") is float or entry.get("t") is int) and float(entry["t"]) >= 0.0) and str(lines[0].get("jeu", "")) == "Jeu de test")
	_add(results, "donnees libres ecrites, cles t et evenement non ecrasables", int(lines[2].get("numero", 0)) == 3 and str(lines[3].get("cle", "")) == "valeur" and float(lines[2]["t"]) < 900.0 and str(lines[2]["evenement"]) == "vague" and str(lines[1].get("fichier", "")) == recorder.nom_session + "_01.wav")
	_add(results, "inactif apres arret, signaux emis une fois", not recorder.actif and started == [recorder.nom_session] and stopped == [recorder.nom_session])
	recorder.arreter()
	_add(results, "arret repete sans effet", stopped.size() == 1)
	_add(results, "nom de session libre quand le journal existe deja", Recorder.free_name(folder, recorder.nom_session) == recorder.nom_session + "b" and Recorder.free_name(folder, "autre") == "autre")
	_add(results, "demarrage sans audio : aucun enfant ni bus", recorder.get_child_count() == 0 and AudioServer.get_bus_index("Micro") == -1)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(recorder.journal_path()))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
	recorder.free()

	var devices := PackedStringArray(["Default", "Microphone (Realtek(R) Audio)", "Microphone (Iriun Webcam)"])
	_add(results, "choix du micro par argument", Recorder.micro_choice(PackedStringArray(["--playtest", "--micro=iriun"])) == "iriun" and Recorder.pick_device(devices, "iriun") == "Microphone (Iriun Webcam)")
	_add(results, "micro inconnu ou absent = defaut", Recorder.pick_device(devices, "") == "" and Recorder.pick_device(devices, "zzz") == "")
	_add(results, "duree de segment par argument (minimum 4 s, defaut 6 s)", Recorder.segment_choice(PackedStringArray(["--playtest", "--segment=60"])) == 60.0 and Recorder.segment_choice(PackedStringArray(["--segment=2"])) == 4.0 and Recorder.segment_choice(PackedStringArray(["--playtest"])) == 6.0)
	_test_annoncer(results)
	_test_micro(results)
	_test_coupe(results)
	return results

func _add(results: Array, name: String, ok: bool, detail: String = "") -> void:
	results.append({"name": name, "ok": ok, "detail": detail})

func _events(recorder) -> Array:
	var found: Array = []
	for line in FileAccess.get_file_as_string(recorder.journal_path()).split("\n", false):
		found.append(JSON.parse_string(line))
	return found

func _test_annoncer(results: Array) -> void:
	var folder := "user://test_studio_annonce_%d" % Time.get_ticks_usec()
	var recorder = Recorder.new()
	recorder.dossier_annonces = folder + "/annonces"
	recorder.demarrer(folder, false)
	var queued: bool = recorder.annoncer("  Bonjour  ")
	var files := DirAccess.get_files_at(recorder.dossier_annonces)
	var data = JSON.parse_string(FileAccess.get_file_as_string(recorder.dossier_annonces + "/" + files[0])) if files.size() == 1 else {}
	_add(results, "annoncer depose une demande sans voix, expiration future", queued and files.size() == 1 and data is Dictionary and data["texte"] == "Bonjour" and data["audio"] == "" and float(data["expire"]) > Time.get_unix_time_from_system())
	_add(results, "annoncer vide refuse", not recorder.annoncer("   "))
	recorder.arreter()
	for name in files:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(recorder.dossier_annonces + "/" + name))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(recorder.dossier_annonces))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(recorder.journal_path()))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
	recorder.free()

func _test_micro(results: Array) -> void:
	var devices := PackedStringArray(["Default", "Microphone (Realtek(R) Audio)"])
	var folder := "user://test_micro_%d" % Time.get_ticks_usec()
	var recorder = Recorder.new()
	recorder.demarrer(folder, false)
	var chosen: String = recorder.select_micro(devices, "realtek")
	recorder.check_micro("Default", 0.5)
	var waiting: bool = recorder.micro_error == ""
	recorder.check_micro(chosen, 0.1)
	var confirmed: Dictionary = _events(recorder).back()
	_add(results, "micro confirme apres un delai du pilote audio", waiting and recorder.micro_error == "" and str(confirmed.get("evenement")) == "micro" and str(confirmed.get("peripherique")) == "Microphone (Realtek(R) Audio)")
	recorder.select_micro(devices, "realtek")
	recorder.check_micro("Default", 2.5)
	var failed: Dictionary = _events(recorder).back()
	_add(results, "micro non active : erreur visible et journalisee", recorder.micro_error.contains("realtek") and str(failed.get("evenement")) == "micro_echec" and str(failed.get("peripherique")) == "Default")
	_add(results, "micro introuvable : erreur visible", recorder.select_micro(devices, "zzz") == "" and recorder.micro_error.contains("introuvable"))
	_add(results, "indicateur : echec du micro affiche", Indicateur.mic_caption(recorder.micro_error, false, "Default").begins_with("ÉCHEC") and Indicateur.mic_caption("", false, "X") == "micro : X  (F9)" and Indicateur.mic_caption("", true, "X") == "micro : aucun signal  (F9)")
	recorder.set_device("Default")
	_add(results, "choix manuel F9 : erreur levee", recorder.micro_error == "")
	recorder.arreter()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(recorder.journal_path()))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
	recorder.free()

func _cut_time(recorder, levels: Array) -> float:
	recorder._segment_elapsed = 0.0
	recorder._quiet = 0.0
	recorder._heard = false
	var time := 0.0
	for span in levels:
		for i in range(int(round(span[0] / 0.05))):
			time += 0.05
			if recorder.segment_due(0.05, span[1]):
				return time
	return -1.0

func _test_coupe(results: Array) -> void:
	var recorder = Recorder.new()
	recorder.segment_seconds = 6.0
	var pause := _cut_time(recorder, [[3.0, -15.0], [1.0, -60.0]])
	_add(results, "coupe sur la pause apres la parole", pause > 3.3 and pause < 3.5, str(pause))
	var short := _cut_time(recorder, [[0.5, -15.0], [3.0, -60.0]])
	_add(results, "pas de coupe avant 2 s", short > 1.9 and short < 2.2, str(short))
	var continuous := _cut_time(recorder, [[12.0, -15.0]])
	_add(results, "parole continue : coupe forcee apres 9 s", continuous > 8.9 and continuous < 9.2, str(continuous))
	var silence := _cut_time(recorder, [[12.0, -60.0]])
	_add(results, "silence : un segment toutes les 6 s", silence > 5.9 and silence < 6.2, str(silence))
	recorder.free()
