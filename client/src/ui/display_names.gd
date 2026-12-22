# Player-facing names (D-ENG-073, PT-03). The ids stay as they are everywhere; this only decides what the screen SHOWS.
# Source: res://src/data/display_names.json, generated from data/ by tools/export_client_data/display_names.ts (a test fails when it is stale).
# The data carries a leading "PH_" placeholder marker on names DES has not finalised; the player never sees that marker, and a final name replaces the data value without any code change.
class_name DisplayNames
extends RefCounted

const PATH := "res://src/data/display_names.json"
static var _names: Dictionary = {}
static var _loaded := false

static func _load() -> void:
	_loaded = true
	var f := FileAccess.open(PATH, FileAccess.READ)
	if f == null:
		return
	var d: Variant = JSON.parse_string(f.get_as_text())
	if d is Dictionary and (d as Dictionary).get("names") is Dictionary:
		_names = (d as Dictionary).names

## The name to show for an id (Beast, card, Tamer, discovery point, status, item, habitat). Unknown ids fall back to a readable form of the id, never the raw id.
static func of(id: String) -> String:
	if not _loaded:
		_load()
	if _names.has(id):
		return clean(str(_names[id]))
	return fallback(id)

## Removes the leading "PH_" placeholder marker from a data name.
static func clean(name: String) -> String:
	return name.trim_prefix("PH_").strip_edges()

static func fallback(id: String) -> String:
	for prefix in ["status_", "card_", "beast_", "npc_", "poi_", "item_", "hab_"]:
		if id.begins_with(prefix):
			id = id.substr(prefix.length())
	return id.replace("_", " ").capitalize()
