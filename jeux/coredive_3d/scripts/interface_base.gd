class_name InterfaceBase
extends CanvasLayer

signal annonce_finie
signal fondu_fini

var menu_courant := ""
var donnees_menu := {}
var hud_visible := false
var messages: Array[String] = []

func afficher_hud(visible_hud: bool) -> void:
	hud_visible = visible_hud

func message(texte: String) -> void:
	messages.append(texte)
	if messages.size() > 30:
		messages.pop_front()

func annonce(_titre: String, _texte: String, _duree: float) -> void:
	await get_tree().process_frame
	annonce_finie.emit()

func fondu(_vers_noir: bool, _duree: float) -> void:
	await get_tree().process_frame
	fondu_fini.emit()

func ouvrir(menu: String, donnees: Dictionary = {}) -> void:
	menu_courant = menu
	donnees_menu = donnees
	Flux.menu_ouvert = true

func fermer() -> void:
	menu_courant = ""
	donnees_menu = {}
	Flux.menu_ouvert = false
