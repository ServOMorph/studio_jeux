class_name Arene
extends Node3D

var mode := "voile"
var lieu_retour := "biome"
var joueur: Joueur
var boss: Boss
var contenu: Node3D
var rayon := 17.0

func _ready() -> void:
	var voile := mode == "voile"
	var theme := {"sol": "#2c2c3a", "sol2": "#15151c", "mur": "#30303c", "accent": "#b9c6ff" if voile else "#ff9a4a", "brouillard": "#0a0a14" if voile else "#1c0a06", "densite": 0.012, "ambiante": "#7a84b0" if voile else "#a06a50", "energie_ambiante": 0.6, "soleil": "#c8d0ff" if voile else "#ffb080", "energie_soleil": 0.8, "ciel": "#1c2248" if voile else "#3a1408", "plafond": false}
	add_child(Fabrique.environnement(theme))
	var sol := Fabrique.materiau_roche(Color(String(theme["sol"])), Color(String(theme["sol2"])), 0.14)
	var corps := StaticBody3D.new()
	corps.collision_layer = Fabrique.COUCHE_MONDE
	var forme := CollisionShape3D.new()
	var cylindre := CylinderShape3D.new()
	cylindre.radius = rayon
	cylindre.height = 2.0
	forme.shape = cylindre
	corps.add_child(forme)
	corps.position.y = -1.0
	corps.add_child(Fabrique.piece("c", Vector3.ZERO, Vector3(rayon * 2.0, 2.0, rayon * 2.0), sol))
	add_child(corps)
	add_child(Fabrique.piece("k", Vector3(0, -2.0 - rayon * 0.5, 0), Vector3(rayon * 2.0, rayon, rayon * 2.0), Fabrique.materiau_roche(Color("#22222c"), Color("#0c0c12"), 0.1), Vector3(180, 0, 0)))
	var accent := Color(String(theme["accent"]))
	for i in 3:
		var r := rayon * (0.35 + 0.3 * float(i))
		add_child(Fabrique.piece("c", Vector3(0, 0.02 + 0.005 * float(i), 0), Vector3(r * 2.0, 0.03, r * 2.0), Fabrique.materiau(accent.darkened(0.2 * float(i)), 0.5, 0.8)))
		add_child(Fabrique.piece("c", Vector3(0, 0.03 + 0.005 * float(i), 0), Vector3(r * 2.0 - 0.3, 0.035, r * 2.0 - 0.3), sol))
	var alea := RandomNumberGenerator.new()
	alea.seed = 21 if voile else 22
	var themes: Array = []
	for id in Donnees.BIOMES:
		themes.append(Donnees.biome(id).get("theme", {}))
	for i in 22:
		var angle := alea.randf() * TAU
		var distance := alea.randf_range(rayon + 7.0, rayon + 42.0)
		var fragment := Node3D.new()
		fragment.position = Vector3(cos(angle) * distance, alea.randf_range(-10.0, 18.0), sin(angle) * distance)
		fragment.rotation_degrees = Vector3(alea.randf_range(-25, 25), alea.randf() * 360.0, alea.randf_range(-25, 25))
		var t: Dictionary = themes[i % themes.size()]
		var taille := alea.randf_range(4.0, 10.0)
		fragment.add_child(Fabrique.piece("b", Vector3.ZERO, Vector3(taille, 1.0, taille), Fabrique.materiau_roche(Color(String(t.get("sol", "#444444"))), Color(String(t.get("sol2", "#222222"))), 0.14)))
		var genres: Array = t.get("decor", [])
		if not genres.is_empty():
			var genre := String(genres[alea.randi_range(0, genres.size() - 1)])
			if genre != "nuage" and genre != "rail":
				var d := Fabrique.decor(genre, alea, t)
				d.position.y = 0.5
				d.scale = Vector3.ONE * 1.6
				fragment.add_child(d)
		add_child(fragment)
	if voile:
		var ombre := Fabrique.materiau_shader(Fabrique.SHADER_SPECTRE, {"couleur": Color("#8a96c8"), "force": 1.2})
		for i in 12:
			var angle := TAU * float(i) / 12.0
			var silhouette := Node3D.new()
			silhouette.position = Vector3(cos(angle), 0, sin(angle)) * (rayon + 2.5) + Vector3(0, alea.randf_range(0.5, 2.5), 0)
			silhouette.add_child(Fabrique.piece("c", Vector3(0, 0.9, 0), Vector3(0.6, 1.5, 0.6), ombre))
			silhouette.add_child(Fabrique.piece("s", Vector3(0, 1.9, 0), Vector3.ONE * 0.5, ombre))
			add_child(silhouette)
	var etoiles := Fabrique.ambiance_particules(Color("#dfe6ff") if voile else Color("#ffb070"), Vector3(120, 50, 120), 260, 0.15, 0.06)
	etoiles.position.y = 14.0
	add_child(etoiles)
	var lumiere := Fabrique.lueur(accent, 40.0, 2.2, true)
	lumiere.position = Vector3(0, 12.0, 0)
	add_child(lumiere)
	contenu = Node3D.new()
	add_child(contenu)
	joueur = Salle.creer_joueur(self, Vector3(0, 0.3, 9.0), 0.0)
	joueur.seuil_chute = -10.0
	_creer_boss()

func _creer_boss() -> void:
	boss = Boss.new()
	if mode == "voile":
		var config: Dictionary = (Donnees.dico("boss")["veilleur_cendres"] as Dictionary).duplicate(true)
		if Flux.run.morts >= 3 and config.has("attaque_palier3"):
			(config["attaques"] as Array).append(config["attaque_palier3"])
		boss.preparer("veilleur_cendres", config, Flux.run.multiplicateur_gardien())
	else:
		var config := Miroir.composer(Flux.run)
		boss.preparer("miroir_noyau", config)
		joueur.multiplicateur_soin = float(config.get("soin_joueur_mult", 1.0))
		Flux.emettre("miroir", {"modules": config["modules"], "mutations": config["mutations"], "corps": config["corps"], "pv": config["pv"]})
	boss.limites = Vector3(rayon - 3.0, 0, rayon - 3.0)
	boss.centre_arene = global_position
	boss.invocateur = invoquer
	boss.position = Vector3(0, 0.3, -8.0)
	boss.vaincu.connect(_sur_boss_vaincu)
	contenu.add_child(boss)

func invoquer(type: String, position_monde: Vector3) -> Variant:
	var ennemi := Ennemi.new()
	ennemi.preparer(type, false, {})
	ennemi.invoque = true
	ennemi.eveille = true
	ennemi.position = position_monde + Vector3(0, 0.3, 0)
	contenu.add_child(ennemi)
	return ennemi

func ennemis_vivants() -> Array:
	var liste: Array = []
	for e in get_tree().get_nodes_in_group("ennemis"):
		if is_instance_valid(e) and contenu.is_ancestor_of(e):
			liste.append(e)
	return liste

func _sur_boss_vaincu(_b: Boss) -> void:
	joueur.invulnerable = 6.0
	if mode == "voile":
		Flux.resurrection(lieu_retour)
	else:
		Flux.fin_run(true)

func reprendre() -> void:
	joueur.ranimer()
	joueur.placer(Vector3(0, 0.3, 9.0), 0.0)
	if boss != null and is_instance_valid(boss):
		Flux.boss_actif = boss
