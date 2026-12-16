extends Node

const FICHIER_CONFIG := "res://data/audio.json"
const BUS_MUSIQUE := "Musique"
const BUS_EFFETS := "Effets"
const TAILLE_POOL := 12
const VOLUME_SILENCE := -80.0
const DISTANCE_MAX_3D := 60.0

var volume_musique := 0.7
var volume_effets := 0.9
var compteur := {}

var _initialise := false
var _muet := false
var _effets := {}
var _musiques := {}
var _cache_effets := {}
var _cache_musiques := {}
var _pool: Array[AudioStreamPlayer] = []
var _prochain := 0
var _lecteurs_musique: Array[AudioStreamPlayer] = []
var _actif := 0
var _musique_courante := ""
var _tween: Tween
var _bip: AudioStreamWAV
var _alea := RandomNumberGenerator.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_initialiser()


func jouer(nom: String, position: Variant = null, volume_db: float = 0.0) -> void:
	_initialiser()
	compteur[nom] = int(compteur.get(nom, 0)) + 1
	if _muet or not is_inside_tree():
		return
	var flux: AudioStream = _flux_effet(nom)
	var info: Dictionary = _info(_effets, nom)
	var volume: float = float(info.get("volume_db", 0.0)) + volume_db
	var variation: float = absf(float(info.get("variation", 0.0)))
	var hauteur: float = 1.0
	if variation > 0.0:
		hauteur = maxf(0.05, 1.0 + _alea.randf_range(-variation, variation))
	if position is Vector3:
		var parent: Node = get_tree().current_scene
		if parent == null or not parent.is_inside_tree():
			parent = get_tree().root
		var lecteur_3d := AudioStreamPlayer3D.new()
		lecteur_3d.stream = flux
		lecteur_3d.bus = BUS_EFFETS
		lecteur_3d.volume_db = volume
		lecteur_3d.pitch_scale = hauteur
		lecteur_3d.max_distance = DISTANCE_MAX_3D
		lecteur_3d.finished.connect(lecteur_3d.queue_free)
		parent.add_child(lecteur_3d)
		lecteur_3d.global_position = position as Vector3
		lecteur_3d.play()
		return
	var lecteur: AudioStreamPlayer = _lecteur_libre()
	lecteur.stop()
	lecteur.stream = flux
	lecteur.volume_db = volume
	lecteur.pitch_scale = hauteur
	lecteur.play()


func musique(nom: String, fondu: float = 1.0) -> void:
	_initialiser()
	if nom != "":
		compteur[nom] = int(compteur.get(nom, 0)) + 1
	if nom == _musique_courante:
		return
	if _muet:
		_musique_courante = nom
		return
	if not is_inside_tree():
		return
	_musique_courante = nom
	var duree: float = maxf(fondu, 0.01)
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween()
	_tween.set_parallel(true)
	var ancien: AudioStreamPlayer = _lecteurs_musique[_actif]
	if ancien.playing:
		_tween.tween_property(ancien, "volume_db", VOLUME_SILENCE, duree)
		_tween.tween_callback(ancien.stop).set_delay(duree)
	var flux: AudioStream = null
	if nom != "":
		flux = _flux_musique(nom)
	if flux == null:
		if not ancien.playing:
			_tween.kill()
		return
	_actif = 1 - _actif
	var nouveau: AudioStreamPlayer = _lecteurs_musique[_actif]
	var cible: float = float(_info(_musiques, nom).get("volume_db", 0.0))
	nouveau.stop()
	nouveau.stream = flux
	nouveau.volume_db = VOLUME_SILENCE
	nouveau.play()
	_tween.tween_property(nouveau, "volume_db", cible, duree)


func regler(niveau_musique: float, niveau_effets: float) -> void:
	volume_musique = clampf(niveau_musique, 0.0, 1.0)
	volume_effets = clampf(niveau_effets, 0.0, 1.0)
	_assurer_bus()
	_appliquer_bus(BUS_MUSIQUE, volume_musique)
	_appliquer_bus(BUS_EFFETS, volume_effets)


func noms_effets() -> Array:
	_initialiser()
	return _effets.keys()


func noms_musiques() -> Array:
	_initialiser()
	return _musiques.keys()


func _initialiser() -> void:
	if _initialise:
		return
	_initialise = true
	_muet = DisplayServer.get_name() == "headless"
	_alea.randomize()
	_charger_config()
	regler(volume_musique, volume_effets)
	for _i: int in range(TAILLE_POOL):
		var lecteur := AudioStreamPlayer.new()
		lecteur.bus = BUS_EFFETS
		add_child(lecteur)
		_pool.append(lecteur)
	for _i: int in range(2):
		var lecteur_musique := AudioStreamPlayer.new()
		lecteur_musique.bus = BUS_MUSIQUE
		lecteur_musique.volume_db = VOLUME_SILENCE
		add_child(lecteur_musique)
		_lecteurs_musique.append(lecteur_musique)


func _charger_config() -> void:
	if not FileAccess.file_exists(FICHIER_CONFIG):
		return
	var texte: String = FileAccess.get_file_as_string(FICHIER_CONFIG)
	var donnees: Variant = JSON.parse_string(texte)
	if not donnees is Dictionary:
		return
	var racine: Dictionary = donnees
	var effets: Variant = racine.get("effets", {})
	if effets is Dictionary:
		_effets = effets
	var musiques: Variant = racine.get("musiques", {})
	if musiques is Dictionary:
		_musiques = musiques


func _info(source: Dictionary, nom: String) -> Dictionary:
	var valeur: Variant = source.get(nom)
	if valeur is Dictionary:
		return valeur
	return {}


func _charger_flux(chemin: String) -> AudioStream:
	if chemin == "" or not ResourceLoader.exists(chemin):
		return null
	var ressource: Resource = load(chemin)
	if ressource is AudioStream:
		return ressource
	return null


func _flux_effet(nom: String) -> AudioStream:
	if _cache_effets.has(nom):
		return _cache_effets[nom]
	var flux: AudioStream = _charger_flux(String(_info(_effets, nom).get("fichier", "")))
	if flux == null:
		flux = _bip_genere()
	_cache_effets[nom] = flux
	return flux


func _flux_musique(nom: String) -> AudioStream:
	if _cache_musiques.has(nom):
		return _cache_musiques[nom]
	var flux: AudioStream = _charger_flux(String(_info(_musiques, nom).get("fichier", "")))
	if flux is AudioStreamOggVorbis:
		(flux as AudioStreamOggVorbis).loop = true
	elif flux is AudioStreamMP3:
		(flux as AudioStreamMP3).loop = true
	_cache_musiques[nom] = flux
	return flux


func _bip_genere() -> AudioStreamWAV:
	if _bip != null:
		return _bip
	var frequence: int = 22050
	var echantillons: int = int(0.12 * float(frequence))
	var donnees := PackedByteArray()
	donnees.resize(echantillons * 2)
	for i: int in range(echantillons):
		var t: float = float(i) / float(frequence)
		var enveloppe: float = 1.0 - float(i) / float(echantillons)
		var valeur: float = sin(TAU * 660.0 * t) * 0.35 * enveloppe
		donnees.encode_s16(i * 2, int(valeur * 32767.0))
	_bip = AudioStreamWAV.new()
	_bip.format = AudioStreamWAV.FORMAT_16_BITS
	_bip.mix_rate = frequence
	_bip.stereo = false
	_bip.data = donnees
	return _bip


func _lecteur_libre() -> AudioStreamPlayer:
	for lecteur: AudioStreamPlayer in _pool:
		if not lecteur.playing:
			return lecteur
	var choisi: AudioStreamPlayer = _pool[_prochain]
	_prochain = (_prochain + 1) % _pool.size()
	return choisi


func _assurer_bus() -> void:
	for nom_bus: String in [BUS_MUSIQUE, BUS_EFFETS]:
		if AudioServer.get_bus_index(nom_bus) == -1:
			AudioServer.add_bus()
			var index: int = AudioServer.bus_count - 1
			AudioServer.set_bus_name(index, nom_bus)
			AudioServer.set_bus_send(index, "Master")


func _appliquer_bus(nom_bus: String, valeur: float) -> void:
	var index: int = AudioServer.get_bus_index(nom_bus)
	if index == -1:
		return
	AudioServer.set_bus_mute(index, valeur <= 0.001)
	AudioServer.set_bus_volume_db(index, linear_to_db(maxf(valeur, 0.001)))
