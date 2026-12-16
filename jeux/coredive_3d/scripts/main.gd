extends Node

func _ready() -> void:
	var options := {}
	for argument in OS.get_cmdline_user_args():
		var texte := String(argument)
		if not texte.begins_with("--"):
			continue
		texte = texte.substr(2)
		if texte.contains("="):
			options[texte.get_slice("=", 0)] = texte.substr(texte.find("=") + 1)
		else:
			options[texte] = true
	Flux.demarrer(self, options)
	if options.has("vitesse"):
		Engine.time_scale = float(options["vitesse"])
	if options.has("dev-infini"):
		Flux.dev["infini"] = true
	if options.has("dev-degats"):
		Flux.dev["degats"] = int(options["dev-degats"])
	if options.has("robot"):
		var pilote := Scenario.new()
		pilote.name = "Scenario"
		add_child(pilote)
		pilote.lancer(String(options["robot"]))
	elif options.has("lieu"):
		_aller(String(options["lieu"]))
	else:
		Flux.aller_titre()

func _aller(lieu: String) -> void:
	Flux.run = EtatRun.new()
	if lieu == "hub":
		Flux.aller_hub()
	elif lieu == "miroir":
		Flux.entrer_miroir()
	elif lieu == "voile":
		Flux.run.morts = 0
		await Flux.aller_hub()
		Flux.mort_joueur()
	elif lieu in Donnees.BIOMES:
		Flux.entrer_biome(lieu)
	else:
		Flux.aller_titre()
