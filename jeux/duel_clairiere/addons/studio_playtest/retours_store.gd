extends RefCounted

const DEFAULT_PATH := "user://studio_playtest/retours.json"
const STATUSES := ["new", "in_analysis", "waiting_validation", "resolved", "blocked"]
const STATUS_NAMES := {
	"new": "nouveau",
	"in_analysis": "en analyse",
	"waiting_validation": "à valider",
	"resolved": "résolu",
	"blocked": "bloqué",
}
const TITLE_LENGTH := 64

var path: String = DEFAULT_PATH

func _init(p_path: String = DEFAULT_PATH) -> void:
	path = p_path

func add_note(content: String) -> String:
	var normalized := content.strip_edges()
	if normalized.is_empty():
		return ""
	var notes := get_notes()
	var now := Time.get_datetime_string_from_system()
	var note := {
		"id": "retour_%d_%d" % [Time.get_unix_time_from_system(), notes.size()],
		"created_at": now,
		"content": normalized,
		"title": normalized.left(TITLE_LENGTH),
		"status": "new",
		"messages": [{"role": "user", "created_at": now, "content": normalized}],
	}
	notes.append(note)
	if not _save(notes):
		return ""
	return str(note["id"])

func add_message(note_id: String, role: String, content: String, status: String = "") -> bool:
	var normalized := content.strip_edges()
	if normalized.is_empty() or not role in ["user", "assistant"]:
		return false
	if not status.is_empty() and not status in STATUSES:
		return false
	return _update(note_id, func(note: Dictionary) -> void:
		var messages: Array = note["messages"]
		messages.append({"role": role, "created_at": Time.get_datetime_string_from_system(), "content": normalized})
		if not status.is_empty():
			note["status"] = status)

func set_status(note_id: String, status: String) -> bool:
	if not status in STATUSES:
		return false
	return _update(note_id, func(note: Dictionary) -> void: note["status"] = status)

func rename_note(note_id: String, title: String) -> bool:
	var normalized := title.strip_edges()
	if normalized.is_empty():
		return false
	return _update(note_id, func(note: Dictionary) -> void: note["title"] = normalized.left(TITLE_LENGTH))

func get_notes() -> Array:
	if not FileAccess.file_exists(path):
		return []
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return []
	var json := JSON.new()
	var error := json.parse(file.get_as_text())
	file.close()
	if error != OK or not json.data is Array:
		return []
	return _normalize(json.data)

func get_note(note_id: String) -> Dictionary:
	for note: Dictionary in get_notes():
		if str(note["id"]) == note_id:
			return note
	return {}

func active_count() -> int:
	var count := 0
	for note: Dictionary in get_notes():
		if note["status"] != "resolved":
			count += 1
	return count

static func is_awaiting_player(status: String) -> bool:
	return status == "waiting_validation" or status == "blocked"

static func status_name(status: String) -> String:
	return str(STATUS_NAMES.get(status, status))

func _update(note_id: String, change: Callable) -> bool:
	var notes := get_notes()
	for note: Dictionary in notes:
		if str(note["id"]) != note_id:
			continue
		change.call(note)
		return _save(notes)
	return false

func _normalize(raw_notes: Array) -> Array:
	var normalized: Array = []
	for index in raw_notes.size():
		var raw = raw_notes[index]
		if not raw is Dictionary:
			continue
		var note := (raw as Dictionary).duplicate(true)
		var content := str(note.get("content", "")).strip_edges()
		if content.is_empty():
			continue
		if str(note.get("id", "")).is_empty():
			note["id"] = "ancien_%d" % index
		if str(note.get("title", "")).strip_edges().is_empty():
			note["title"] = content.left(TITLE_LENGTH)
		if not str(note.get("status", "")) in STATUSES:
			note["status"] = "new"
		if not note.get("messages") is Array or (note["messages"] as Array).is_empty():
			note["messages"] = [{"role": "user", "created_at": str(note.get("created_at", "")), "content": content}]
		normalized.append(note)
	return normalized

func _save(notes: Array) -> bool:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path.get_base_dir()))
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(notes, "\t"))
	file.close()
	return true
