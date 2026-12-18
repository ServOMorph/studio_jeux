class_name Hub
extends Node3D

var joueur: Joueur
var portails := {}
var grimoire: Interactif
var etabli: Interactif
var portail_miroir: Interactif
var config := {}

const DEPART := Vector3(0, 0.3, 17.0)
const CENTRE_DEPART := Vector3(0, 0, 15.0)
const RAYON_CENTRE := 6.5
const RAYON_DEPART := 5.5
const RAYON_ILOT := 4.4
const LARGEUR_PONT := 3.2

func _ilot(centre: Vector3, rayon: float, dessus: Material, dessous: Material) -> void:
	var corps := StaticBody3D.new()
	corps.collision_layer = Fabrique.COUCHE_MONDE
	corps.collision_mask = 0
	var forme := CollisionShape3D.new()
	var cylindre := CylinderShape3D.new()
	cylindre.radius = rayon
	cylindre.height = 2.0
	forme.shape = cylindre
	corps.add_child(forme)
	corps.position = centre + Vector3(0, -1.0, 0)
	corps.add_child(Fabrique.piece("c", Vector3.ZERO, Vector3(rayon * 2.0, 2.0, rayon * 2.0), dessus))
	corps.add_child(Fabrique.piece("k", Vector3(0, -1.0 - rayon * 0.7, 0), Vector3(rayon * 1.9, rayon * 1.4, rayon * 1.9), dessous, Vector3(180, 0, 0)))
	add_child(corps)

func _pont(de: Vector3, vers: Vector3, bois: Material, metal: Material) -> void:
	var axe := vers - de
	var longueur := axe.length()
	var pont := Fabrique.corps_statique((de + vers) * 0.5 + Vector3(0, -0.2, 0), Vector3(LARGEUR_PONT, 0.4, longueur), null)
	pont.rotation.y = atan2(axe.x, axe.z)
	var planches := int(longueur / 0.8)
	for i in planches:
		var z := -longueur * 0.5 + (float(i) + 0.5) * longueur / float(planches)
		pont.add_child(Fabrique.piece("b", Vector3(0, 0.12, z), Vector3(LARGEUR_PONT, 0.16, longueur / float(planches) - 0.12), bois))
	for cote in [-1.0, 1.0]:
		var x: float = cote * (LARGEUR_PONT * 0.5 - 0.08)
		pont.add_child(Fabrique.piece("b", Vector3(x, 1.05, 0), Vector3(0.08, 0.08, longueur), metal))
		pont.add_child(Fabrique.piece("b", Vector3(x, 0.6, 0), Vector3(0.06, 0.06, longueur), metal))
		var poteaux := maxi(2, int(longueur / 2.4))
		for i in poteaux + 1:
			var z := -longueur * 0.5 + float(i) * longueur / float(poteaux)
			pont.add_child(Fabrique.piece("b", Vector3(x, 0.65, z), Vector3(0.16, 1.1, 0.16), metal))
	add_child(pont)

func _ruine(centre: Vector3, taille: float, alea: RandomNumberGenerator, roche: Material, sombre: Material) -> void:
	var racine := Node3D.new()
	racine.position = centre
	racine.rotation.y = alea.randf() * TAU
	racine.add_child(Fabrique.piece("c", Vector3(0, -taille * 0.15, 0), Vector3(taille * 2.0, taille * 0.3, taille * 2.0), roche))
	racine.add_child(Fabrique.piece("k", Vector3(0, -taille * 0.3 - taille * 0.9, 0), Vector3(taille * 1.9, taille * 1.8, taille * 1.9), sombre, Vector3(180, 0, 0)))
	var hauteur := taille * alea.randf_range(1.2, 2.4)
	racine.add_child(Fabrique.piece("c", Vector3(taille * 0.2, hauteur * 0.5, 0), Vector3(taille * 0.7, hauteur, taille * 0.7), roche))
	racine.add_child(Fabrique.piece("b", Vector3(taille * 0.2, hauteur + taille * 0.12, taille * 0.1), Vector3(taille * 0.5, taille * 0.3, taille * 0.35), sombre, Vector3(0, 20, 14)))
	racine.add_child(Fabrique.piece("b", Vector3(-taille * 0.55, taille * 0.35, taille * 0.3), Vector3(taille * 0.3, taille * 0.7, taille * 0.3), roche, Vector3(0, 30, -8)))
	add_child(racine)

func _ready() -> void:
	config = Donnees.dico("hub")
	var theme := {"sol": "#4a4458", "sol2": "#2a2634", "mur": "#3c3648", "accent": "#ffb070", "brouillard": "#2a1e44", "densite": 0.012, "ambiante": "#8a78b0", "energie_ambiante": 0.9, "soleil": "#e0d0ff", "energie_soleil": 1.0, "ciel": "#4a3476", "plafond": false}
	add_child(Fabrique.environnement(theme))
	var rayon := float(config.get("rayon", 15.0))
	var distance_ilot := rayon + 4.0
	var sol := Fabrique.materiau_roche(Color("#5a5468"), Color("#2c2836"), 0.14)
	var dessous := Fabrique.materiau_roche(Color("#2a2634"), Color("#121018"), 0.1)
	var bois := Fabrique.materiau(Color("#6a4a30"), 0.9)
	var metal := Fabrique.materiau(Color("#2c2a30"), 0.5, 0.0, 0.7)
	var orange := Fabrique.materiau(Color("#ff8a3a"), 0.4, 1.4)
	_ilot(Vector3.ZERO, RAYON_CENTRE, sol, dessous)
	for anneau: float in [5.8, 4.0, 2.2]:
		add_child(Fabrique.piece("c", Vector3(0, 0.06 - anneau * 0.006, 0), Vector3(anneau * 2.0, 0.06, anneau * 2.0), orange))
		add_child(Fabrique.piece("c", Vector3(0, 0.07 - anneau * 0.006, 0), Vector3(anneau * 2.0 - 0.5, 0.06, anneau * 2.0 - 0.5), sol))
	_ilot(CENTRE_DEPART, RAYON_DEPART, sol, dessous)
	var debut_dalles := RAYON_CENTRE - 0.6
	var fin_dalles := CENTRE_DEPART.z - RAYON_DEPART + 0.6
	var chemin_dalles := Fabrique.corps_statique(Vector3(0, -0.5, (debut_dalles + fin_dalles) * 0.5), Vector3(3.6, 1.0, fin_dalles - debut_dalles), dessous)
	add_child(chemin_dalles)
	var nombre_dalles := 4
	for i in nombre_dalles:
		var z := debut_dalles + (float(i) + 0.5) * (fin_dalles - debut_dalles) / float(nombre_dalles)
		add_child(Fabrique.piece("b", Vector3(0, 0.03, z), Vector3(3.2, 0.08, (fin_dalles - debut_dalles) / float(nombre_dalles) - 0.2), sol, Vector3(0, 4.0 if i % 2 == 0 else -4.0, 0)))
	var alea := RandomNumberGenerator.new()
	alea.seed = 5
	for entree in config["portails"]:
		var angle := deg_to_rad(float(entree["angle_deg"]))
		var couleur := Donnees.couleur(entree["couleur"])
		var direction := Vector3(cos(angle), 0, sin(angle))
		var centre_ilot := direction * distance_ilot
		_ilot(centre_ilot, RAYON_ILOT, sol, dessous)
		_pont(direction * (RAYON_CENTRE - 0.5), direction * (distance_ilot - RAYON_ILOT + 0.5), bois, metal)
		add_child(Fabrique.piece("c", centre_ilot + Vector3(0, 0.03, 0), Vector3(RAYON_ILOT * 1.5, 0.06, RAYON_ILOT * 1.5), Fabrique.materiau(couleur, 0.4, 1.2)))
		add_child(Fabrique.piece("c", centre_ilot + Vector3(0, 0.04, 0), Vector3(RAYON_ILOT * 1.5 - 0.4, 0.06, RAYON_ILOT * 1.5 - 0.4), sol))
		var p := direction * (distance_ilot + 1.4)
		var interactif := Interactif.new()
		interactif.genre = "portail"
		interactif.texte = "Entrer : %s %s" % [String(entree["nom"]), "★".repeat(int(Donnees.biome(String(entree["biome"])).get("etoiles", 1)))]
		interactif.portee = 1.0
		interactif.donnees = {"biome": String(entree["biome"])}
		interactif.position = p
		interactif.rotation.y = -angle + PI * 0.5
		interactif.add_child(Modeles.portail(couleur, 4.2))
		var nom := Fabrique.etiquette(String(entree["nom"]), couleur, 56)
		nom.position.y = 5.6
		interactif.add_child(nom)
		var biome := String(entree["biome"])
		interactif.active.connect(func(_j: Joueur) -> void: Flux.entrer_biome(biome))
		add_child(interactif)
		portails[biome] = interactif
		for cote in [-1.0, 1.0]:
			var d := Fabrique.decor("cristal", alea, {"accent": entree["couleur"], "mur": "#34303e"})
			d.position = centre_ilot + Vector3(-direction.z, 0, direction.x) * cote * (RAYON_ILOT - 0.9)
			d.scale = Vector3.ONE * 0.6
			add_child(d)
	grimoire = Interactif.new()
	grimoire.genre = "grimoire"
	grimoire.texte = "Consulter le Grimoire"
	grimoire.position = CENTRE_DEPART + Vector3(-3.4, 0, -0.6)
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
	etabli.position = CENTRE_DEPART + Vector3(3.4, 0, -0.6)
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
		portail_miroir.position = Vector3(0, 0, -(RAYON_CENTRE - 1.6))
		portail_miroir.add_child(Modeles.portail(Donnees.couleur(config["miroir"]["couleur"]), 5.0))
		var titre := Fabrique.etiquette(String(config["miroir"]["nom"]), Donnees.couleur(config["miroir"]["couleur"]), 60)
		titre.position.y = 6.6
		portail_miroir.add_child(titre)
		portail_miroir.active.connect(func(_j: Joueur) -> void: Flux.entrer_miroir())
		add_child(portail_miroir)
	var coeur := Node3D.new()
	coeur.name = "Coeur"
	coeur.position = Vector3(0, 11.0, 0)
	var cristal := Fabrique.materiau(Color("#ff8a3a"), 0.2, 5.0)
	coeur.add_child(Fabrique.piece("k", Vector3(0, 1.6, 0), Vector3(2.6, 3.2, 2.6), cristal))
	coeur.add_child(Fabrique.piece("k", Vector3(0, -1.6, 0), Vector3(2.6, 3.2, 2.6), cristal, Vector3(180, 0, 0)))
	add_child(coeur)
	var anneaux := Node3D.new()
	anneaux.name = "Anneaux"
	anneaux.position = coeur.position
	var pierre := Fabrique.materiau_roche(Color("#4a4458"), Color("#221f2c"), 0.3)
	for i in 3:
		var tore := MeshInstance3D.new()
		var forme_tore := TorusMesh.new()
		forme_tore.inner_radius = 3.2 + float(i) * 1.3
		forme_tore.outer_radius = forme_tore.inner_radius + 0.45
		forme_tore.rings = 24
		forme_tore.ring_segments = 6
		tore.mesh = forme_tore
		tore.material_override = pierre
		tore.rotation_degrees = Vector3(18.0 + float(i) * 24.0, float(i) * 50.0, 10.0 - float(i) * 16.0)
		anneaux.add_child(tore)
	add_child(anneaux)
	var lumiere := Fabrique.lueur(Color("#ffb070"), 40.0, 2.8, true)
	lumiere.position = Vector3(0, 8.0, 0)
	add_child(lumiere)
	var lanterne := Fabrique.piece("b", etabli.position + Vector3(1.5, 1.1, 0.6), Vector3(0.3, 0.45, 0.3), Fabrique.materiau(Color("#ffb03a"), 0.3, 1.2))
	add_child(lanterne)
	add_child(Fabrique.piece("b", etabli.position + Vector3(1.5, 0.45, 0.6), Vector3(0.14, 0.9, 0.14), metal))
	for i in 3:
		var bleu := Fabrique.decor("cristal", alea, {"accent": "#7fd6ff", "mur": "#34303e"})
		bleu.position = grimoire.position + Vector3(-1.3 + float(i) * 0.25, 0, -1.2 + float(i) * 1.2)
		bleu.scale = Vector3.ONE * 0.4
		add_child(bleu)
	for i in 12:
		var angle := alea.randf() * TAU
		var distance := alea.randf_range(rayon + 14.0, rayon + 30.0)
		var taille := alea.randf_range(1.5, 5.0)
		add_child(Fabrique.piece("s", Vector3(cos(angle) * distance, alea.randf_range(-8.0, 14.0), sin(angle) * distance), Vector3(taille, taille * 0.6, taille), dessous, Vector3(alea.randf() * 40.0, alea.randf() * 180.0, 0)))
	for i in 7:
		var angle := PI + (float(i) + 0.5) * PI / 7.0 + alea.randf_range(-0.15, 0.15)
		var distance := alea.randf_range(rayon + 26.0, rayon + 44.0)
		_ruine(Vector3(cos(angle) * distance, alea.randf_range(-6.0, 8.0), sin(angle) * distance), alea.randf_range(3.0, 6.0), alea, sol, dessous)
	var particules := Fabrique.ambiance_particules(Color("#ffc890"), Vector3(50, 14, 50), 110, 0.4, 0.04)
	particules.position.y = 5.0
	add_child(particules)
	joueur = Salle.creer_joueur(self, DEPART, 0.0)
	joueur.seuil_chute = -12.0

func _process(delta: float) -> void:
	var coeur := get_node_or_null("Coeur") as Node3D
	if coeur != null:
		coeur.rotate_y(delta * 0.6)
	var anneaux := get_node_or_null("Anneaux") as Node3D
	if anneaux != null:
		anneaux.rotate_y(-delta * 0.15)

func reprendre() -> void:
	joueur.ranimer()
	joueur.placer(DEPART, 0.0)
