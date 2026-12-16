extends SceneTree

var reussis := 0
var echecs := 0

func verifier(condition: bool, nom: String) -> void:
	if condition:
		reussis += 1
	else:
		echecs += 1
		print("ECHEC : ", nom)

func proche(a: float, b: float) -> bool:
	return absf(a - b) < 0.001

func _init() -> void:
	test_arbres()
	test_arc()
	test_endurance()
	test_jauge()
	test_degats()
	test_score()
	test_disposition()
	test_donnees()
	print("TESTS reussis=", reussis, " echecs=", echecs)
	quit(1 if echecs > 0 else 0)

func test_arbres() -> void:
	var s := StatsJoueur.new()
	s.frapper_arbre()
	verifier(proche(s.degats_poing, Regles.POING_BASE + Regles.POING_GAIN_PAR_ARBRE), "un arbre augmente les degats des mains")
	verifier(proche(s.endurance, Regles.ENDURANCE_BASE - Regles.ARBRE_COUT_ENDURANCE), "un arbre baisse l'endurance")
	verifier(s.vitesse_course() < Regles.VITESSE_COURSE, "un arbre baisse la course")
	for i in 200:
		s.frapper_arbre()
	verifier(proche(s.degats_poing, Regles.POING_PLAFOND), "degats des mains plafonnes")
	verifier(proche(s.facteur_course, Regles.COURSE_FACTEUR_MIN), "course plancher")
	verifier(s.endurance >= 0.0, "endurance jamais negative")

func test_arc() -> void:
	var s := StatsJoueur.new()
	s.toucher_lapin()
	verifier(proche(s.degats_arc, Regles.ARC_BASE + Regles.ARC_GAIN_PAR_LAPIN), "un lapin augmente l'arc")
	s.fleche_sur_joueur()
	verifier(proche(s.degats_arc, Regles.ARC_BASE + Regles.ARC_GAIN_PAR_LAPIN + Regles.ARC_GAIN_PAR_JOUEUR), "une fleche sur le joueur augmente l'arc")
	for i in 100:
		s.toucher_lapin()
	verifier(proche(s.degats_arc, Regles.ARC_PLAFOND), "arc plafonne")

func test_endurance() -> void:
	var s := StatsJoueur.new()
	s.avancer(1.0, true, Regles.METRES_PAR_POINT_ENDURANCE * 3.0)
	verifier(proche(s.endurance_max, Regles.ENDURANCE_BASE + 3.0), "courir augmente l'endurance maximale")
	verifier(s.endurance < Regles.ENDURANCE_BASE, "courir consomme l'endurance")
	var avant := s.endurance
	s.avancer(0.5, false, 0.0)
	verifier(proche(s.endurance, avant), "pas de regeneration immediate")
	s.avancer(1.0, false, 0.0)
	verifier(s.endurance > avant, "regeneration apres le delai")
	for i in 100:
		s.avancer(1.0, false, 0.0)
	verifier(proche(s.endurance, s.endurance_max), "regeneration bornee au maximum")
	for i in 5000:
		s.avancer(0.1, true, 50.0)
	verifier(proche(s.endurance_max, Regles.ENDURANCE_PLAFOND), "endurance maximale plafonnee")
	verifier(not s.depenser(9999.0), "depense refusee sans endurance")

func test_jauge() -> void:
	var s := StatsJoueur.new()
	verifier(not s.ulti_pret(), "ulti indisponible au depart")
	verifier(not s.consommer_ulti(), "ulti non consommable jauge vide")
	for i in int(ceil(Regles.JAUGE_MAX / Regles.JAUGE_PAR_COUP)):
		s.coup_porte()
	verifier(s.ulti_pret(), "jauge pleine apres assez de coups")
	verifier(s.consommer_ulti(), "ulti consomme")
	verifier(proche(s.jauge, 0.0), "jauge videe apres l'ulti")

func test_degats() -> void:
	var s := StatsJoueur.new()
	var r := s.subir(20.0, false, false)
	verifier(proche(s.pv, 80.0) and not r["pare"], "coup plein")
	r = s.subir(20.0, true, false)
	verifier(proche(s.pv, 75.0) and r["pare"], "parade reduit de 75 %")
	verifier(proche(s.endurance, Regles.ENDURANCE_BASE - 15.0), "parade coute de l'endurance")
	r = s.subir(50.0, false, true)
	verifier(proche(s.pv, 75.0) and r["esquive"], "esquive annule le coup")
	s.endurance = 0.0
	r = s.subir(10.0, true, false)
	verifier(proche(s.pv, 65.0) and not r["pare"], "garde brisee sans endurance")
	s.endurance = 50.0
	r = s.subir(10.0, true, false, false)
	verifier(proche(s.pv, 55.0), "coup imparable")
	s.subir(500.0, false, false)
	verifier(proche(s.pv, 0.0) and not s.vivant(), "pv bornes a zero")
	s.debut_manche()
	verifier(s.vivant() and proche(s.pv, Regles.PV_MAX), "debut de manche restaure les pv")

func test_score() -> void:
	var m := ScoreMatch.new()
	m.inscrire(1)
	m.inscrire(7)
	verifier(m.vainqueur() == 0, "pas de vainqueur au depart")
	m.manche_gagnee(1)
	m.manche_gagnee(7)
	verifier(m.vainqueur() == 0, "1 partout : pas de vainqueur")
	m.manche_gagnee(7)
	verifier(m.vainqueur() == 7, "2 manches gagnees : vainqueur")
	verifier(m.adversaire(1) == 7 and m.adversaire(7) == 1, "adversaire")
	m.remettre_a_zero()
	verifier(m.vainqueur() == 0 and m.manche_courante == 0, "remise a zero")

func test_disposition() -> void:
	var a := Regles.disposition(7)
	var b := Regles.disposition(7)
	verifier(a["arbres"].size() == Regles.NB_ARBRES and a["lapins"].size() == Regles.NB_LAPINS, "nombre d'arbres et de lapins")
	verifier(a["arbres"][3] == b["arbres"][3] and a["lapins"][2] == b["lapins"][2], "disposition identique pour une meme graine")
	for p in a["arbres"]:
		verifier((p as Vector3).length() < Regles.ARENE_RAYON, "arbre dans la clairiere")
	verifier(Regles.position_depart(0).distance_to(Regles.position_depart(1)) > 10.0, "departs eloignes")

func test_donnees() -> void:
	verifier(Regles.PERSONNAGES.size() == 5, "cinq personnages")
	var types := {}
	for p in Regles.PERSONNAGES:
		verifier(Regles.ULTIS.has(p["id"]), "ulti defini pour " + String(p["id"]))
		types[p["ulti"]] = true
		verifier(Regles.index_personnage(p["id"]) >= 0, "index personnage")
	verifier(types.size() == 5, "cinq ultis differents")
	verifier(Regles.MANCHES_POUR_GAGNER == 2, "deux manches gagnantes")
