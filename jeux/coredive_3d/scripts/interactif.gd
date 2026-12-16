class_name Interactif
extends Node3D

signal active(joueur: Joueur)

var texte := ""
var portee := 0.6
var genre := ""
var donnees := {}
var actif := true

func _ready() -> void:
	add_to_group("interactifs")

func invite() -> String:
	return texte if actif else ""

func interagir(joueur: Joueur) -> void:
	if not actif:
		return
	active.emit(joueur)
