# ART test scene (T2, ART-owned folder client/src/art_test/). Draws the placeholder terrain atlas as 8 classes x 4 variants at game tile size,
# so ART can compare ground colour next to the painted town ground in real engine rendering. Read-only: loads existing assets, changes nothing.
# Run: tools/art_capture.sh shot res://src/art_test/atlas_swatch.tscn OUT.png
extends Node2D

const ATLAS := "res://assets/world/placeholder/world_ph__terrain_atlas.png"
const TOWN_GRASS := "res://assets/world/town/ground/town_ground__grass_a.png"
const CLASSES := ["water", "cave", "forest", "riverground", "hub", "road", "bridge", "rock"]
const TILE := 128   # on screen: 2x the 64 px game tile so details are visible; 8 x 128 = 1024 wide

func _ready() -> void:
	var atlas: Texture2D = load(ATLAS)
	var town: Texture2D = load(TOWN_GRASS)
	for c in 8:
		for v in 4:
			var s := Sprite2D.new()
			s.texture = atlas
			s.region_enabled = true
			s.region_rect = Rect2(2 + (c * 4 + v) % 8 * 68, 2 + (c * 4 + v) / 8 * 68, 64, 64)   # pitch 68, margin 2
			s.centered = false
			s.scale = Vector2(2, 2)
			s.position = Vector2(40 + c * TILE, 90 + v * TILE)
			add_child(s)
		var l := Label.new(); l.text = CLASSES[c]; l.position = Vector2(40 + c * TILE, 60); add_child(l)
	var ref := Sprite2D.new(); ref.texture = town; ref.centered = false; ref.position = Vector2(1120, 90); add_child(ref)
	var rl := Label.new(); rl.text = "town grass (reference)"; rl.position = Vector2(1120, 60); add_child(rl)
