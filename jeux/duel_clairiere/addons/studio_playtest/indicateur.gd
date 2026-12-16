extends CanvasLayer

const MIC_GATE_DB := -38.0
const MIC_FULL_DB := -10.0
const DEAD_DB := -80.0
const DEAD_SECONDS := 5.0
const SAMPLES := 48
const SAMPLE_SECONDS := 0.033
const WIDTH := 200.0
const HEIGHT := 40.0

var enregistreur: Node
var samples := PackedFloat32Array()
var widget: Control
var _sample_wait := 0.0
var _peak := 0.0
var _dead_time := 0.0
var _last_usec := 0
var _background := StyleBoxFlat.new()

static func level(db: float, floor_db: float, full_db: float) -> float:
	if db <= floor_db:
		return 0.0
	return clampf(remap(db, floor_db, full_db, 0.2, 1.0), 0.2, 1.0)

static func mic_caption(failure: String, silent: bool, device: String) -> String:
	if failure != "":
		return "ÉCHEC : %s  (F9)" % failure
	return "micro : aucun signal  (F9)" if silent else "micro : %s  (F9)" % device

func _ready() -> void:
	layer = 140
	process_mode = Node.PROCESS_MODE_ALWAYS
	samples.resize(SAMPLES)
	_background.bg_color = Color(0.02, 0.04, 0.07, 0.55)
	_background.set_corner_radius_all(8)
	widget = Control.new()
	widget.mouse_filter = Control.MOUSE_FILTER_IGNORE
	widget.size = Vector2(WIDTH, HEIGHT)
	widget.draw.connect(_draw_widget)
	add_child(widget)

func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var delta := 0.0 if _last_usec == 0 else (now - _last_usec) / 1000000.0
	_last_usec = now
	var mic: bool = enregistreur != null and enregistreur.micro_actif()
	advance(delta, mic, enregistreur.micro_level_db() if mic else -200.0)
	widget.position = Vector2(widget.get_viewport_rect().size.x - WIDTH - 10.0, 6.0)
	widget.queue_redraw()

func advance(delta: float, mic: bool, mic_db: float) -> void:
	_dead_time = _dead_time + delta if mic and mic_db <= DEAD_DB else 0.0
	if mic:
		_peak = maxf(_peak, level(mic_db, MIC_GATE_DB, MIC_FULL_DB))
	_sample_wait += delta
	while _sample_wait >= SAMPLE_SECONDS:
		_sample_wait -= SAMPLE_SECONDS
		samples.remove_at(0)
		samples.append(_peak)
		_peak = level(mic_db, MIC_GATE_DB, MIC_FULL_DB) if mic else 0.0

func mic_silent() -> bool:
	return _dead_time >= DEAD_SECONDS

func _draw_widget() -> void:
	var font := ThemeDB.fallback_font
	var failure: String = enregistreur.micro_error if enregistreur != null else ""
	var silent := mic_silent()
	widget.draw_style_box(_background, Rect2(0.0, 0.0, WIDTH, HEIGHT))
	var middle := 14.0
	widget.draw_circle(Vector2(10.0, middle), 3.5, Color(0.95, 0.2, 0.2, 0.9))
	widget.draw_string(font, Vector2(16.0, middle + 3.5), "REC", HORIZONTAL_ALIGNMENT_LEFT, -1.0, 9, Color(0.95, 0.45, 0.45, 0.9))
	var points := PackedVector2Array()
	var loudest := 0.0
	var start := 42.0
	var step := (WIDTH - 8.0 - start) / (SAMPLES - 1)
	for index in range(SAMPLES):
		var amplitude := samples[index]
		loudest = maxf(loudest, amplitude)
		points.append(Vector2(start + index * step, middle + sin(index * 1.9) * amplitude * 10.0))
	var line_color := Color(0.55, 1.0, 0.65) if loudest > 0.0 else Color(0.55, 0.6, 0.66, 0.8)
	widget.draw_polyline(points, Color(1.0, 0.6, 0.2) if silent else line_color, 1.5, true)
	var caption := mic_caption(failure, silent, AudioServer.input_device)
	widget.draw_string(font, Vector2(8.0, 34.0), caption, HORIZONTAL_ALIGNMENT_LEFT, WIDTH - 14.0, 9, Color(1.0, 0.65, 0.3) if silent or failure != "" else Color(0.7, 0.74, 0.8, 0.75))
