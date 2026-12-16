@tool
extends EditorPlugin

const AUTOLOAD_NAME := "StudioPlaytest"
const AUTOLOAD_PATH := "res://addons/studio_playtest/studio_playtest.gd"

func _enable_plugin() -> void:
	add_autoload_singleton(AUTOLOAD_NAME, AUTOLOAD_PATH)

func _disable_plugin() -> void:
	remove_autoload_singleton(AUTOLOAD_NAME)
