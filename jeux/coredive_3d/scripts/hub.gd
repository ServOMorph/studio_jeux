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

const SHADER_HUB := """
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec4 teinte : source_color;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	if (r > 1.0) discard;
	float vague = sin(atan(p.y, p.x + 0.0001) * 3.0 + r * 9.0 - TIME * 2.0);
	float bord = smoothstep(0.74, 0.92, r);
	ALBEDO = teinte.rgb * (0.54 + 0.24 * vague + 0.38 * bord);
}
"""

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
		var maillon := TorusMesh.new()
		maillon.inner_radius = 0.12
		maillon.outer_radius = 0.19
		maillon.rings = 8
		maillon.ring_segments = 4
		var nombre := ceili(longueur / 0.44)
		for i in nombre + 1:
			var t := float(i) / nombre
			var lien := MeshInstance3D.new()
			lien.mesh = maillon
			lien.material_override = metal
			lien.position = Vector3(x, 1.18 - 2.2 * t * (1.0 - t), longueur * (t - 0.5))
			lien.scale.z = 1.65
			lien.rotation.z = PI * 0.5 if i % 2 == 0 else 0.0
			pont.add_child(lien)
		var poteaux := 1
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

func _pavage(centre: Vector3, rayon: float) -> void:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_normal(Vector3.UP)
	var rangs := roundi(rayon)
	for rang in rangs:
		var interieur := rayon * rang / rangs + 0.025
		var exterieur := rayon * (rang + 1) / rangs - 0.025
		var nombre := 8 * (rang + 1)
		for i in nombre:
			var angle := TAU * (i + 0.5 * (rang % 2)) / nombre
			var marge := 0.024 / exterieur
			var a := Vector3.RIGHT.rotated(Vector3.UP, angle + marge)
			var b := Vector3.RIGHT.rotated(Vector3.UP, angle + TAU / nombre - marge)
			surface.set_color(Color("#51495b").darkened(0.028 * ((i * 7 + rang) % 5)))
			for sommet: Vector3 in [a * interieur, b * exterieur, a * exterieur, a * interieur, b * interieur, b * exterieur]:
				surface.add_vertex(sommet)
	var pierre := StandardMaterial3D.new()
	pierre.vertex_color_use_as_albedo = true
	pierre.vertex_color_is_srgb = true
	pierre.albedo_color = Color("#a19ba6")
	pierre.roughness = 0.95
	surface.set_material(pierre)
	var pavage := MeshInstance3D.new()
	pavage.mesh = surface.commit()
	pavage.position = centre + Vector3.UP * 0.025
	add_child(pavage)

func _lierre(parent: Node3D, origine: Vector3) -> void:
	for i in 5:
		var mousse := Fabrique.materiau(Color("#496636") if i % 2 else Color("#344f32"))
		var pos := origine + Vector3((i - 2) * 0.21, -0.07, 0.08 * (i % 2))
		parent.add_child(Fabrique.piece("s", pos, Vector3(0.52, 0.21 + 0.1 * (i % 2), 0.69), mousse))

func _arbre(base: Vector3) -> void:
	var bois := Fabrique.materiau(Color("#503132"))
	add_child(Fabrique.piece("c", base + Vector3.UP, Vector3(0.36, 2.1, 0.36), bois))
	for i in 3:
		var x := float(i - 1)
		add_child(Fabrique.piece("c", base + Vector3(x * 0.39, 1.65, 0), Vector3(0.19, 1.36, 0.19), bois, Vector3(0, 0, -x * 42)))
		var feuillage := Fabrique.materiau(Color("#577b35") if i == 1 else Color("#355531"))
		var couronne := Fabrique.piece("s", base + Vector3(x * 0.84, 2.65 - absf(x) * 0.44, 0), Vector3(2.1, 1.48, 1.9), feuillage)
		(couronne.mesh as SphereMesh).radial_segments = 7
		(couronne.mesh as SphereMesh).rings = 3
		add_child(couronne)

func _portail(couleur: Color, hauteur: float) -> Node3D:
	var arche := Modeles.portail(couleur, hauteur, true)
	for enfant in arche.get_children():
		if enfant is MeshInstance3D and enfant.mesh is QuadMesh:
			enfant.material_override = Fabrique.materiau_shader(SHADER_HUB, {"teinte": couleur})
	for cote: float in [-1, 1]:
		_lierre(arche, Vector3(cote * hauteur * 0.32, hauteur * 0.84, 0.04))
	return arche

func _adoucir(modele: Node3D) -> Node3D:
	for objet: MeshInstance3D in modele.find_children("*", "MeshInstance3D", true, false):
		var mat := objet.material_override as StandardMaterial3D
		if mat != null and mat.emission_enabled:
			objet.material_override = Fabrique.materiau(mat.albedo_color.darkened(0.12), 0.55, 0.32)
	for lampe: OmniLight3D in modele.find_children("*", "OmniLight3D", true, false):
		lampe.light_energy *= 0.28
	return modele

func _livre(pierre: Material) -> void:
	for y: float in [0.14, 1.16]:
		grimoire.add_child(Fabrique.piece("b", Vector3(0, y, 0), Vector3(1.56, 0.22, 1.18), pierre))
	var livre := Node3D.new()
	livre.position.y = 1.53
	livre.rotation_degrees = Vector3(25, 20, 0)
	grimoire.add_child(livre)
	var cuir := Fabrique.materiau(Color("#42204f"))
	var pages := Fabrique.materiau(Color("#b277ed"), 0.8, 0.23)
	var ornement := Fabrique.materiau(Color("#ffcd84"), 0.6, 0.28)
	for cote: float in [-1, 1]:
		var page := Node3D.new()
		page.rotation.z = cote * 0.2
		livre.add_child(page)
		page.add_child(Fabrique.piece("b", Vector3(cote * 0.4, 0, 0), Vector3(0.8, 0.08, 1.04), cuir))
		page.add_child(Fabrique.piece("b", Vector3(cote * 0.38, 0.08, 0), Vector3(0.72, 0.1, 0.94), pages))
		page.add_child(Fabrique.piece("b", Vector3(cote * 0.38, 0.14, -0.1), Vector3(0.28, 0.02, 0.28), ornement, Vector3(0, 45, 0)))
		page.add_child(Fabrique.piece("b", Vector3(cote * 0.38, 0.14, 0.26), Vector3(0.46, 0.02, 0.04), ornement))

func _vestiges(pierre: Material) -> void:
	for cote: float in [-1, 1]:
		var base := Vector3(cote * 4.25, 0, 12.35)
		var blocs := 4 if cote < 0 else 3
		for i in blocs:
			add_child(Fabrique.piece("b", base + Vector3.UP * (0.36 + i * 0.74), Vector3(0.96, 0.72, 1.05), pierre, Vector3(0, i * 4, 0)))
		var haut := base + Vector3.UP * (blocs * 0.74)
		for i in 2:
			add_child(Fabrique.piece("b", haut + Vector3(-cote * (0.12 + i * 0.53), 0.32 + i * 0.48, 0), Vector3(0.98, 0.7, 1.02), pierre, Vector3(0, 0, cote * (20 + i * 28))))
		_lierre(self, haut + Vector3(-cote * 0.62, 1.06, 0))

func _ready() -> void:
	config = Donnees.dico("hub")
	var theme := {"sol": "#4a4458", "sol2": "#2a2634", "mur": "#3c3648", "accent": "#ffb070", "brouillard": "#2a1e44", "densite": 0.012, "ambiante": "#8a78b0", "energie_ambiante": 0.9, "soleil": "#e0d0ff", "energie_soleil": 1.0, "ciel": "#4a3476", "plafond": false}
	add_child(Fabrique.environnement(theme))
	var rayon := float(config.get("rayon", 15.0))
	var distance_ilot := rayon + 4.0
	var sol := Fabrique.materiau(Color("#211a2b"))
	var dessous := Fabrique.materiau_roche(Color("#2a2634"), Color("#121018"), 0.1)
	var bois := Fabrique.materiau(Color("#6a4a30"), 0.9)
	var metal := Fabrique.materiau(Color("#2c2a30"), 0.5, 0.0, 0.7)
	var orange := Fabrique.materiau(Color("#fa7021"), 0.6, 0.8)
	_ilot(Vector3.ZERO, RAYON_CENTRE, sol, dessous)
	_pavage(Vector3.ZERO, RAYON_CENTRE)
	var cercle := TorusMesh.new()
	cercle.inner_radius = 4.65
	cercle.outer_radius = 4.98
	cercle.rings = 48
	var sceau := MeshInstance3D.new()
	sceau.mesh = cercle
	sceau.scale.y = 0.22
	sceau.position.y = 0.03
	sceau.material_override = orange
	add_child(sceau)
	_ilot(CENTRE_DEPART, RAYON_DEPART, sol, dessous)
	_pavage(CENTRE_DEPART, RAYON_DEPART)
	_vestiges(Fabrique.materiau(Color("#75647c")))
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
		_arbre(centre_ilot + direction * 2.25 + Vector3(-direction.z, 0, direction.x) * 2.6)
		for bord: float in [-1, 1]:
			_lierre(self, centre_ilot + Vector3(bord * 2.8, 0.08, 3.13))
		_pont(direction * (RAYON_CENTRE - 0.5), direction * (distance_ilot - RAYON_ILOT + 0.5), bois, metal)
		add_child(Fabrique.piece("c", centre_ilot + Vector3(0, 0.03, 0), Vector3(RAYON_ILOT * 1.5, 0.06, RAYON_ILOT * 1.5), Fabrique.materiau(couleur, 0.6, 0.24)))
		add_child(Fabrique.piece("c", centre_ilot + Vector3(0, 0.04, 0), Vector3(RAYON_ILOT * 1.5 - 0.4, 0.06, RAYON_ILOT * 1.5 - 0.4), sol))
		var p := direction * (distance_ilot + 1.4)
		var interactif := Interactif.new()
		interactif.genre = "portail"
		interactif.texte = "Entrer : %s %s" % [String(entree["nom"]), "★".repeat(int(Donnees.biome(String(entree["biome"])).get("etoiles", 1)))]
		interactif.portee = 1.0
		interactif.donnees = {"biome": String(entree["biome"])}
		interactif.position = p
		interactif.rotation.y = -angle + PI * 0.5
		interactif.add_child(_portail(couleur, 4.2))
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
			add_child(_adoucir(d))
	grimoire = Interactif.new()
	grimoire.genre = "grimoire"
	grimoire.texte = "Consulter le Grimoire"
	grimoire.position = CENTRE_DEPART + Vector3(-3.4, 0, -0.6)
	grimoire.add_child(Fabrique.piece("b", Vector3(0, 0.6, 0), Vector3(1.1, 1.2, 1.1), Fabrique.materiau_roche(Color("#5a5468"), Color("#2a2634"), 0.5)))
	_livre(sol)
	var lueur_grimoire := Fabrique.lueur(Color("#b88cff"), 4.0, 0.38)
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
	etabli.add_child(_adoucir(Niveau.modele_etabli(int(config.get("etabli_niveau", 1)))))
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
		portail_miroir.add_child(_portail(Color("#76beff"), 5.0))
		var titre := Fabrique.etiquette(String(config["miroir"]["nom"]), Donnees.couleur(config["miroir"]["couleur"]), 60)
		titre.position.y = 5.95
		portail_miroir.add_child(titre)
		portail_miroir.active.connect(func(_j: Joueur) -> void: Flux.entrer_miroir())
		add_child(portail_miroir)
	var coeur := Node3D.new()
	coeur.name = "Coeur"
	coeur.position = Vector3(0, 9.95, -15)
	var facettes := SurfaceTool.new()
	facettes.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 7:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 7.0) * 1.95
		var b := a.rotated(Vector3.UP, TAU / 7.0)
		for sommet: Vector3 in [a, Vector3.UP * 1.8, b, b, Vector3.DOWN * 2.55, a]:
			facettes.set_smooth_group(-1)
			facettes.add_vertex(sommet)
	facettes.generate_normals()
	var cristal := MeshInstance3D.new()
	cristal.mesh = facettes.commit()
	cristal.material_override = Fabrique.materiau(Color("#ff670e"), 0.65, 0.56)
	coeur.add_child(cristal)
	add_child(coeur)
	var anneaux := Node3D.new()
	anneaux.name = "Anneaux"
	anneaux.position = coeur.position
	var pierre := Fabrique.materiau(Color("#9c8491"), 0.96, 0.16)
	for i in 2:
		var tore := MeshInstance3D.new()
		var forme_tore := TorusMesh.new()
		forme_tore.inner_radius = 2.65 + float(i) * 1.05
		forme_tore.outer_radius = forme_tore.inner_radius + 0.45
		forme_tore.rings = 24
		forme_tore.ring_segments = 6
		tore.position.y = 0.46
		tore.mesh = forme_tore
		tore.material_override = pierre
		tore.rotation_degrees = Vector3(-9.0, 0, -4.0 + i * 8.0)
		anneaux.add_child(tore)
	add_child(anneaux)
	var lumiere := Fabrique.lueur(Color("#ffb070"), 10.0, 0.75)
	lumiere.position = coeur.position + Vector3.DOWN * 2.6
	add_child(lumiere)
	var lanterne := Fabrique.piece("b", etabli.position + Vector3(1.5, 1.1, 0.6), Vector3(0.3, 0.45, 0.3), Fabrique.materiau(Color("#ff951c"), 0.65, 0.32))
	add_child(lanterne)
	for y: float in [-0.25, 0.25]:
		add_child(Fabrique.piece("b", lanterne.position + Vector3.UP * y, Vector3(0.42, 0.07, 0.42), metal))
	add_child(Fabrique.piece("b", etabli.position + Vector3(1.5, 0.45, 0.6), Vector3(0.14, 0.9, 0.14), metal))
	for i in 3:
		var bleu := Fabrique.decor("cristal", alea, {"accent": "#7fd6ff", "mur": "#34303e"})
		bleu.position = grimoire.position + Vector3(-1.3 + float(i) * 0.25, 0, -1.2 + float(i) * 1.2)
		bleu.scale = Vector3.ONE * 0.4
		add_child(_adoucir(bleu))
	for i in 12:
		var angle := alea.randf() * TAU
		var distance := alea.randf_range(rayon + 14.0, rayon + 30.0)
		var taille := alea.randf_range(1.5, 5.0)
		add_child(Fabrique.piece("s", Vector3(cos(angle) * distance, alea.randf_range(-8.0, 14.0), sin(angle) * distance), Vector3(taille, taille * 0.6, taille), dessous, Vector3(alea.randf() * 40.0, alea.randf() * 180.0, 0)))
	for i in 7:
		var angle := PI + (float(i) + 0.5) * PI / 7.0 + alea.randf_range(-0.15, 0.15)
		var distance := alea.randf_range(rayon + 26.0, rayon + 44.0)
		_ruine(Vector3(cos(angle) * distance, alea.randf_range(-6.0, 8.0), sin(angle) * distance), alea.randf_range(3.0, 6.0), alea, sol, dessous)
	for cote: float in [-1, 1]:
		var base := Vector3(24 * cote, 4, -35)
		_ruine(base, 5.0, alea, pierre, dessous)
		for sens: float in [-1, 1]:
			add_child(Fabrique.piece("b", base + Vector3(sens * 2.4, 2.5, 2.3), Vector3(1.3, 5, 1.5), pierre))
			add_child(Fabrique.piece("b", base + Vector3(sens * 1.48, 5.6, 2.3), Vector3(3.1, 1.25, 1.5), pierre, Vector3(0, 0, -sens * 29)))
	var brume := Fabrique.materiau(Color("#bb91cd"), 1.0, 0.26)
	for i in 24:
		var angle := TAU * i / 24.0
		var banc := Vector3(cos(angle), 0, sin(angle)) * alea.randf_range(42.0, 68.0)
		banc.y = alea.randf_range(-15.0, -8.0) if i % 2 == 0 else alea.randf_range(5.0, 12.0)
		for j in 4:
			var taille := alea.randf_range(6.0, 12.0)
			var pos := banc + Vector3(-sin(angle), 0, cos(angle)) * (j - 1.5) * 5.0
			var nuage := Fabrique.piece("s", pos, Vector3(taille, taille * 0.52, taille), brume)
			nuage.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(nuage)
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
