# ART (H-ART-0202, director-approved 2026-12-23): painted Town v2 for the production world. Presentation only: no collision, route, encounter, tile or server data is read or changed.
# WorldArt (ENG) still draws the whole placeholder world (habitats, landmarks, NPCs, Tamer, props) in WorldScene's map canvas; TownArt adds, around it:
#   under the map canvas: the placeholder ground (WorldArt.draw_ground), then ART's painted ground shader over REGION (feathered into the placeholder at the region edge and around water),
#     then edge overlays, west-lane decals, lamp shadows, building flank / fringe / shadow;
#   inside the map canvas (through WorldArt hooks): the painted building, sign, front fringe and lamps y-sorted with the props, NPCs and the Tamer; forest props that would stand on
#     paving or the building, or whose crown would cover the west lane, are not drawn; the placeholder Tamer Center landmark is skipped;
#   over the map canvas: the building's glow (additive) and overhead band.
# The canonical map is data/town_test_map.json (copy of DES region_ph_01_tilemap_v2.txt). If any asset or data file fails to load, attach() returns null and the world draws as before.
class_name TownArt
extends Node

const DIR := "res://assets/world/town/"
const GROUND := "res://assets/world/town/ground/"
const DECAL_DIR := "res://assets/world/town/decals/"
const MAP_PATH := "res://data/town_test_map.json"
const INDEX_PATH := "res://data/town_road_autotile_index.json"
const COVER_PATH := "res://data/town_test_cover.json"
const T := 64.0
const SPRITE_PX_PER_TILE := 100.07                 # the Tamer Center sprite's native px per tile; draw scale for 64 px = 0.6395
const BASE_TOPLEFT := Vector2(38.65, 41.3)         # tiles
const SORT_Y := 50.0                               # building base sort origin (bottom centre), tiles
const LAMPS := [Vector2(39.0, 52.6), Vector2(52.3, 52.7), Vector2(18.0, 45.55)]   # tiles; the third is the west-lane lamp (WEST_LANE spec item 5)
const LAMP_TILES_TALL := 3.0
const LAMP_BASE_PX := Vector2(61.0, 591.0)
const LAMP_SHADOW_OFFSET := Vector2(-50, -26)
const OFFSETS := {"flank": Vector2(-60, 0), "sidefringe": Vector2(-60, 0), "shadow": Vector2(-90, 771), "glow": Vector2(-90, 846), "base": Vector2(0, 0), "fringe": Vector2(0, 816), "over": Vector2(0, 0)}
const SIGN_OFFSET := Vector2(443, 541)
const EDGE_MODULATE := Color(0.92, 1.0, 0.9, 0.85)
const EDGE_WEST := "res://assets/world/town/town_ground__edge_scatter_west.png"
const EDGE_EAST := "res://assets/world/town/town_ground__edge_scatter_east.png"
const EDGE_WEST_TILE := Vector2(26, 34)
const EDGE_EAST_TILE := Vector2(48, 34)
const APRON := Rect2i(37, 48, 17, 8)
const PAVED := ".=eSsBWp"
const REGION := Rect2i(10, 25, 60, 37)             # tiles with the painted ground (row 25 is the first apron row under the cave gate; paving stays opaque there)
const LANE_BAND := Rect2i(10, 40, 14, 10)          # west lane zone (decals, crown clearing)
const NPC_TILES := [Vector2i(28, 51), Vector2i(68, 55), Vector2i(52, 30), Vector2i(47, 26)]   # DES npc positions (data/npcs): their crowns are cleared so each stays readable
const CLEAR_TILES := [Rect2i(45, 24, 6, 4), Rect2i(41, 48, 8, 5)]                           # cave-gate door and apron; Tamer Center entrance steps (tiles)
const CLEAR_MIN_H := 160                                                                     # only tall crowns are cleared; bushes, rocks and low props stay

var art: WorldArt
var _getter: Callable                              # Callable() -> Dictionary {pos: Vector2i, tile: float, size: Vector2, t0: int}
var rows: PackedStringArray = []
var _tex: Dictionary = {}
var _frames: Dictionary = {}
var _decals: Array = []
var _clear: Array = []                              # Rect2 in px: where a tall crown must not cover the ground (paths, NPCs, entrances)
var _under: Control
var _over: Control
var _ground0: Control
var _ground: ColorRect
var _deco: Control
var _glow: Control
var _roof: Control
var _origin := Vector2.ZERO
var _tile := 64.0
var _size := Vector2.ZERO
var _pos := Vector2i.ZERO
var _time_ms := 0
var _key := ""

## Adds the Town v2 layers around `map` (WorldScene's map canvas) in `root`. Returns null (nothing changed) when anything fails to load.
static func attach(world_art: WorldArt, root: Control, map: Control, getter: Callable) -> TownArt:
	if world_art == null or not world_art.ok:
		return null
	var t := TownArt.new()
	t.art = world_art
	t._getter = getter
	if not t._load():
		return null
	t.name = "TownArt"
	root.add_child(t)
	var idx := map.get_index()
	root.add_child(t._under)
	root.move_child(t._under, idx)                  # under the map canvas
	root.add_child(t._over)
	root.move_child(t._over, map.get_index() + 1)   # directly over the map canvas
	world_art.paint_ground = false
	world_art.prop_filter = Callable(t, "prop_visible")
	world_art.skip_landmarks = ["tamer_center"]
	world_art.extra_sorted = Callable(t, "sorted_items")
	return t

func letter(x: int, y: int) -> String:
	if y < 0 or y >= rows.size() or x < 0 or x >= rows[y].length():
		return "#"
	return rows[y][x]

func paved(x: int, y: int) -> bool:
	if letter(x, y) == "C":
		return false
	return PAVED.contains(letter(x, y)) or APRON.has_point(Vector2i(x, y))

static func autotile_case(paved_fn: Callable, x: int, y: int) -> int:
	var m := 0
	var offs := {1: Vector2i(0, -1), 2: Vector2i(1, -1), 4: Vector2i(1, 0), 8: Vector2i(1, 1), 16: Vector2i(0, 1), 32: Vector2i(-1, 1), 64: Vector2i(-1, 0), 128: Vector2i(-1, -1)}
	for bit in offs:
		var o: Vector2i = offs[bit]
		if bool(paved_fn.call(x + o.x, y + o.y)):
			m |= int(bit)
	if not (m & 1 and m & 4): m &= ~2
	if not (m & 4 and m & 16): m &= ~8
	if not (m & 16 and m & 64): m &= ~32
	if not (m & 64 and m & 1): m &= ~128
	return m

func _load() -> bool:
	var m: Variant = JSON.parse_string(FileAccess.get_file_as_string(MAP_PATH))
	if not (m is Dictionary) or not m.has("rows"):
		return false
	for line in m.rows:
		rows.append(str(line))
	if rows.size() != 70:
		return false
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(WorldArt.DATA_PATH))
	if not (d is Dictionary):
		return false
	_frames = d.props_atlas.frames
	for n in ["flank", "sidefringe", "shadow", "glow", "base_graded", "fringe", "over"]:
		_tex[n] = load(DIR + "town_tamer_center__%s.png" % n) as Texture2D
	_tex["lamp"] = load(DIR + "town_lamp__on.png") as Texture2D
	_tex["lamp_shadow"] = load(DIR + "town_lamp__shadow.png") as Texture2D
	_tex["sign"] = load(DIR + "town_tamer_center__sign.png") as Texture2D
	_tex["edge_west"] = load(EDGE_WEST) as Texture2D
	_tex["edge_east"] = load(EDGE_EAST) as Texture2D
	for k in _tex:
		if _tex[k] == null:
			return false
	_make_clear()
	_make_decals()
	_build_nodes()
	return _ground != null

func _build_nodes() -> void:
	_under = Control.new()
	_under.name = "TownUnder"
	_under.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_under.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_under.clip_contents = true
	_over = Control.new()
	_over.name = "TownOver"
	_over.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_over.clip_contents = true
	_ground0 = _layer(_under, "_paint_ground0")
	_ground = _make_ground()
	if _ground == null:
		return
	_under.add_child(_ground)
	_deco = _layer(_under, "_paint_deco")
	_glow = _layer(_over, "_paint_glow")
	var mt := CanvasItemMaterial.new()
	mt.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = mt
	_roof = _layer(_over, "_paint_roof")

func _layer(parent: Control, painter: String) -> Control:
	var l := _Layer.new()
	l.painter = Callable(self, painter)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	parent.add_child(l)
	return l

func _make_ground() -> ColorRect:
	var idx: Variant = JSON.parse_string(FileAccess.get_file_as_string(INDEX_PATH))
	if not (idx is Dictionary):
		return null
	var cells := Image.create_empty(REGION.size.x, REGION.size.y, false, Image.FORMAT_RGBA8)
	var water := Image.create_empty(REGION.size.x, REGION.size.y, false, Image.FORMAT_RGBA8)
	for y in REGION.size.y:
		for x in REGION.size.x:
			var wx := REGION.position.x + x
			var wy := REGION.position.y + y
			if paved(wx, wy):
				var e: Dictionary = idx.index[str(autotile_case(Callable(self, "paved"), wx, wy))]
				cells.set_pixel(x, y, Color8(int(e.col), int(e.row), 255, 255))
			var gi := art.ground_index(wx, wy)
			water.set_pixel(x, y, Color(1, 0, 0, 1) if (gi >= 0 and gi < 4) else Color(0, 0, 0, 1))
	var soft := FastNoiseLite.new()
	soft.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	soft.frequency = 0.06
	soft.seed = 11
	var edge := FastNoiseLite.new()
	edge.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	edge.frequency = 0.045
	edge.seed = 31
	var sm := ShaderMaterial.new()
	sm.shader = load("res://src/world/town_ground_world.gdshader") as Shader
	sm.set_shader_parameter("grass_a", load(GROUND + "town_ground__grass_a.png"))
	sm.set_shader_parameter("grass_b", load(GROUND + "town_ground__grass_b.png"))
	sm.set_shader_parameter("paver", load(GROUND + "town_ground__paver_a.png"))
	sm.set_shader_parameter("mask_atlas", load(GROUND + "town_ground__road_mask.png"))
	sm.set_shader_parameter("kerb_atlas", load(GROUND + "town_ground__road_kerb.png"))
	sm.set_shader_parameter("cells", ImageTexture.create_from_image(cells))
	sm.set_shader_parameter("water_mask", ImageTexture.create_from_image(water))
	sm.set_shader_parameter("soft_noise", ImageTexture.create_from_image(soft.get_seamless_image(64, 64)))
	sm.set_shader_parameter("edge_noise", ImageTexture.create_from_image(_two_channel(edge)))
	sm.set_shader_parameter("origin", Vector2(REGION.position))
	sm.set_shader_parameter("region_size", Vector2(REGION.size))
	var g := ColorRect.new()
	g.name = "PaintedGround"
	g.material = sm
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return g

func _two_channel(n: FastNoiseLite) -> Image:
	var a := n.get_seamless_image(64, 64)
	n.seed += 17
	var b := n.get_seamless_image(64, 64)
	n.seed -= 17
	a.convert(Image.FORMAT_RGBA8)
	b.convert(Image.FORMAT_RGBA8)
	var out := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			out.set_pixel(x, y, Color(a.get_pixel(x, y).r, b.get_pixel(x, y).r, 0.0, 1.0))
	return out

## West lane forest floor (spec item 3): leaf, twig, moss and stone decals on forest-floor cells, none within 1 tile of the lane centreline (y=46) or on paving. Seeded: same every run.
func _make_decals() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261225
	var kinds := {"leaf": 0.19, "twig": 0.09, "moss": 0.12, "stone": 0.035}
	var texs: Dictionary = {}
	for k in ["leaf", "twig", "moss", "stone", "tuft"]:
		texs[k] = []
		for i in 6:
			var path := DECAL_DIR + "town_decal__%s_%02d.png" % [k, i]
			if ResourceLoader.exists(path):
				texs[k].append(load(path))
	for y in range(LANE_BAND.position.y, LANE_BAND.end.y):
		for x in range(LANE_BAND.position.x, LANE_BAND.end.x):
			if letter(x, y) != "f" or paved(x, y) or (absi(y - 46) < 2 and x >= 15):
				continue
			for k in kinds:
				if (texs[k] as Array).is_empty() or rng.randf() > float(kinds[k]) * (1.15 if x < 15 else 1.0):
					continue
				var t: Texture2D = (texs[k] as Array)[rng.randi() % (texs[k] as Array).size()]
				var w := rng.randf_range(0.35, 0.6) * T
				_decals.append([t, (Vector2(x, y) + Vector2(rng.randf(), rng.randf())) * T, Vector2(w, w * float(t.get_height()) / float(t.get_width()))])
	_make_plaza_decals(rng, texs)

## (see _make_decals) plaza: a few fallen leaves, moss patches and grass tufts so the large paved area does not read as one surface; sparse, seeded, never on the entrance path.
func _make_plaza_decals(rng: RandomNumberGenerator, texs: Dictionary) -> void:
	var kinds := {"leaf": 0.03, "moss": 0.02, "tuft": 0.012, "stone": 0.008}
	for y in range(REGION.position.y, REGION.end.y):
		for x in range(REGION.position.x, REGION.end.x):
			if letter(x, y) != "." or (x >= 44 and x <= 46 and y >= 49):
				continue
			for k in kinds:
				if (texs[k] as Array).is_empty() or rng.randf() > float(kinds[k]):
					continue
				var t: Texture2D = (texs[k] as Array)[rng.randi() % (texs[k] as Array).size()]
				var w := rng.randf_range(0.35, 0.65) * T
				_decals.append([t, (Vector2(x, y) + Vector2(rng.randf(), rng.randf())) * T, Vector2(w, w * float(t.get_height()) / float(t.get_width()))])

## WorldArt prop hook: false hides the prop. Only props inside REGION are touched.
func prop_visible(p: Dictionary) -> bool:
	var tx := int(floorf(float(p.x) / T))
	var ty := int(floorf(float(p.y) / T))
	if not REGION.has_point(Vector2i(tx, ty)):
		return true
	if letter(tx, ty) == "C" or paved(tx, ty) or paved(int(floorf((float(p.x) - 26.0) / T)), ty) or paved(int(floorf((float(p.x) + 26.0) / T)), ty):
		return false
	var f: Dictionary = _frames.get(str(p.id), {})
	if not f.is_empty() and int(f.h) >= CLEAR_MIN_H:
		var crown := Rect2(float(p.x) - 0.5 * float(f.w), float(p.y) - 0.93 * float(f.h), float(f.w), 0.55 * float(f.h))
		for r in _clear:
			if crown.intersects(r) and float(p.y) > (r as Rect2).position.y + 8.0:
				return false
	return true

## Rectangles (px) that tall tree crowns must not cover: every road cell (shrunk a little so a grazing crown is fine), the west lane, NPC spots, the gate door and the Tamer Center entrance.
func _make_clear() -> void:
	for y in range(REGION.position.y, REGION.end.y):
		for x in range(REGION.position.x, REGION.end.x):
			if letter(x, y) == "=" or letter(x, y) == "e":
				_clear.append(Rect2(Vector2(x, y) * T + Vector2(10, 10), Vector2(T - 20, T - 20)))
	for n in NPC_TILES:
		_clear.append(Rect2((Vector2(n) + Vector2(-0.9, -1.6)) * T, Vector2(2.8, 2.4) * T))
	for r in CLEAR_TILES:
		_clear.append(Rect2(Vector2(r.position) * T, Vector2(r.size) * T))

## WorldArt sort hook: the painted building, sign, front fringe and lamps, y-sorted with props, NPCs and the Tamer (sort keys in world px).
func sorted_items(origin_px: Vector2, s: float) -> Array:
	var out: Array = []
	var k := T / SPRITE_PX_PER_TILE
	for it in [[SORT_Y, "base_graded", OFFSETS.base], [SORT_Y + 0.5 / T, "sign", SIGN_OFFSET], [SORT_Y + 1.0 / T, "fringe", OFFSETS.fringe]]:
		var t: Texture2D = _tex[it[1]]
		var pos: Vector2 = BASE_TOPLEFT * T + (it[2] as Vector2) * k
		out.append([float(it[0]) * T, func(c: CanvasItem) -> void: c.draw_texture_rect(t, Rect2((pos - origin_px) * s, Vector2(t.get_size()) * k * s), false)])
	var lt: Texture2D = _tex["lamp"]
	var sc := LAMP_TILES_TALL * T / lt.get_size().y
	for l in LAMPS:
		var foot: Vector2 = (l as Vector2) * T
		out.append([foot.y, func(c: CanvasItem) -> void: c.draw_texture_rect(lt, Rect2((foot - LAMP_BASE_PX * sc - origin_px) * s, lt.get_size() * sc * s), false)])
	return out

func _process(_dt: float) -> void:
	if _getter.is_null():
		return
	var st: Dictionary = _getter.call()
	if st.is_empty():
		return
	_size = st.size
	_tile = float(st.tile)
	_pos = st.pos
	_time_ms = Time.get_ticks_msec() - int(st.t0)
	art.tamer_update(_pos, float(_time_ms))          # same clock as WorldArt.draw: the ground layers use the Tamer's slide position of this very frame
	var s := _tile / T
	_origin = (art.tamer_pos() + Vector2(0.5, 0.5)) * T - _size * 0.5 / s
	_ground.position = (Vector2(REGION.position) * T - _origin) * s
	_ground.size = Vector2(REGION.size) * T * s
	var key := "%s|%s|%d|%s" % [str(_origin), str(_size), int(float(_time_ms) / 1000.0 * WorldArt.WATER_FPS) & 3, str(_tile)]
	if key != _key:
		_key = key
		for l in [_ground0, _deco, _glow, _roof]:
			(l as Control).queue_redraw()

func _to_screen(world_px: Vector2) -> Vector2:
	return (world_px - _origin) * (_tile / T)

func _paint_ground0(c: CanvasItem) -> void:
	var view := Vector2i(_odd(ceili(_size.x / _tile) + 2), _odd(ceili(_size.y / _tile) + 2))
	c.draw_set_transform(_size / 2.0 - (Vector2(view / 2) + Vector2(0.5, 0.5)) * _tile)
	art.draw_ground(c, _pos, view, _tile, _time_ms)

static func _odd(n: int) -> int:
	return n if n % 2 == 1 else n + 1

func _draw_layer(c: CanvasItem, layer: String, offset: Vector2) -> void:
	var t: Texture2D = _tex[layer]
	var k := T / SPRITE_PX_PER_TILE
	c.draw_texture_rect(t, Rect2(_to_screen(BASE_TOPLEFT * T + offset * k), Vector2(t.get_size()) * k * (_tile / T)), false)

func _paint_deco(c: CanvasItem) -> void:
	var k := _tile / T
	for n in ["edge_west", "edge_east"]:
		var t: Texture2D = _tex[n]
		var tile0: Vector2 = EDGE_WEST_TILE if n == "edge_west" else EDGE_EAST_TILE
		c.draw_texture_rect(t, Rect2(_to_screen(tile0 * T), Vector2(t.get_size()) * k), false, EDGE_MODULATE)
	for d in _decals:
		var sz: Vector2 = d[2]
		c.draw_texture_rect(d[0], Rect2(_to_screen(d[1]) - sz * k * 0.5, sz * k), false)
	var lt: Texture2D = _tex["lamp"]
	var sc := LAMP_TILES_TALL * T / lt.get_size().y
	for l in LAMPS:
		var st: Texture2D = _tex["lamp_shadow"]
		c.draw_texture_rect(st, Rect2(_to_screen((l as Vector2) * T + LAMP_SHADOW_OFFSET * sc), st.get_size() * sc * k), false)
	_draw_layer(c, "flank", OFFSETS.flank)
	_draw_layer(c, "sidefringe", OFFSETS.sidefringe)
	_draw_layer(c, "shadow", OFFSETS.shadow)

func _paint_glow(c: CanvasItem) -> void:
	_draw_layer(c, "glow", OFFSETS.glow)

func _paint_roof(c: CanvasItem) -> void:
	_draw_layer(c, "over", OFFSETS.over)

class _Layer extends Control:
	var painter: Callable
	func _draw() -> void:
		if painter.is_valid():
			painter.call(self)
