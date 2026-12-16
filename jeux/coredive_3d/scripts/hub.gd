class_name Hub
extends Node3D

var joueur: Joueur
var portails := {}
var grimoire: Interactif
var etabli: Interactif
var portail_miroir: Interactif
var config := {}

func _ready() -> void:
	config = Donnees.dico("hub")
	var theme := {"sol": "#3a3644", "sol2": "#22202a", "mur": "#34303e", "accent": "#ffb070", "brouillard": "#12101c", "densite": 0.022, "ambiante": "#6a6a90", "energie_ambiante": 0.55, "soleil": "#c8d6ff", "energie_soleil": 0.7, "ciel": "#07060c", "plafond": true}
	add_child(Fabrique.environnement(theme))
	var rayon := float(config.get("rayon", 15.0))
	var sol := Fabrique.materiau_roche(Color("#4a4458"), Color("#221f2c"), 0.14)
	var corps := StaticBody3D.new()
	corps.collision_layer = Fabrique.COUCHE_MONDE
	var forme := CollisionShape3D.new()
	var cylindre := CylinderShape3D.new()
	cylindre.radius = rayon + 3.0
	cylindre.height = 2.0
	forme.shape = cylindre
	corps.add_child(forme)
	corps.position.y = -1.0
	corps.add_child(Fabrique.piece("c", Vector3.ZERO, Vector3((rayon + 3.0) * 2.0, 2.0, (rayon + 3.0) * 2.0), sol))
	add_child(corps)
	add_child(Fabrique.piece("k", Vector3(0, -2.0 - rayon * 0.6, 0), Vector3((rayon + 3.0) * 2.0, rayon * 1.2, (rayon + 3.0) * 2.0), Fabrique.materiau_roche(Color("#2a2634"), Color("#121018"), 0.1), Vector3(180, 0, 0)))
	add_child(Fabrique.piece("c", Vector3(0, 0.03, 0), Vector3(9.0, 0.06, 9.0), Fabrique.materiau(Color("#ff8a3a"), 0.4, 0.8)))
	add_child(Fabrique.piece("c", Vector3(0, 0.04, 0), Vector3(8.4, 0.07, 8.4), sol))
	var alea := RandomNumberGenerator.new()
	alea.seed = 5
	for entree in config["portails"]:
		var angle := deg_to_rad(float(entree["angle_deg"]))
		var couleur := Donnees.couleur(entree["couleur"])
		var p := Vector3(cos(angle), 0, sin(angle)) * (rayon - 1.0)
		var interactif := Interactif.new()
		interactif.genre = "portail"
		interactif.texte = "Entrer : %s %s" % [String(entree["nom"]), "★".repeat(int(Donnees.biome(String(entree["biome"])).get("etoiles", 1)))]
		interactif.portee = 1.0
		interactif.donnees = {"biome": String(entree["biome"])}
		interactif.position = p
		interactif.rotation.y = -angle + PI * 0.5
		interactif.add_child(Fabrique.portail(couleur, 4.2))
		var nom := Fabrique.etiquette(String(entree["nom"]), couleur, 56)
		nom.position.y = 5.6
		interactif.add_child(nom)
		var biome := String(entree["biome"])
		interactif.active.connect(func(_j: Joueur) -> void: Flux.entrer_biome(biome))
		add_child(interactif)
		portails[biome] = interactif
		add_child(Fabrique.piece("b", p * 0.62 + Vector3(0, 0.03, 0), Vector3(0.5, 0.05, rayon * 0.55), Fabrique.materiau(couleur, 0.4, 1.6), Vector3(0, rad_to_deg(-angle) + 90.0, 0)))
	grimoire = Interactif.new()
	grimoire.genre = "grimoire"
	grimoire.texte = "Consulter le Grimoire"
	grimoire.position = Vector3(-5.5, 0, -5.5)
	grimoire.add_child(Fabrique.piece("b", Vector3(0, 0.6, 0), Vector3(1.1, 1.2, 1.1), Fabrique.materiau_roche(Color("#5a5468"), Color("#2a2634"), 0.5)))
	grimoire.add_child(Fabrique.piece("b", Vector3(0, 1.32, 0), Vector3(0.9, 0.14, 0.7), Fabrique.materiau(Color("#b88cff"), 0.4, 2.2), Vector3(14, 0, 0)))
	var lueur_grimoire := Fabrique.lueur(Color("#b88cff"), 7.0, 1.6)
	lueur_grimoire.position.y = 2.0
	grimoire.add_child(lueur_grimoire)
	var titre_grimoire := Fabrique.etiquette("Grimoire", Color("#d9c2ff"), 48)
	titre_grimoire.position.y = 2.6
	grimoire.add_child(titre_grimoire)
	grimoire.active.connect(func(_j: Joueur) -> void: Flux.interface.ouvrir("grimoire", {}))
	add_child(grimoire)
	etabli = Interactif.new()
	etabli.genre = "etabli"
	etabli.texte = "Établi de niveau %d" % int(config.get("etabli_niveau", 1))
	etabli.position = Vector3(5.5, 0, -5.5)
	etabli.add_child(Niveau.modele_etabli(int(config.get("etabli_niveau", 1))))
	var titre_etabli := Fabrique.etiquette("Établi", Color("#ffd27a"), 48)
	titre_etabli.position.y = 2.6
	etabli.add_child(titre_etabli)
	etabli.active.connect(func(_j: Joueur) -> void: Flux.interface.ouvrir("artisanat", {"niveau": int(config.get("etabli_niveau", 1))}))
	add_child(etabli)
	if Flux.run.miroir_ouvert():
		portail_miroir = Interactif.new()
		portail_miroir.genre = "miroir"
		portail_miroir.texte = "Affronter : %s" % String(config["miroir"]["nom"])
		portail_miroir.portee = 1.0
		portail_miroir.position = Vector3(0, 0, -9.0)
		portail_miroir.add_child(Fabrique.portail(Donnees.couleur(config["miroir"]["couleur"]), 5.0))
		var titre := Fabrique.etiquette(String(config["miroir"]["nom"]), Donnees.couleur(config["miroir"]["couleur"]), 60)
		titre.position.y = 6.6
		portail_miroir.add_child(titre)
		portail_miroir.active.connect(func(_j: Joueur) -> void: Flux.entrer_miroir())
		add_child(portail_miroir)
	var coeur := Fabrique.piece("p", Vector3(0, 9.0, 0), Vector3(1.6, 3.4, 1.6), Fabrique.materiau(Color("#ff8a3a"), 0.2, 5.0))
	coeur.name = "Coeur"
	add_child(coeur)
	var lumiere := Fabrique.lueur(Color("#ffb070"), 34.0, 2.6, true)
	lumiere.position = Vector3(0, 8.0, 0)
	add_child(lumiere)
	for i in 18:
		var angle := alea.randf() * TAU
		var distance := alea.randf_range(rayon + 6.0, rayon + 26.0)
		var taille := alea.randf_range(1.5, 6.0)
		add_child(Fabrique.piece("s", Vector3(cos(angle) * distance, alea.randf_range(-6.0, 14.0), sin(angle) * distance), Vector3(taille, taille * 0.6, taille), Fabrique.materiau_roche(Color("#3a3444"), Color("#1a1620"), 0.2), Vector3(alea.randf() * 40.0, alea.randf() * 180.0, 0)))
	for i in 10:
		var angle := TAU * float(i) / 10.0 + 0.3
		var d := Fabrique.decor("monolithe" if i % 2 == 0 else "cristal", alea, {"accent": "#7fd6ff", "mur": "#34303e"})
		d.position = Vector3(cos(angle), 0, sin(angle)) * (rayon + 1.6)
		add_child(d)
	var particules := Fabrique.ambiance_particules(Color("#ffc890"), Vector3(40, 12, 40), 110, 0.4, 0.04)
	particules.position.y = 5.0
	add_child(particules)
	joueur = Salle.creer_joueur(self, Vector3(0, 0.3, 3.0), 0.0)
	joueur.seuil_chute = -12.0

func _process(delta: float) -> void:
	var coeur := get_node_or_null("Coeur") as Node3D
	if coeur != null:
		coeur.rotate_y(delta * 0.6)

func reprendre() -> void:
	joueur.ranimer()
	joueur.placer(Vector3(0, 0.3, 3.0), 0.0)
