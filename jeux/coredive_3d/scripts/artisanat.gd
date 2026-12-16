class_name Artisanat
extends RefCounted

static func manque(recette: Dictionary, run: EtatRun) -> Dictionary:
	var resultat := {}
	var besoins: Dictionary = recette.get("materiaux", {})
	for id in besoins:
		var ecart := int(besoins[id]) - run.quantite(String(id))
		if ecart > 0:
			resultat[id] = ecart
	return resultat

static func raison_refus(id: String, run: EtatRun, meta: EtatMeta, niveau_etabli: int) -> String:
	var r := Donnees.recette(id)
	if r.is_empty():
		return "Recette inconnue"
	if not meta.maitrisee(id):
		return "Recette non maîtrisée"
	if int(r.get("niveau_etabli", 1)) > niveau_etabli:
		return "Établi de niveau %d requis" % int(r.get("niveau_etabli", 1))
	if String(r["emplacement"]) != "consommable" and run.possedes.has(id):
		return "Déjà fabriqué"
	if not manque(r, run).is_empty():
		return "Matériaux manquants"
	return ""

static func peut_fabriquer(id: String, run: EtatRun, meta: EtatMeta, niveau_etabli: int) -> bool:
	return raison_refus(id, run, meta, niveau_etabli) == ""

static func fabriquer(id: String, run: EtatRun, meta: EtatMeta, niveau_etabli: int) -> bool:
	if not peut_fabriquer(id, run, meta, niveau_etabli):
		return false
	var besoins: Dictionary = Donnees.recette(id).get("materiaux", {})
	for mat in besoins:
		run.materiaux[mat] = run.quantite(String(mat)) - int(besoins[mat])
	run.acquerir(id)
	return true

static func liste(meta: EtatMeta, niveau_etabli: int) -> Array[String]:
	var ids: Array[String] = []
	for r in Donnees.recettes():
		var id := String(r["id"])
		if meta.maitrisee(id) and int(r.get("niveau_etabli", 1)) <= niveau_etabli:
			ids.append(id)
	return ids
