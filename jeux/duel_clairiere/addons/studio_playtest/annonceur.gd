extends Node

signal debut(id: String, texte: String)
signal fin(id: String, interrompue: bool)

enum Phase { REPOS, BAISSE, BIP, VOIX, FIN, REMONTEE }

const BUS_NAME := "AnnonceIA"
const DUCK_DB := -18.0
const FADE_DOWN := 0.6
const FADE_UP := 1.2
const TAIL := 0.25
const POLL_INTERVAL := 0.5
const MIX_RATE := 22050

var folder := "user://studio_playtest/annonces"
var bus_musique := "Music"
var titre := "IA · liaison casque"
var enregistreur: Node
var phase := Phase.REPOS
var current: Dictionary = {}
var voice: AudioStreamPlayer
var subtitle: Label
var _beeper: AudioStreamPlayer
var _layer: CanvasLayer
var _duck: AudioEffectAmplify
var _open_beep: AudioStreamWAV
var _close_beep: AudioStreamWAV
var _elapsed := 0.0
var _poll := 0.0
var _voice_seconds := 0.0
var _last_usec := 0

static func estimated_seconds(text: String) -> float:
	return clampf(text.length() * 0.065, 2.0, 30.0)

static func beep(frequencies: Array) -> AudioStreamWAV:
	var data := PackedByteArray()
	for frequency in frequencies:
		var samples := int(MIX_RATE * 0.11)
		var start := data.size()
		data.resize(start + samples * 2)
		for i in range(samples):
			var envelope := minf(1.0, minf(i, samples - i) / (MIX_RATE * 0.008))
			data.encode_s16(start + i * 2, int(sin(TAU * frequency * i / MIX_RATE) * envelope * 7000.0))
		data.resize(data.size() + int(MIX_RATE * 0.03) * 2)
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = MIX_RATE
	wav.data = data
	return wav

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_open_beep = beep([880.0, 1320.0])
	_close_beep = beep([1320.0, 880.0])
	_setup_audio()
	_build_subtitle()

func _exit_tree() -> void:
	interrupt()
	var music := AudioServer.get_bus_index(bus_musique)
	if music >= 0:
		for index in range(AudioServer.get_bus_effect_count(music) - 1, -1, -1):
			if AudioServer.get_bus_effect(music, index) == _duck:
				AudioServer.remove_bus_effect(music, index)
	var bus := AudioServer.get_bus_index(BUS_NAME)
	if bus >= 0:
		AudioServer.remove_bus(bus)

func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var delta := 0.0 if _last_usec == 0 else (now - _last_usec) / 1000000.0
	_last_usec = now
	advance(delta)

func duck_db() -> float:
	return _duck.volume_db

func advance(delta: float) -> void:
	_elapsed += delta
	match phase:
		Phase.REPOS:
			_poll -= delta
			if _poll <= 0.0:
				_poll = POLL_INTERVAL
				var next := take_next()
				if not next.is_empty():
					current = next
					_enter(Phase.BAISSE)
		Phase.BAISSE:
			_duck.volume_db = DUCK_DB * minf(1.0, _elapsed / FADE_DOWN)
			if _elapsed >= FADE_DOWN:
				_begin()
		Phase.BIP:
			if _elapsed >= _open_beep.get_length():
				if voice.stream != null:
					voice.play()
				_enter(Phase.VOIX)
		Phase.VOIX:
			if _elapsed >= _voice_seconds + TAIL:
				_beeper.stream = _close_beep
				_beeper.play()
				_enter(Phase.FIN)
		Phase.FIN:
			if _elapsed >= _close_beep.get_length() + TAIL:
				_journal("annonce_fin", {"id": current.get("id", "")})
				fin.emit(str(current.get("id", "")), false)
				_layer.visible = false
				_enter(Phase.REMONTEE)
		Phase.REMONTEE:
			_duck.volume_db = DUCK_DB * maxf(0.0, 1.0 - _elapsed / FADE_UP)
			if _elapsed >= FADE_UP:
				current = {}
				voice.stream = null
				_enter(Phase.REPOS)

func interrupt() -> void:
	if phase == Phase.REPOS:
		return
	if phase in [Phase.BIP, Phase.VOIX, Phase.FIN]:
		_journal("annonce_fin", {"id": current.get("id", ""), "interrompue": true})
		fin.emit(str(current.get("id", "")), true)
	voice.stop()
	voice.stream = null
	_beeper.stop()
	_layer.visible = false
	_duck.volume_db = 0.0
	current = {}
	_enter(Phase.REPOS)

func take_next() -> Dictionary:
	if not DirAccess.dir_exists_absolute(folder):
		return {}
	var names := Array(DirAccess.get_files_at(folder)).filter(func(entry: String) -> bool: return entry.ends_with(".json"))
	names.sort()
	for file_name in names:
		var path := folder.path_join(file_name)
		var json := JSON.new()
		var valid := json.parse(FileAccess.get_file_as_string(path)) == OK and json.data is Dictionary
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
		if not valid:
			continue
		var data: Dictionary = json.data
		var audio_name := str(data.get("audio", "")).get_file()
		var audio_path := folder.path_join(audio_name)
		var has_audio := not audio_name.is_empty() and FileAccess.file_exists(audio_path)
		var expired := float(data.get("expire", 0.0)) < Time.get_unix_time_from_system()
		var stream: AudioStreamWAV = null
		if has_audio:
			if not expired:
				stream = AudioStreamWAV.load_from_file(audio_path)
			DirAccess.remove_absolute(ProjectSettings.globalize_path(audio_path))
		var text := str(data.get("texte", ""))
		if expired or text.is_empty():
			continue
		return {"id": str(data.get("id", "")), "texte": text, "flux": stream}
	return {}

func _begin() -> void:
	var stream: AudioStreamWAV = current["flux"]
	var text: String = current["texte"]
	_voice_seconds = stream.get_length() if stream != null else estimated_seconds(text)
	voice.stream = stream
	var total := _open_beep.get_length() + _voice_seconds + _close_beep.get_length() + TAIL * 2.0
	_journal("annonce_debut", {"id": current["id"], "texte": text, "duree": snappedf(total, 0.01)})
	debut.emit(str(current["id"]), text)
	subtitle.text = titre + "\n" + text
	_layer.visible = true
	_beeper.stream = _open_beep
	_beeper.play()
	_enter(Phase.BIP)

func _journal(nom: String, donnees: Dictionary) -> void:
	if enregistreur != null:
		enregistreur.evenement(nom, donnees)

func _enter(next: Phase) -> void:
	phase = next
	_elapsed = 0.0

func _setup_audio() -> void:
	_duck = AudioEffectAmplify.new()
	_duck.volume_db = 0.0
	var music := AudioServer.get_bus_index(bus_musique)
	if music >= 0:
		AudioServer.add_bus_effect(music, _duck)
	AudioServer.add_bus()
	var bus := AudioServer.bus_count - 1
	AudioServer.set_bus_name(bus, BUS_NAME)
	AudioServer.set_bus_send(bus, "Master")
	AudioServer.set_bus_volume_db(bus, 2.0)
	var high := AudioEffectHighPassFilter.new()
	high.cutoff_hz = 320.0
	AudioServer.add_bus_effect(bus, high)
	var low := AudioEffectLowPassFilter.new()
	low.cutoff_hz = 3800.0
	AudioServer.add_bus_effect(bus, low)
	voice = AudioStreamPlayer.new()
	voice.bus = BUS_NAME
	add_child(voice)
	_beeper = AudioStreamPlayer.new()
	_beeper.bus = BUS_NAME
	add_child(_beeper)

func _build_subtitle() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 135
	_layer.visible = false
	add_child(_layer)
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.02, 0.05, 0.08, 0.82)
	style.border_color = Color(0.45, 0.9, 1.0, 0.8)
	style.border_width_left = 3
	style.set_corner_radius_all(8)
	style.set_content_margin_all(12)
	panel.add_theme_stylebox_override("panel", style)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.anchor_left = 0.2
	panel.anchor_right = 0.8
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.offset_top = -130.0
	panel.offset_bottom = -130.0
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_layer.add_child(panel)
	subtitle = Label.new()
	subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.add_theme_font_size_override("font_size", 17)
	subtitle.add_theme_color_override("font_color", Color(0.75, 0.95, 1.0))
	panel.add_child(subtitle)
