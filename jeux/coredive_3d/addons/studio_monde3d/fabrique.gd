class_name Fabrique
extends RefCounted

const COUCHE_MONDE := 1
const COUCHE_JOUEUR := 2
const COUCHE_ENNEMI := 4

const SHADER_PORTAIL := """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add;
uniform vec4 couleur : source_color = vec4(0.4, 0.8, 1.0, 1.0);
uniform float intensite = 2.0;
void fragment() {
	vec2 p = UV - vec2(0.5);
	float r = length(p) * 2.0;
	float a = atan(p.y, p.x);
	float spirale = sin(a * 3.0 + r * 9.0 - TIME * 2.6) * 0.5 + 0.5;
	float anneau = smoothstep(1.0, 0.75, r) * smoothstep(0.0, 0.25, r);
	float coeur = smoothstep(0.55, 0.0, r);
	float v = anneau * (0.35 + 0.65 * spirale) + coeur * 0.6;
	ALBEDO = couleur.rgb * intensite * v;
	ALPHA = clamp(v, 0.0, 1.0) * smoothstep(1.0, 0.9, r);
}
"""

const SHADER_LAVE := """
shader_type spatial;
uniform vec4 chaud : source_color = vec4(1.0, 0.55, 0.1, 1.0);
uniform vec4 froid : source_color = vec4(0.25, 0.03, 0.02, 1.0);
uniform sampler2D bruit : repeat_enable;
void fragment() {
	vec2 uv = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz * 0.06;
	float a = texture(bruit, uv + vec2(TIME * 0.012, TIME * 0.007)).r;
	float b = texture(bruit, uv * 1.7 - vec2(TIME * 0.01, -TIME * 0.015)).r;
	float v = smoothstep(0.35, 0.75, a * 0.6 + b * 0.5);
	ALBEDO = mix(froid.rgb, chaud.rgb, v);
	EMISSION = mix(froid.rgb * 0.5, chaud.rgb * 3.5, v);
	ROUGHNESS = 0.6;
}
"""

const SHADER_ZONE := """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;
uniform vec4 couleur : source_color = vec4(1.0, 0.2, 0.1, 1.0);
uniform float progression = 0.0;
uniform float anneau = 0.0;
void fragment() {
	float r = length(UV - vec2(0.5)) * 2.0;
	float bord = smoothstep(1.0, 0.94, r) * smoothstep(0.86, 0.94, r);
	float rempli = step(r, progression) * 0.35;
	float pulsation = 0.75 + 0.25 * sin(TIME * 14.0);
	float v = bord * 1.4 + rempli * pulsation;
	if (anneau > 0.5) {
		v = smoothstep(1.0, 0.9, r) * smoothstep(0.55, 0.9, r) * 1.2;
	}
	ALBEDO = couleur.rgb * 2.2;
	ALPHA = clamp(v, 0.0, 1.0) * step(r, 1.0);
}
"""

const SHADER_SPECTRE := """
shader_type spatial;
render_mode blend_add, cull_back, depth_draw_opaque;
uniform vec4 couleur : source_color = vec4(0.6, 0.9, 1.0, 1.0);
uniform float force = 1.6;
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = couleur.rgb * 0.15;
	EMISSION = couleur.rgb * (0.25 + f * force);
	ALPHA = clamp(0.25 + f, 0.0, 1.0);
}
"""

static var _materiaux := {}
static var _bruits := {}
static var _shaders := {}

static func shader(code: String) -> Shader:
	if not _shaders.has(code):
		var s := Shader.new()
		s.code = code
		_shaders[code] = s
	return _shaders[code]

static func bruit(frequence: float, graine: int, normale: bool) -> NoiseTexture2D:
	var cle := "%f_%d_%s" % [frequence, graine, normale]
	if _bruits.has(cle):
		return _bruits[cle]
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = frequence
	n.seed = graine
	n.fractal_octaves = 4
	var t := NoiseTexture2D.new()
	t.width = 256
	t.height = 256
	t.seamless = true
	t.noise = n
	t.as_normal_map = normale
	t.bump_strength = 6.0
	_bruits[cle] = t
	return t

static func materiau(couleur: Color, rugosite: float = 0.85, emission: float = 0.0, metal: float = 0.0) -> StandardMaterial3D:
	var cle := "%s_%f_%f_%f" % [couleur.to_html(), rugosite, emission, metal]
	if _materiaux.has(cle):
		return _materiaux[cle]
	var m := StandardMaterial3D.new()
	m.albedo_color = couleur
	m.roughness = rugosite
	m.metallic = metal
	if emission > 0.0:
		m.emission_enabled = true
		m.emission = couleur
		m.emission_energy_multiplier = emission
	if couleur.a < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_materiaux[cle] = m
	return m

static func materiau_roche(couleur_a: Color, couleur_b: Color, echelle: float = 0.16, relief: float = 1.0) -> StandardMaterial3D:
	var cle := "roche_%s_%s_%f_%f" % [couleur_a.to_html(), couleur_b.to_html(), echelle, relief]
	if _materiaux.has(cle):
		return _materiaux[cle]
	var degrade := Gradient.new()
	degrade.set_color(0, couleur_b.darkened(0.35))
	degrade.set_color(1, couleur_a.lightened(0.12))
	degrade.add_point(0.5, couleur_a.lerp(couleur_b, 0.5))
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_CELLULAR
	n.frequency = 0.03
	n.fractal_octaves = 4
	n.seed = hash(cle)
	var albedo := NoiseTexture2D.new()
	albedo.width = 256
	albedo.height = 256
	albedo.seamless = true
	albedo.noise = n
	albedo.color_ramp = degrade
	var m := StandardMaterial3D.new()
	m.albedo_texture = albedo
	m.normal_enabled = true
	m.normal_texture = bruit(0.035, hash(cle) % 1000, true)
	m.normal_scale = relief
	m.roughness = 0.92
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * echelle
	_materiaux[cle] = m
	return m

static func materiau_shader(code: String, parametres: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader(code)
	for cle in parametres:
		m.set_shader_parameter(cle, parametres[cle])
	return m

static func maillage(forme: String) -> Mesh:
	match forme:
		"s":
			var s := SphereMesh.new()
			s.radius = 0.5
			s.height = 1.0
			s.radial_segments = 20
			s.rings = 10
			return s
		"c":
			var c := CylinderMesh.new()
			c.top_radius = 0.5
			c.bottom_radius = 0.5
			c.height = 1.0
			c.radial_segments = 16
			return c
		"k":
			var k := CylinderMesh.new()
			k.top_radius = 0.0
			k.bottom_radius = 0.5
			k.height = 1.0
			k.radial_segments = 12
			return k
		"p":
			var p := PrismMesh.new()
			p.size = Vector3.ONE
			return p
	var b := BoxMesh.new()
	b.size = Vector3.ONE
	return b

static func piece(forme: String, position: Vector3, taille: Vector3, mat: Material, rotation_deg: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = maillage(forme)
	instance.position = position
	instance.scale = taille
	instance.rotation_degrees = rotation_deg
	instance.material_override = mat
	return instance

static func creature(visuel: Array, spectral: bool = false, teinte: Color = Color.WHITE) -> Node3D:
	var racine := Node3D.new()
	for element in visuel:
		var e: Array = element
		var couleur := Color(String(e[3])) * teinte
		var emission := float(e[4])
		var mat: Material = materiau(couleur, 0.7, emission)
		if spectral and emission < 2.0:
			mat = materiau_shader(SHADER_SPECTRE, {"couleur": couleur})
		var p: Array = e[1]
		var t: Array = e[2]
		var rot := Vector3.ZERO
		if e.size() > 5:
			var r: Array = e[5]
			rot = Vector3(float(r[0]), float(r[1]), float(r[2]))
		racine.add_child(piece(String(e[0]), Vector3(float(p[0]), float(p[1]), float(p[2])), Vector3(float(t[0]), float(t[1]), float(t[2])), mat, rot))
	return racine

static func corps_statique(centre: Vector3, taille: Vector3, mat: Material) -> StaticBody3D:
	var corps := StaticBody3D.new()
	corps.position = centre
	corps.collision_layer = COUCHE_MONDE
	corps.collision_mask = 0
	var forme := CollisionShape3D.new()
	var boite := BoxShape3D.new()
	boite.size = taille
	forme.shape = boite
	corps.add_child(forme)
	if mat != null:
		var instance := MeshInstance3D.new()
		var m := BoxMesh.new()
		m.size = taille
		instance.mesh = m
		instance.material_override = mat
		corps.add_child(instance)
	return corps

static func lueur(couleur: Color, portee: float, energie: float, ombres: bool = false) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = couleur
	l.omni_range = portee
	l.light_energy = energie
	l.shadow_enabled = ombres
	l.omni_attenuation = 1.4
	return l

static func eclat(parent: Node, position: Vector3, couleur: Color, nombre: int = 16, vitesse: float = 5.0, duree: float = 0.6) -> void:
	if parent == null or not is_instance_valid(parent) or not parent.is_inside_tree():
		return
	if DisplayServer.get_name() == "headless":
		return
	var p := CPUParticles3D.new()
	p.emitting = false
	p.one_shot = true
	p.amount = nombre
	p.lifetime = duree
	p.explosiveness = 0.95
	p.direction = Vector3.UP
	p.spread = 180.0
	p.initial_velocity_min = vitesse * 0.4
	p.initial_velocity_max = vitesse
	p.gravity = Vector3(0, -9.0, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.2
	var m := SphereMesh.new()
	m.radius = 0.09
	m.height = 0.18
	m.radial_segments = 6
	m.rings = 3
	m.material = materiau(couleur, 0.5, 3.0)
	p.mesh = m
	parent.add_child(p)
	p.global_position = position
	p.emitting = true
	parent.get_tree().create_timer(duree + 0.4).timeout.connect(p.queue_free)

static func ambiance_particules(couleur: Color, zone: Vector3, nombre: int, vitesse: float = 0.3, taille: float = 0.05) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = nombre
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = zone * 0.5
	p.direction = Vector3.UP
	p.spread = 180.0
	p.gravity = Vector3(0, 0.05, 0)
	p.initial_velocity_min = vitesse * 0.3
	p.initial_velocity_max = vitesse
	var m := SphereMesh.new()
	m.radius = taille
	m.height = taille * 2.0
	m.radial_segments = 5
	m.rings = 3
	m.material = materiau(couleur, 0.5, 2.5)
	p.mesh = m
	return p

static func portail(couleur: Color, hauteur: float = 3.4, discret: bool = false) -> Node3D:
	var racine := Node3D.new()
	var pierre := materiau_roche(Color("#5a5560"), Color("#2a2830"), 0.4)
	var largeur := hauteur * 0.62
	racine.add_child(piece("b", Vector3(-largeur * 0.5, hauteur * 0.5, 0), Vector3(0.45, hauteur, 0.6), pierre))
	racine.add_child(piece("b", Vector3(largeur * 0.5, hauteur * 0.5, 0), Vector3(0.45, hauteur, 0.6), pierre))
	racine.add_child(piece("b", Vector3(0, hauteur + 0.15, 0), Vector3(largeur + 0.9, 0.5, 0.7), pierre))
	var disque := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(largeur * 1.5, hauteur * 1.15)
	disque.mesh = quad
	disque.position = Vector3(0, hauteur * 0.52, 0)
	disque.material_override = materiau_shader(SHADER_PORTAIL, {"couleur": couleur, "intensite": 0.5 if discret else 2.2})
	racine.add_child(disque)
	if not discret:
		var l := lueur(couleur, 9.0, 1.6)
		l.position = Vector3(0, hauteur * 0.5, 0.6)
		racine.add_child(l)
	return racine

static func etiquette(texte: String, couleur: Color = Color.WHITE, taille: int = 48) -> Label3D:
	var l := Label3D.new()
	l.text = texte
	l.font_size = taille
	l.pixel_size = 0.008
	l.modulate = couleur
	l.outline_size = 10
	l.outline_modulate = Color(0, 0, 0, 0.8)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	return l

static func gisement(forme: String, couleur: Color, alea: RandomNumberGenerator) -> Node3D:
	var racine := Node3D.new()
	var roche := materiau_roche(Color("#6a6a70"), Color("#3a3a40"), 0.5)
	match forme:
		"souche":
			var ecorce := materiau_roche(couleur, couleur.darkened(0.5), 0.9)
			racine.add_child(piece("c", Vector3(0, 0.45, 0), Vector3(0.9, 0.9, 0.9), ecorce))
			racine.add_child(piece("c", Vector3(0, 0.91, 0), Vector3(0.8, 0.04, 0.8), materiau(couleur.lightened(0.4), 0.9)))
			racine.add_child(piece("c", Vector3(0.5, 0.2, 0.2), Vector3(0.3, 0.9, 0.3), ecorce, Vector3(0, 0, 70)))
		"cristal":
			var mat := materiau(couleur, 0.15, 2.2, 0.3)
			for i in 5:
				var h := alea.randf_range(0.7, 1.7)
				var angle := TAU * float(i) / 5.0
				racine.add_child(piece("p", Vector3(cos(angle) * 0.35, h * 0.45, sin(angle) * 0.35), Vector3(0.4, h, 0.4), mat, Vector3(alea.randf_range(-22, 22), alea.randf_range(0, 180), alea.randf_range(-22, 22))))
			var l := lueur(couleur, 5.0, 0.9)
			l.position.y = 1.0
			racine.add_child(l)
		"filon":
			racine.add_child(piece("s", Vector3(0, 0.45, 0), Vector3(1.5, 1.1, 1.3), roche))
			var veine := materiau(couleur, 0.35, 0.9, 0.8)
			for i in 6:
				var d := Vector3(alea.randf_range(-1, 1), alea.randf_range(0.1, 1), alea.randf_range(-1, 1)).normalized()
				racine.add_child(piece("b", Vector3(d.x * 0.62, 0.45 + d.y * 0.42, d.z * 0.55), Vector3.ONE * alea.randf_range(0.2, 0.36), veine, Vector3(alea.randf() * 90, alea.randf() * 90, 0)))
		_:
			var mat := materiau_roche(couleur, couleur.darkened(0.4), 0.6)
			racine.add_child(piece("s", Vector3(0, 0.4, 0), Vector3(1.4, 1.0, 1.2), mat))
			racine.add_child(piece("s", Vector3(0.45, 0.25, 0.3), Vector3(0.8, 0.6, 0.7), mat))
	return racine

static func decor(genre: String, alea: RandomNumberGenerator, theme: Dictionary) -> Node3D:
	var racine := Node3D.new()
	var accent := Color(String(theme.get("accent", "#ffffff")))
	match genre:
		"champignon":
			var h := alea.randf_range(0.5, 2.2)
			racine.add_child(piece("c", Vector3(0, h * 0.5, 0), Vector3(h * 0.16, h, h * 0.16), materiau(Color("#d9d2b8"), 0.8)))
			racine.add_child(piece("s", Vector3(0, h, 0), Vector3(h * 0.9, h * 0.45, h * 0.9), materiau(accent.lerp(Color("#3ad6c0"), alea.randf()), 0.5, 1.2)))
			if h > 1.4:
				var l := lueur(accent, 5.0, 0.6)
				l.position.y = h * 0.8
				racine.add_child(l)
		"racine":
			var ecorce := materiau_roche(Color("#5a4028"), Color("#2e2114"), 0.9)
			var segments := alea.randi_range(3, 5)
			var p := Vector3.ZERO
			var direction := Vector3(alea.randf_range(-1, 1), 0.9, alea.randf_range(-1, 1)).normalized()
			for i in segments:
				var longueur := alea.randf_range(1.2, 2.2)
				var suivant := p + direction * longueur
				var segment := piece("c", (p + suivant) * 0.5, Vector3(0.5 - 0.08 * float(i), longueur * 1.1, 0.5 - 0.08 * float(i)), ecorce)
				segment.basis = Basis(Quaternion(Vector3.UP, (suivant - p).normalized())).scaled_local(Vector3(0.5 - 0.08 * float(i), longueur * 1.1, 0.5 - 0.08 * float(i)))
				racine.add_child(segment)
				p = suivant
				direction = (direction + Vector3(alea.randf_range(-0.7, 0.7), -0.35, alea.randf_range(-0.7, 0.7))).normalized()
		"fougere":
			var vert := materiau(Color("#3f8a3a").lerp(accent, 0.25), 0.8)
			for i in 6:
				var angle := TAU * float(i) / 6.0 + alea.randf() * 0.4
				racine.add_child(piece("b", Vector3(cos(angle) * 0.35, 0.3, sin(angle) * 0.35), Vector3(0.9, 0.04, 0.22), vert, Vector3(0, -rad_to_deg(angle), 32)))
		"rocher":
			var mat := materiau_roche(Color(String(theme.get("mur", "#555555"))).lightened(0.1), Color(String(theme.get("mur", "#555555"))).darkened(0.3), 0.35)
			for i in alea.randi_range(1, 3):
				var t := alea.randf_range(0.5, 1.6)
				racine.add_child(piece("s", Vector3(alea.randf_range(-0.6, 0.6), t * 0.3, alea.randf_range(-0.6, 0.6)), Vector3(t * 1.3, t * 0.8, t), mat, Vector3(alea.randf() * 30, alea.randf() * 180, 0)))
		"lueur":
			racine.add_child(piece("s", Vector3(0, 1.6, 0), Vector3.ONE * 0.16, materiau(accent, 0.3, 5.0)))
			var l := lueur(accent, 7.0, 0.8)
			l.position.y = 1.6
			racine.add_child(l)
		"etai":
			var bois := materiau_roche(Color("#6b4a2a"), Color("#3a2614"), 1.1)
			racine.add_child(piece("b", Vector3(-1.6, 2.0, 0), Vector3(0.35, 4.0, 0.35), bois))
			racine.add_child(piece("b", Vector3(1.6, 2.0, 0), Vector3(0.35, 4.0, 0.35), bois))
			racine.add_child(piece("b", Vector3(0, 4.1, 0), Vector3(4.0, 0.4, 0.4), bois))
		"rail":
			var fer := materiau(Color("#5a5a62"), 0.5, 0.0, 0.8)
			var bois := materiau(Color("#4a3320"), 0.9)
			for cote: float in [-0.45, 0.45]:
				racine.add_child(piece("b", Vector3(0, 0.08, cote), Vector3(6.0, 0.1, 0.1), fer))
			for i in 7:
				racine.add_child(piece("b", Vector3(-2.7 + float(i) * 0.9, 0.03, 0), Vector3(0.25, 0.06, 1.3), bois))
		"lanterne":
			racine.add_child(piece("b", Vector3(0, 1.2, 0), Vector3(0.12, 2.4, 0.12), materiau(Color("#3a2a1a"), 0.9)))
			racine.add_child(piece("b", Vector3(0, 2.5, 0), Vector3(0.36, 0.44, 0.36), materiau(Color("#ffb84a"), 0.4, 4.0)))
			var l := lueur(Color("#ffb84a"), 11.0, 1.8, true)
			l.position.y = 2.5
			racine.add_child(l)
		"caisse":
			var bois := materiau_roche(Color("#7a5a34"), Color("#4a3218"), 1.2)
			for i in alea.randi_range(1, 3):
				var t := alea.randf_range(0.7, 1.1)
				racine.add_child(piece("b", Vector3(alea.randf_range(-0.8, 0.8), t * 0.5 + float(i) * 0.02, alea.randf_range(-0.8, 0.8)), Vector3.ONE * t, bois, Vector3(0, alea.randf() * 90, 0)))
		"cristal":
			var mat := materiau(accent, 0.12, 1.8, 0.2)
			for i in alea.randi_range(2, 4):
				var h := alea.randf_range(0.8, 2.6)
				racine.add_child(piece("p", Vector3(alea.randf_range(-0.5, 0.5), h * 0.45, alea.randf_range(-0.5, 0.5)), Vector3(h * 0.3, h, h * 0.3), mat, Vector3(alea.randf_range(-20, 20), alea.randf() * 180, alea.randf_range(-20, 20))))
		"ruine":
			var marbre := materiau_roche(Color("#d8dce6"), Color("#9aa2b4"), 0.5)
			var h := alea.randf_range(1.5, 4.5)
			racine.add_child(piece("c", Vector3(0, h * 0.5, 0), Vector3(0.9, h, 0.9), marbre))
			racine.add_child(piece("b", Vector3(0, 0.15, 0), Vector3(1.4, 0.3, 1.4), marbre))
			if alea.randf() < 0.5:
				racine.add_child(piece("b", Vector3(0, h + 0.15, 0), Vector3(1.3, 0.3, 1.3), marbre))
		"herbe_claire":
			var vert := materiau(Color("#9ad67a"), 0.8)
			for i in 7:
				racine.add_child(piece("k", Vector3(alea.randf_range(-0.5, 0.5), 0.3, alea.randf_range(-0.5, 0.5)), Vector3(0.12, 0.6, 0.12), vert, Vector3(alea.randf_range(-12, 12), 0, alea.randf_range(-12, 12))))
		"obsidienne":
			var noir := materiau(Color("#15101a"), 0.15, 0.0, 0.6)
			for i in alea.randi_range(2, 4):
				var h := alea.randf_range(1.0, 3.6)
				racine.add_child(piece("p", Vector3(alea.randf_range(-0.6, 0.6), h * 0.45, alea.randf_range(-0.6, 0.6)), Vector3(h * 0.4, h, h * 0.4), noir, Vector3(alea.randf_range(-25, 25), alea.randf() * 180, alea.randf_range(-25, 25))))
		"braise":
			racine.add_child(piece("s", Vector3(0, 0.12, 0), Vector3(1.4, 0.25, 1.4), materiau(Color("#ff5a1a"), 0.5, 3.0)))
			var l := lueur(Color("#ff5a1a"), 7.0, 1.2)
			l.position.y = 0.8
			racine.add_child(l)
		"monolithe":
			var pierre := materiau_roche(Color("#3a2a2e"), Color("#1a1014"), 0.3)
			var h := alea.randf_range(4.0, 9.0)
			racine.add_child(piece("b", Vector3(0, h * 0.5, 0), Vector3(1.6, h, 1.2), pierre, Vector3(alea.randf_range(-4, 4), alea.randf() * 90, alea.randf_range(-4, 4))))
			racine.add_child(piece("b", Vector3(0, h * 0.6, 0), Vector3(1.7, 0.12, 1.3), materiau(accent, 0.4, 4.0), Vector3(0, 0, 0)))
		"fissure":
			racine.add_child(piece("b", Vector3(0, 0.02, 0), Vector3(alea.randf_range(2.0, 5.0), 0.03, 0.22), materiau(accent, 0.4, 4.5), Vector3(0, alea.randf() * 180, 0)))
		"nuage":
			var blanc := materiau(Color(1, 1, 1, 0.55), 1.0, 0.25)
			for i in 4:
				var t := alea.randf_range(2.0, 4.5)
				racine.add_child(piece("s", Vector3(alea.randf_range(-3, 3), alea.randf_range(-0.5, 0.5), alea.randf_range(-2, 2)), Vector3(t * 1.6, t * 0.6, t), blanc))
	return racine

static func environnement(theme: Dictionary) -> Node3D:
	var racine := Node3D.new()
	var env := Environment.new()
	var ciel_couleur := Color(String(theme.get("ciel", "#101014")))
	if bool(theme.get("plafond", true)):
		env.background_mode = Environment.BG_COLOR
		env.background_color = ciel_couleur
	else:
		var ciel := Sky.new()
		var procedural := ProceduralSkyMaterial.new()
		procedural.sky_top_color = ciel_couleur.darkened(0.25)
		procedural.sky_horizon_color = ciel_couleur.lightened(0.45)
		procedural.ground_bottom_color = ciel_couleur.lightened(0.2)
		procedural.ground_horizon_color = ciel_couleur.lightened(0.45)
		procedural.sun_angle_max = 30.0
		ciel.sky_material = procedural
		env.background_mode = Environment.BG_SKY
		env.sky = ciel
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(String(theme.get("ambiante", "#808080")))
	env.ambient_light_energy = float(theme.get("energie_ambiante", 0.5))
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.05
	env.glow_enabled = true
	env.glow_intensity = 0.9
	env.glow_bloom = 0.12
	env.glow_hdr_threshold = 1.0
	env.fog_enabled = true
	env.fog_light_color = Color(String(theme.get("brouillard", "#202020")))
	env.fog_density = float(theme.get("densite", 0.02))
	env.fog_sky_affect = 0.4
	env.ssao_enabled = true
	env.ssao_intensity = 2.2
	env.ssil_enabled = false
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.08
	env.adjustment_saturation = 1.12
	if float(theme.get("volumetrique", 0.0)) > 0.0:
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = float(theme["volumetrique"])
		env.volumetric_fog_albedo = Color(String(theme.get("brouillard", "#202020"))).lightened(0.3)
	var monde := WorldEnvironment.new()
	monde.environment = env
	racine.add_child(monde)
	var energie := float(theme.get("energie_soleil", 1.0))
	if energie > 0.0:
		var soleil := DirectionalLight3D.new()
		soleil.light_color = Color(String(theme.get("soleil", "#ffffff")))
		soleil.light_energy = energie
		soleil.rotation_degrees = Vector3(-52, -38, 0)
		soleil.shadow_enabled = true
		soleil.directional_shadow_max_distance = 90.0
		soleil.light_volumetric_fog_energy = 2.0
		racine.add_child(soleil)
	var appoint_energie := float(theme.get("energie_appoint", 0.3))
	if appoint_energie > 0.0:
		var appoint := DirectionalLight3D.new()
		appoint.light_color = Color(String(theme.get("ambiante", "#808080"))).lightened(0.3)
		appoint.light_energy = appoint_energie
		appoint.rotation_degrees = Vector3(-28, 140, 0)
		appoint.shadow_enabled = false
		racine.add_child(appoint)
	return racine

static func teinter(noeud: Node, teinte: Color, spectral: bool) -> void:
	for enfant in noeud.find_children("*", "MeshInstance3D", true, false):
		var instance := enfant as MeshInstance3D
		if spectral:
			instance.material_override = materiau_shader(SHADER_SPECTRE, {"couleur": teinte, "force": 2.2})
			continue
		for i in instance.get_surface_override_material_count():
			var source := instance.get_active_material(i)
			if source is BaseMaterial3D:
				var copie := (source as BaseMaterial3D).duplicate() as BaseMaterial3D
				copie.albedo_color = (source as BaseMaterial3D).albedo_color * teinte.lightened(0.25)
				copie.emission_enabled = true
				copie.emission = teinte
				copie.emission_energy_multiplier = 0.25
				instance.set_surface_override_material(i, copie)
