# ENG: draws ART's placeholder (PH_) overworld (R-ART-043, D-ART-074) in the world scene: ground tiles (water animated), feathered overlays, flat decals, then y-sorted props, landmarks and
# characters, in the draw order the art layer file gives. Presentation only: the server still owns positions, collision, encounters and flags; this class never decides anything.
# Data: res://data/world_ph__art_layer_v1.json is a copy of documentation/art/overworld/placeholder_world/world_ph__art_layer_v1.json (the validator allows no .json under
# client/assets, and the export needs it under an include filter). Placeholders are replaced later keeping ids, sizes and anchors, so nothing here names a placeholder look.
class_name WorldArt
extends RefCounted

const DATA_PATH := "res://data/world_ph__art_layer_v1.json"
const DIR := "res://assets/world/placeholder/"
const T := 64.0                                   # tile_px in the art layer file
const GROUND_COLUMNS := 8
const OVERLAY_COLUMNS := 16
const FEET := Vector2(48.0, 122.0)                # characters: the feet anchor sits at the tile centre (art layer conventions)
const MARGIN := 448.0                             # largest sprite (the Tamer Center), so a landmark whose top-left is off screen still shows
const WATER_FPS := 5.0
## The server's NPC ids and the art layer's character files (the art layer ids are ART's own).
const NPC_FILES := {
	"npc_ph_01": "world_ph__npc_scout.png", "npc_ph_02": "world_ph__npc_angler.png",
	"npc_ph_03": "world_ph__npc_prospector.png", "npc_ph_04": "world_ph__npc_warden.png",
}
const PLAYER_FILE := "world_ph__npc_player.png"
const GATE_NPC := "npc_ph_04"                      # the Gate Warden; the Cave Gate opens once the server reports that fight as done

var ok := false
var size_tiles := Vector2i.ZERO
var _ground: Array = []
var _overlays: Dictionary = {}
var _props: Array = []
var _frames: Dictionary = {}
var _landmarks: Array = []
var _pitch := 68.0                                 # atlas cell pitch and margin (a 2 px extruded gutter around every tile), read from the art layer file
var _margin := 2.0
var _tex: Dictionary = {}                          # file name -> Texture2D

static func load_default() -> WorldArt:
	var a := WorldArt.new()
	a.ok = a._load()
	return a

func _load() -> bool:
	var f := FileAccess.open(DATA_PATH, FileAccess.READ)
	if f == null:
		return false
	var d: Variant = JSON.parse_string(f.get_as_text())
	if not (d is Dictionary) or int(d.get("tile_px", 0)) != int(T):
		return false
	_ground = d.ground
	_overlays = d.overlays
	_props = d.props
	_frames = d.props_atlas.frames
	_landmarks = d.landmarks
	_pitch = float(d.ground_atlas.cell_pitch_px)
	_margin = float(d.ground_atlas.margin_px)
	if float(d.overlay_atlas.cell_pitch_px) != _pitch or float(d.overlay_atlas.margin_px) != _margin:
		return false
	size_tiles = Vector2i(int(d.size_tiles[0]), int(d.size_tiles[1]))
	for file in [d.ground_atlas.file, d.overlay_atlas.file, d.props_atlas.file, PLAYER_FILE] + NPC_FILES.values() + _landmarks.map(func(l: Dictionary) -> String: return l.file):
		if not _tex.has(file):
			var t := load(DIR + str(file)) as Texture2D
			if t == null:
				return false
			_tex[file] = t
	return true

## True when the Gate Warden's fight is done on the server, which is what opens the Cave Gate (flag_ph_warden_defeated is set by that fight).
static func gate_open(npcs: Array) -> bool:
	for n in npcs:
		if str(n.get("id", "")) == GATE_NPC:
			return not bool(n.get("available", true)) and str(n.get("reason", "")) == "done"
	return false

## Does the NPC have art here? The scene draws a plain marker for the ones that do not.
static func has_npc_art(id: String) -> bool:
	return NPC_FILES.has(id)

## Source rectangle of atlas cell `i`: tile origin = col * pitch + margin (the gutter around it is extruded, so linear filtering never mixes in a neighbour).
func _cell(i: int, columns: int) -> Rect2:
	return Rect2((i % columns) * _pitch + _margin, (i / columns) * _pitch + _margin, T, T)

func ground_index(x: int, y: int) -> int:
	if y < 0 or y >= _ground.size() or x < 0 or x >= (_ground[y] as Array).size():
		return -1
	return int(_ground[y][x])

## Draws the view onto `canvas` (a CanvasItem inside its draw callback). `center` is the Tamer's tile, `view` the tile count shown, `tile` the on-screen tile size in pixels.
func draw(canvas: CanvasItem, center: Vector2i, view: Vector2i, tile: float, time_ms: int, npcs: Array, gate_is_open: bool) -> void:
	var s := tile / T
	var o := center - view / 2                      # first visible tile
	var origin_px := Vector2(o) * T
	var view_px := Vector2(view) * T
	var frame := int(time_ms / 1000.0 * WATER_FPS) & 3
	var ground_tex: Texture2D = _tex["world_ph__terrain_atlas.png"]
	var overlay_tex: Texture2D = _tex["world_ph__overlay_atlas.png"]
	canvas.draw_rect(Rect2(Vector2.ZERO, view_px * s), Color(0.08, 0.09, 0.1))
	for gy in view.y:
		for gx in view.x:
			var cx := o.x + gx
			var cy := o.y + gy
			var idx := ground_index(cx, cy)
			if idx < 0:
				continue
			if idx < 4:
				idx = (idx + frame) & 3             # water_0..3 are one seamless loop
			var dest := Rect2(gx * tile, gy * tile, tile + 0.6, tile + 0.6)           # slight overlap so scaling never leaves a hairline between tiles
			canvas.draw_texture_rect_region(ground_tex, dest, _cell(idx, GROUND_COLUMNS))
			for oid in _overlays.get("%d,%d" % [cx, cy], []):
				canvas.draw_texture_rect_region(overlay_tex, dest, _cell(int(oid), OVERLAY_COLUMNS))
	var view_rect := Rect2(origin_px - Vector2(MARGIN, MARGIN), view_px + Vector2(MARGIN, MARGIN) * 2.0)
	var props_tex: Texture2D = _tex["world_ph__props_atlas.png"]
	var sorted: Array = []                           # [sort_y, kind, payload...]
	for p in _props:
		if not view_rect.has_point(Vector2(float(p.x), float(p.y))):
			continue
		if p.layer == "decal":
			_draw_prop(canvas, props_tex, p, origin_px, s)
		else:
			sorted.append([float(p.y), 0, p])
	for l in _landmarks:
		var is_gate: bool = str(l.id).begins_with("cave_gate")
		if is_gate and (str(l.id) == "cave_gate_open") != gate_is_open:
			continue
		var r := Rect2(float(l.x), float(l.y), float(l.w), float(l.h))
		if not view_rect.intersects(r):
			continue
		if str(l.layer) == "decal":
			canvas.draw_texture_rect(_tex[l.file], Rect2((r.position - origin_px) * s, r.size * s), false)
		else:
			sorted.append([float(l.sort_y), 1, l])
	for n in npcs:
		var file: String = NPC_FILES.get(str(n.id), "")
		if file != "":
			sorted.append([float(int(n.y)) * T + T * 0.5, 2, [file, Vector2i(int(n.x), int(n.y))]])
	sorted.append([float(center.y) * T + T * 0.5, 2, [PLAYER_FILE, center]])
	sorted.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for e in sorted:
		match int(e[1]):
			0: _draw_prop(canvas, props_tex, e[2], origin_px, s)
			1:
				var l: Dictionary = e[2]
				canvas.draw_texture_rect(_tex[l.file], Rect2((Vector2(float(l.x), float(l.y)) - origin_px) * s, Vector2(float(l.w), float(l.h)) * s), false)
			_:
				var t: Texture2D = _tex[e[2][0]]
				var feet := (Vector2(e[2][1]) + Vector2(0.5, 0.5)) * T - origin_px       # NPC frame 96x128
				canvas.draw_texture_rect(t, Rect2((feet - FEET) * s, Vector2(96.0, 128.0) * s), false)

func _draw_prop(canvas: CanvasItem, tex: Texture2D, p: Dictionary, origin_px: Vector2, s: float) -> void:
	var fr: Variant = _frames.get(str(p.id))
	if fr == null:
		return
	var a: Array = fr.anchor
	var at := (Vector2(float(p.x), float(p.y)) - Vector2(float(a[0]), float(a[1])) - origin_px) * s
	canvas.draw_texture_rect_region(tex, Rect2(at, Vector2(float(fr.w), float(fr.h)) * s), Rect2(float(fr.x), float(fr.y), float(fr.w), float(fr.h)))
