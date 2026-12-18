class_name Niveau
extends Node3D

var biome_id := "biome1"
var graine := 0
var config := {}
var theme := {}
var graphe := {}
var salle_id := 0
var plan := {}
var joueur: Joueur
var noeud_salle: Node3D
var contenu: Node3D
var boss: Boss
var portes := {}
var portail_retour: Interactif
var etabli: Interactif
var _porte_arrivee := ""
var _portes_armees := false
var _verrou := false
var _changement := false

func _ready() -> void:
	config = Donnees.biome(biome_id)
	theme = config.get("theme", {})
	graphe = Generateur.generer(biome_id, graine, Flux.run.boss_vaincu(String(config["boss"])))
	add_child(Fabrique.environnement(theme))
	joueur = Salle.creer_joueur(self, Vector3(0, 0.5, 0))
	charger_salle(int(graphe["depart"]), "")

func salle() -> Dictionary:
	return graphe["salles"][salle_id]

func charger_salle(id: int, slot_arrivee: String) -> void:
	if noeud_salle != null:
		noeud_salle.queue_free()
		noeud_salle = null
	for z in get_children():
		if z is ZoneDanger or z is Projectile:
			z.queue_free()
	salle_id = id
	boss = null
	portail_retour = null
	etabli = null
	_verrou = false
	var s := salle()
	var slots: Array = (s["portes"] as Dictionary).keys()
	plan = Gabarits.construire(String(s["gabarit"]), int(s["graine"]), slots, bool(config.get("vide", false)), bool(config.get("lave", false)))
	noeud_salle = Salle.construire(plan, theme, int(s["graine"]), {"toit": bool(config.get("sombre", false))})
	add_child(noeud_salle)
	contenu = Node3D.new()
	contenu.name = "Contenu"
	noeud_salle.add_child(contenu)
	joueur.seuil_chute = -14.0
	if not (plan["fosses"] as Array).is_empty():
		joueur.seuil_chute = -4.6
	_placer_portes(s)
	_placer_gisements(s)
	_placer_ennemis(s, slot_arrivee)
	_placer_special(s)
	_porte_arrivee = slot_arrivee
	_portes_armees = false
	var arrivee: Vector3 = plan["centre"]
	var yaw := 0.0
	if slot_arrivee != "" and portes.has(slot_arrivee):
		arrivee = portes[slot_arrivee]
		var vers_centre := (plan["centre"] as Vector3) - arrivee
		vers_centre.y = 0.0
		if vers_centre.length() > 0.5:
			arrivee += vers_centre.normalized() * 1.6
			yaw = atan2(-vers_centre.x, -vers_centre.z)
	elif String(s["type"]) == "depart":
		arrivee = Vector3(-6.0, 0, 3.5) if not bool(plan["vide"]) else Vector3(1.0, 0, 1.0)
	joueur.placer(arrivee + Vector3(0, 0.25, 0), yaw)
	for c in get_tree().get_nodes_in_group("controle"):
		(c as Controle).yaw = yaw
	var premiere := not bool(s["visitee"])
	s["visitee"] = true
	if premiere and String(s["type"]) == "secrete":
		Flux.run.salles_secretes += 1
		Flux.message("Salle secrète découverte")
		Son.jouer("decouverte_recette")
	Flux.emettre("salle", {"id": id, "type": s["type"], "gabarit": s["gabarit"], "premiere": premiere})

func _placer_portes(s: Dictionary) -> void:
	portes.clear()
	var direction := String(graphe["direction"])
	var accent := Color(String(theme.get("accent", "#ffffff")))
	for slot in plan["portes"]:
		var p: Vector3 = plan["portes"][slot]
		portes[slot] = p
		var lien: Dictionary = s["portes"][slot]
		var cible: Dictionary = graphe["salles"][int(lien["vers"])]
		var couleur := Color("#9aa0b0")
		var discret := false
		if String(slot) == direction:
			couleur = accent
		elif String(cible["type"]) == "secrete" and not bool(cible["visitee"]):
			couleur = Color("#b0a890")
			discret = true
		elif String(slot) == "nord":
			couleur = Color("#ffe08a")
		var portail := Modeles.portail(couleur, 3.4, discret)
		portail.position = p
		var vers_centre := (plan["centre"] as Vector3) - p
		if String(slot) in ["haut", "bas"]:
			vers_centre = Vector3(0, 0, 1)
		portail.rotation.y = atan2(vers_centre.x, vers_centre.z)
		noeud_salle.add_child(portail)
		if String(cible["type"]) == "boss" and String(slot) == direction and not bool(graphe["boss_vaincu"]):
			var marque := Fabrique.etiquette("BOSS", Color("#ff6a4a"), 64)
			marque.position = p + Vector3(0, 4.6, 0)
			noeud_salle.add_child(marque)

func _emplacements(s: Dictionary) -> Dictionary:
	var hauts: Array = (plan["hauts"] as Array).duplicate()
	var sol: Array = (plan["sol"] as Array).duplicate()
	return {"hauts": hauts, "sol": sol}

func _placer_gisements(s: Dictionary) -> void:
	var e := _emplacements(s)
	var points: Array = e["hauts"] + e["sol"]
	if points.is_empty():
		return
	var liste: Array = s["gisements"]
	for i in liste.size():
		if (s["mines"] as Dictionary).has(i):
			continue
		var g := Gisement.new()
		g.preparer(String(liste[i]), int(s["graine"]) + i * 31)
		g.indice = i
		var p: Vector3 = points[i % points.size()]
		if i >= points.size():
			p += Vector3(1.4, 0, 1.0)
		g.position = p
		g.epuise.connect(func(gisement: Gisement) -> void: s["mines"][gisement.indice] = true)
		contenu.add_child(g)

func _placer_ennemis(s: Dictionary, slot_arrivee: String) -> void:
	var sol: Array = (plan["sol"] as Array).duplicate()
	if sol.is_empty():
		return
	var arrivee: Vector3 = plan["portes"].get(slot_arrivee, plan["centre"])
	sol.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(arrivee) > b.distance_to(arrivee))
	var liste: Array = s["ennemis"]
	for i in liste.size():
		if (s["morts"] as Dictionary).has(i):
			continue
		var p: Vector3 = sol[i % sol.size()]
		if i >= sol.size():
			p += Vector3(-1.5, 0, 1.2)
		var ennemi := creer_ennemi(String(liste[i]["type"]), p, bool(liste[i]["elite"]))
		ennemi.indice = i
		ennemi.vaincu.connect(func(e: Ennemi) -> void: s["morts"][e.indice] = true)

func creer_ennemi(type: String, position_locale: Vector3, elite: bool = false) -> Ennemi:
	var ennemi := Ennemi.new()
	ennemi.preparer(type, elite, config.get("elite_mult", {}))
	ennemi.biome = biome_id
	var hauteur := 0.3
	if String(ennemi.config.get("archetype", "sol")) == "volant":
		hauteur = float(ennemi.config.get("altitude", 2.0))
	ennemi.position = position_locale + Vector3(0, hauteur, 0)
	contenu.add_child(ennemi)
	return ennemi

func invoquer(type: String, position_monde: Vector3) -> Variant:
	if contenu == null or not is_instance_valid(contenu):
		return null
	var ennemi := creer_ennemi(type, position_monde, false)
	ennemi.invoque = true
	ennemi.eveille = true
	return ennemi

func _placer_special(s: Dictionary) -> void:
	var genre := String(s["type"])
	if genre == "depart":
		_creer_portail_retour(Vector3(-10.0, 0, 6.5) if not bool(plan["vide"]) else Vector3(-1.8, 0, 1.8), "Retour au HUB")
	elif genre == "etabli":
		etabli = Interactif.new()
		etabli.genre = "etabli"
		var niveau_etabli := int(config.get("etabli", 1))
		etabli.texte = "Établi de niveau %d" % niveau_etabli
		etabli.position = Vector3(4.0, 0, -4.0)
		etabli.add_child(modele_etabli(niveau_etabli))
		etabli.active.connect(func(_j: Joueur) -> void: Flux.interface.ouvrir("artisanat", {"niveau": niveau_etabli}))
		contenu.add_child(etabli)
	elif genre == "boss":
		if bool(graphe["boss_vaincu"]):
			_creer_portail_retour(Vector3(0, 0, -6.0), "Retour au HUB")
		else:
			_verrou = true
			var id_boss := String(config["boss"])
			boss = Boss.new()
			boss.preparer(id_boss, Donnees.dico("boss")[id_boss])
			var dim: Vector3 = plan["dim"]
			boss.limites = Vector3(dim.x * 0.5 - 3.0, 0, dim.z * 0.5 - 3.0)
			boss.centre_arene = global_position
			boss.invocateur = invoquer
			boss.position = Vector3(0, 0.3, -9.0)
			boss.vaincu.connect(_sur_boss_vaincu)
			contenu.add_child(boss)
			Son.musique("boss")

static func modele_etabli(niveau_etabli: int) -> Node3D:
	var modele := Modeles.etabli(Color(["#ffd27a", "#7fd6ff", "#ff7a3a"][clampi(niveau_etabli - 1, 0, 2)]))
	if modele != null:
		return modele
	var racine := Node3D.new()
	var bois := Fabrique.materiau_roche(Color("#7a5a34"), Color("#3a2614"), 0.9)
	racine.add_child(Fabrique.piece("b", Vector3(0, 0.95, 0), Vector3(2.2, 0.16, 1.1), bois))
	for x: float in [-0.95, 0.95]:
		for z: float in [-0.42, 0.42]:
			racine.add_child(Fabrique.piece("b", Vector3(x, 0.45, z), Vector3(0.14, 0.9, 0.14), bois))
	var couleurs := ["#ffd27a", "#7fd6ff", "#ff7a3a"]
	var couleur := Color(couleurs[clampi(niveau_etabli - 1, 0, 2)])
	racine.add_child(Fabrique.piece("b", Vector3(0.5, 1.15, 0), Vector3(0.5, 0.24, 0.34), Fabrique.materiau(Color("#3a3a42"), 0.4, 0.0, 0.8)))
	racine.add_child(Fabrique.piece("p", Vector3(-0.5, 1.3, 0), Vector3(0.24, 0.5, 0.24), Fabrique.materiau(couleur, 0.2, 3.0)))
	var l := Fabrique.lueur(couleur, 7.0, 1.4)
	l.position.y = 1.8
	racine.add_child(l)
	return racine

func _creer_portail_retour(position_locale: Vector3, texte: String) -> void:
	portail_retour = Interactif.new()
	portail_retour.genre = "retour"
	portail_retour.texte = texte
	portail_retour.portee = 0.8
	portail_retour.position = position_locale
	portail_retour.add_child(Modeles.portail(Color("#ffe6b0"), 3.0))
	portail_retour.active.connect(func(_j: Joueur) -> void:
		Son.jouer("portail")
		Flux.aller_hub())
	contenu.add_child(portail_retour)

func _sur_boss_vaincu(b: Boss) -> void:
	graphe["boss_vaincu"] = true
	_verrou = false
	boss = null
	Flux.boss_de_biome_vaincu(b.id, biome_id)
	Flux.interface.annonce("BOSS VAINCU", b.nom, 2.6)
	_creer_portail_retour(Vector3(0, 0, -6.0), "Retour au HUB")

func reprendre() -> void:
	joueur.ranimer()
	joueur.placer(joueur.dernier_sol + Vector3(0, 0.3, 0), joueur.rotation.y)
	if boss != null and is_instance_valid(boss):
		Flux.boss_actif = boss
		Son.musique("boss")

func chemin_vers(slot: String) -> Array:
	var resultat: Array = []
	if not plan["chemins"].has(slot):
		return resultat
	var depart: Array = []
	if _porte_arrivee != "" and plan["chemins"].has(_porte_arrivee) and _porte_arrivee != slot:
		depart = (plan["chemins"][_porte_arrivee] as Array).duplicate()
		depart.reverse()
	for p in depart:
		resultat.append(to_global(p))
	for p in plan["chemins"][slot]:
		resultat.append(to_global(p))
	return resultat

func ennemis_vivants() -> Array:
	var liste: Array = []
	for e in get_tree().get_nodes_in_group("ennemis"):
		if is_instance_valid(e) and contenu != null and contenu.is_ancestor_of(e):
			liste.append(e)
	return liste

func _physics_process(_delta: float) -> void:
	if joueur == null or _changement or joueur.etat == "mort":
		return
	var p := joueur.global_position - global_position
	if not _portes_armees:
		var loin := true
		if _porte_arrivee != "" and portes.has(_porte_arrivee):
			loin = (portes[_porte_arrivee] as Vector3).distance_to(p) > 3.2
		_portes_armees = loin
		return
	if _verrou:
		return
	for slot in portes:
		var porte: Vector3 = portes[slot]
		if Vector2(porte.x - p.x, porte.z - p.z).length() < 1.2 and absf(porte.y - p.y) < 1.6:
			_franchir(String(slot))
			return

func _franchir(slot: String) -> void:
	_changement = true
	var lien: Dictionary = salle()["portes"][slot]
	Son.jouer("portail")
	if not Flux.rapide:
		await Flux.interface.fondu(true, 0.18)
	charger_salle(int(lien["vers"]), String(lien["slot"]))
	if not Flux.rapide:
		await Flux.interface.fondu(false, 0.22)
	_changement = false
