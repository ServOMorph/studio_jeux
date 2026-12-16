extends Node

signal enregistrement_demarre(session: String)
signal enregistrement_arrete(session: String)
signal annonce_demarree(id: String, texte: String)
signal annonce_terminee(id: String, interrompue: bool)

const Annonceur := preload("annonceur.gd")
const Indicateur := preload("indicateur.gd")

const ARGUMENT := "--playtest"
const DOSSIER_RACINE := "user://studio_playtest"
const DOSSIER_SESSIONS := DOSSIER_RACINE + "/sessions"
const DOSSIER_ANNONCES := DOSSIER_RACINE + "/annonces"
const BUS_NAME := "Micro"
const SILENT_BUS_NAME := "MicroSilence"
const SEGMENT_SECONDS := 6.0
const SEGMENT_FLOOR := 4.0
const CUT_AFTER := 2.0
const CUT_GRACE := 3.0
const PAUSE_SECONDS := 0.35
const SPEECH_DB := -36.0
const MICRO_TIMEOUT := 2.0
const ANNONCE_DUREE_VIE := 1800.0

var nom_jeu := ""
var actif := false
var nom_session := ""
var dossier := DOSSIER_SESSIONS
var dossier_annonces := DOSSIER_ANNONCES
var bus_musique := "Music"
var segment_seconds := SEGMENT_SECONDS
var segment_index := 0
var started_msec := 0
var micro_error := ""
var annonceur: Node
var indicateur: Node
var _segment_elapsed := 0.0
var _record: AudioEffectRecord
var _player: AudioStreamPlayer
var _last_scene := ""
var _stopped := false
var _bus_index := -1
var _wanted_micro := ""
var _target_micro := ""
var _micro_wait := -1.0
var _quiet := 0.0
var _heard := false

static func micro_choice(args: PackedStringArray) -> String:
	for arg in args:
		if arg.begins_with("--micro="):
			return arg.trim_prefix("--micro=")
	return ""

static func segment_choice(args: PackedStringArray) -> float:
	for arg in args:
		if arg.begins_with("--segment="):
			return maxf(SEGMENT_FLOOR, float(arg.trim_prefix("--segment=")))
	return SEGMENT_SECONDS

static func pick_device(devices: PackedStringArray, wanted: String) -> String:
	if wanted.is_empty():
		return ""
	for device in devices:
		if device.to_lower().contains(wanted.to_lower()):
			return device
	return ""

static func session_name(date: Dictionary) -> String:
	return "%04d-%02d-%02d_%02dh%02d" % [int(date.get("year", 0)), int(date.get("month", 0)), int(date.get("day", 0)), int(date.get("hour", 0)), int(date.get("minute", 0))]

static func free_name(target_folder: String, wanted: String) -> String:
	var candidate := wanted
	var index := 1
	while FileAccess.file_exists("%s/%s.jsonl" % [target_folder, candidate]):
		candidate = wanted + char(97 + index)
		index += 1
	return candidate

static func segment_file(base: String, index: int) -> String:
	return "%s_%02d.wav" % [base, index]

static func requested(args: PackedStringArray) -> bool:
	return args.has(ARGUMENT)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	set_process_unhandled_key_input(false)
	if nom_jeu.is_empty():
		nom_jeu = str(ProjectSettings.get_setting("application/config/name", ""))
	bus_musique = str(ProjectSettings.get_setting("studio_playtest/bus_musique", bus_musique))
	if requested(OS.get_cmdline_user_args()):
		demarrer()

func demarrer(target_folder: String = "", with_audio: bool = true) -> void:
	if actif:
		return
	dossier = target_folder if not target_folder.is_empty() else dossier
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dossier))
	nom_session = free_name(dossier, session_name(Time.get_datetime_dict_from_system()))
	segment_seconds = segment_choice(OS.get_cmdline_user_args())
	started_msec = Time.get_ticks_msec()
	segment_index = 0
	_segment_elapsed = 0.0
	_stopped = false
	actif = true
	micro_error = ""
	_wanted_micro = ""
	_micro_wait = -1.0
	set_process(true)
	set_process_unhandled_key_input(true)
	if with_audio:
		_setup_audio()
		_setup_interface()
	var chosen := _target_micro if _micro_wait >= 0.0 else AudioServer.input_device
	evenement("enregistrement_debut", {"jeu": nom_jeu, "micro": chosen, "demande": _wanted_micro})
	if micro_error != "":
		_report_micro_failure(AudioServer.input_device)
	_begin_segment()
	enregistrement_demarre.emit(nom_session)

func arreter() -> void:
	if not actif or _stopped:
		return
	_stopped = true
	_save_segment()
	evenement("enregistrement_fin")
	actif = false
	set_process(false)
	set_process_unhandled_key_input(false)
	if _record != null:
		_record.set_recording_active(false)
	if _player != null:
		_player.stop()
	enregistrement_arrete.emit(nom_session)

func est_actif() -> bool:
	return actif

func temps() -> float:
	return snappedf((Time.get_ticks_msec() - started_msec) / 1000.0, 0.01)

func journal_path() -> String:
	return "%s/%s.jsonl" % [dossier, nom_session]

func evenement(nom: String, donnees: Dictionary = {}) -> void:
	if not actif:
		return
	var entry := {"t": temps(), "evenement": nom}
	for key in donnees:
		if key != "t" and key != "evenement":
			entry[key] = donnees[key]
	var path := journal_path()
	var file := FileAccess.open(path, FileAccess.READ_WRITE) if FileAccess.file_exists(path) else FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return
	file.seek_end()
	file.store_line(JSON.stringify(entry))
	file.close()

func annoncer(texte: String) -> bool:
	var text := texte.strip_edges()
	if not actif or text.is_empty():
		return false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dossier_annonces))
	var identifiant := "%020d_godot" % (int(Time.get_unix_time_from_system() * 1000.0) * 1000000)
	var file := FileAccess.open("%s/%s.json" % [dossier_annonces, identifiant], FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"id": identifiant, "texte": text, "audio": "", "expire": Time.get_unix_time_from_system() + ANNONCE_DUREE_VIE}))
	file.close()
	return true

func micro_actif() -> bool:
	return actif and _bus_index >= 0

func micro_level_db() -> float:
	if not micro_actif():
		return -200.0
	return maxf(AudioServer.get_bus_peak_volume_left_db(_bus_index, 0), AudioServer.get_bus_peak_volume_right_db(_bus_index, 0))

func _process(delta: float) -> void:
	if not actif:
		return
	var scene := get_tree().current_scene
	var scene_path := scene.scene_file_path if scene != null else ""
	if scene_path != _last_scene:
		_last_scene = scene_path
		evenement("ecran", {"scene": scene_path.get_file().get_basename()})
	check_micro(AudioServer.input_device, delta)
	if segment_due(delta, micro_level_db()):
		_save_segment()
		_begin_segment()

func segment_due(delta: float, level_db: float) -> bool:
	_segment_elapsed += delta
	if not micro_actif() and level_db <= -200.0:
		return _segment_elapsed >= segment_seconds
	if level_db > SPEECH_DB:
		_heard = true
		_quiet = 0.0
	else:
		_quiet += delta
	if _heard and _segment_elapsed >= CUT_AFTER and _quiet >= PAUSE_SECONDS:
		return true
	if _segment_elapsed >= segment_seconds and _quiet >= 0.1:
		return true
	return _segment_elapsed >= segment_seconds + CUT_GRACE

func select_micro(devices: PackedStringArray, wanted: String) -> String:
	_wanted_micro = wanted
	_target_micro = pick_device(devices, wanted)
	micro_error = ""
	_micro_wait = -1.0
	if wanted.is_empty():
		return ""
	if _target_micro.is_empty():
		micro_error = "micro « %s » introuvable" % wanted
		return ""
	_micro_wait = 0.0
	return _target_micro

func check_micro(current: String, delta: float) -> void:
	if _micro_wait < 0.0:
		return
	if current == _target_micro:
		_micro_wait = -1.0
		evenement("micro", {"peripherique": current})
		return
	_micro_wait += delta
	if _micro_wait >= MICRO_TIMEOUT:
		_micro_wait = -1.0
		micro_error = "micro « %s » non activé" % _wanted_micro
		_report_micro_failure(current)

func _report_micro_failure(current: String) -> void:
	push_warning("Playtest : %s (actif : %s)" % [micro_error, current])
	evenement("micro_echec", {"demande": _wanted_micro, "peripherique": current})

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		arreter()

func _exit_tree() -> void:
	arreter()

func _begin_segment() -> void:
	segment_index += 1
	_segment_elapsed = 0.0
	_quiet = 0.0
	_heard = false
	evenement("segment", {"fichier": segment_file(nom_session, segment_index)})
	if _record != null:
		_record.set_recording_active(true)

func _save_segment() -> void:
	if _record == null or not _record.is_recording_active():
		return
	_record.set_recording_active(false)
	var wav := _record.get_recording()
	if wav != null:
		var file_name := segment_file(nom_session, segment_index)
		var part := "%s/part_%s" % [dossier, file_name]
		if wav.save_to_wav(part) == OK:
			DirAccess.rename_absolute(ProjectSettings.globalize_path(part), ProjectSettings.globalize_path("%s/%s" % [dossier, file_name]))

func _setup_audio() -> void:
	var silent := AudioServer.bus_count
	AudioServer.add_bus(silent)
	AudioServer.set_bus_name(silent, SILENT_BUS_NAME)
	AudioServer.set_bus_volume_db(silent, -80.0)
	AudioServer.set_bus_mute(silent, true)
	var bus := AudioServer.bus_count
	AudioServer.add_bus(bus)
	AudioServer.set_bus_name(bus, BUS_NAME)
	AudioServer.set_bus_send(bus, SILENT_BUS_NAME)
	_record = AudioEffectRecord.new()
	_record.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(bus, _record)
	_bus_index = bus
	var chosen := select_micro(AudioServer.get_input_device_list(), micro_choice(OS.get_cmdline_user_args()))
	if not chosen.is_empty():
		AudioServer.input_device = chosen
	_player = AudioStreamPlayer.new()
	_player.stream = AudioStreamMicrophone.new()
	_player.bus = BUS_NAME
	add_child(_player)
	_player.play()

func _setup_interface() -> void:
	annonceur = Annonceur.new()
	annonceur.folder = dossier_annonces
	annonceur.bus_musique = bus_musique
	annonceur.enregistreur = self
	annonceur.debut.connect(func(id: String, texte: String) -> void: annonce_demarree.emit(id, texte))
	annonceur.fin.connect(func(id: String, interrompue: bool) -> void: annonce_terminee.emit(id, interrompue))
	add_child(annonceur)
	indicateur = Indicateur.new()
	indicateur.enregistreur = self
	add_child(indicateur)

func next_device() -> void:
	var devices := AudioServer.get_input_device_list()
	if devices.is_empty():
		return
	var index := devices.find(_target_micro if _micro_wait >= 0.0 else AudioServer.input_device)
	set_device(devices[(index + 1) % devices.size()])

func set_device(device: String) -> void:
	_wanted_micro = device
	_target_micro = device
	micro_error = ""
	_micro_wait = -1.0
	AudioServer.input_device = device
	if _player != null:
		_player.stop()
		_player.play()
		_micro_wait = 0.0
	else:
		evenement("micro", {"peripherique": device})

func _unhandled_key_input(event: InputEvent) -> void:
	if actif and _player != null and event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F9:
		next_device()
		get_viewport().set_input_as_handled()
