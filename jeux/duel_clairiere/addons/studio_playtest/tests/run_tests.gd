extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var folder: String = get_script().resource_path.get_base_dir()
	var files: Array = []
	for name in DirAccess.get_files_at(folder):
		if name.begins_with("test_") and name.ends_with(".gd"):
			files.append(folder.path_join(name))
	files.sort()
	var total := 0
	var failed := 0
	for path in files:
		var test_script = load(path)
		if test_script == null or not test_script.can_instantiate():
			print("[ECHEC] Chargement impossible: ", path)
			failed += 1
			continue
		var instance = test_script.new()
		var results: Array = await instance.run()
		for result in results:
			total += 1
			if bool(result.get("ok", false)):
				print("[OK] ", path.get_file(), " :: ", result.get("name", ""))
			else:
				failed += 1
				print("[ECHEC] ", path.get_file(), " :: ", result.get("name", ""), " -> ", result.get("detail", ""))
	if files.is_empty():
		print("[ECHEC] Aucun fichier de test trouve")
		failed += 1
	print("")
	print("Tests executes: ", total, " | Echecs: ", failed)
	quit(1 if failed > 0 else 0)
