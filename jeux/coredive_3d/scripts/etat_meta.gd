class_name EtatMeta
extends RefCounted

const FICHIER := "user://meta_state.json"

var pc := 0
var recettes := {}
var runs := 0
var victoires := 0
var chemin := FICHIER
var persistant := true

func _init() -> void:
	reinitialiser()

func reinitialiser() -> void:
	pc = 0
	runs = 0
	victoires = 0
	recettes = {}
	for r in Donnees.recettes():
		if bool(r.get("depart", false)):
			recettes[String(r["id"])] = "maitrisee"

func etat_recette(id: String) -> String:
	return String(recettes.get(id, "inconnue"))

func maitrisee(id: String) -> bool:
	return etat_recette(id) == "maitrisee"

func decouvrir(id: String) -> bool:
	if Donnees.recette(id).is_empty() or recettes.has(id):
		return false
	recettes[id] = "decouverte"
	sauvegarder()
	return true

func decouvrir_par_source(source: String, alea: RandomNumberGenerator) -> String:
	var candidates: Array[String] = []
	for r in Donnees.recettes():
		if String(r.get("decouverte", "")) == source and not recettes.has(String(r["id"])):
			candidates.append(String(r["id"]))
	if candidates.is_empty():
		return ""
	var id := candidates[alea.randi_range(0, candidates.size() - 1)]
	decouvrir(id)
	return id

func maitriser(id: String) -> bool:
	if etat_recette(id) != "decouverte":
		return false
	var cout := int(Donnees.recette(id).get("cout_pc", 0))
	if pc < cout:
		return false
	pc -= cout
	recettes[id] = "maitrisee"
	sauvegarder()
	return true

func gagner_pc(montant: int) -> void:
	if montant <= 0:
		return
	pc += montant
	sauvegarder()

func vers_dico() -> Dictionary:
	return {"pc": pc, "recettes": recettes, "runs": runs, "victoires": victoires}

func depuis_dico(d: Dictionary) -> void:
	reinitialiser()
	pc = int(d.get("pc", 0))
	runs = int(d.get("runs", 0))
	victoires = int(d.get("victoires", 0))
	var lues: Variant = d.get("recettes", {})
	if lues is Dictionary:
		for id in lues:
			if not Donnees.recette(String(id)).is_empty():
				recettes[String(id)] = String(lues[id])

func sauvegarder() -> void:
	if not persistant:
		return
	var f := FileAccess.open(chemin, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(vers_dico(), "  "))

func charger() -> bool:
	if not FileAccess.file_exists(chemin):
		return false
	var analyse: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin))
	if analyse is Dictionary:
		depuis_dico(analyse)
		return true
	return false

func existe() -> bool:
	return FileAccess.file_exists(chemin)

func effacer() -> void:
	reinitialiser()
	sauvegarder()
