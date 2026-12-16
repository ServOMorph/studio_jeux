class_name Donnees
extends RefCounted

const DOSSIER := "res://data/"
const BIOMES: Array[String] = ["biome1", "biome2", "biome3", "biome4"]

static var _cache := {}

static func lire(nom: String) -> Variant:
	if _cache.has(nom):
		return _cache[nom]
	var chemin := DOSSIER + nom + ".json"
	var valeur: Variant = {}
	if FileAccess.file_exists(chemin):
		var texte := FileAccess.get_file_as_string(chemin)
		var analyse: Variant = JSON.parse_string(texte)
		if analyse != null:
			valeur = analyse
		else:
			push_error("JSON invalide : " + chemin)
	else:
		push_error("Fichier de donnees absent : " + chemin)
	_cache[nom] = valeur
	return valeur

static func dico(nom: String) -> Dictionary:
	var v: Variant = lire(nom)
	return v if v is Dictionary else {}

static func biome(id: String) -> Dictionary:
	return dico("biomes/" + id)

static func recettes() -> Array:
	var v: Variant = lire("recettes")
	return v if v is Array else []

static func recette(id: String) -> Dictionary:
	for r in recettes():
		if String(r["id"]) == id:
			return r
	return {}

static func nom_objet(id: String) -> String:
	var r := recette(id)
	if not r.is_empty():
		return String(r["nom"])
	var m := dico("materiaux")
	if m.has(id):
		return String(m[id]["nom"])
	return id

static func texte(cle: String) -> String:
	return String(dico("textes").get(cle, ""))

static func couleur(code: Variant, defaut: Color = Color.WHITE) -> Color:
	if code is String and String(code) != "":
		return Color(String(code))
	return defaut
