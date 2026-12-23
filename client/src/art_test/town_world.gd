# ART test scene: Town v2 visual world-scene variant (director-approved 2026-12-23, "Proceed with Town v2 visual integration").
# Composition on DES's canonical map (data/town_test_map.json, layout v2): the real WorldArt layer (ENG, read-only reuse) draws the whole world as the base
# (habitats, landmarks, Tamer); over the town region the painted Town v2 ground (ART shader town_ground.gdshader, reused unchanged) replaces the placeholder ground;
# the Tamer Center, sign, lamps, edge overlays and decals are layered as in the approved Tamer Center test scene; the placeholder forest props (trees, bushes,
# rocks) from the art layer data are re-sorted with the painted objects so the town is ringed by the same forest as the live world; the west lane gets its
# forest-floor decals and one lamp per WEST_LANE_FOREST_TRANSITION_SPEC_v1.md. Presentation only: no collision, route, encounter or tile is changed; no ENG file is modified.
# Run: tools/art_capture.sh shot res://src/art_test/town_world.tscn OUT.png 30 -- --at=45,53 [--tile=112] [--nohud]      (arrow keys / WASD walk when run by hand)
extends Control

const REGION := Rect2i(10, 26, 60, 36)             # tiles drawn with the painted ground: west lane (x13..22) to the east edge of the approved town region, north to the cave road
const WEST_LAMP := Vector2(18.0, 45.55)            # tiles: the one approved lamp at the lane start (spec item 5)
const WALK := ".=eSsBf"                            # map letters the Tamer may stand on in this review scene (review only, NOT collision)
const DECAL_DIR := "res://assets/world/town/decals/"
const LANE_BAND := Rect2i(10, 40, 14, 10)          # west lane forest-floor decal band, tiles

var art: WorldArt
var rows: PackedStringArray = []
var cell := Vector2i(45, 53)
var _tile := 112.0
var _origin := Vector2.ZERO
var _tex: Dictionary = {}
var _layers: Dictionary = {}
var _props: Array = []                              # [feet_y_tiles, tex, rect_px(Rect2 in world px), id]
var _decals: Array = []                             # [tex, centre_px(Vector2), size_px(Vector2)]
var _frames: Dictionary = {}
var _hud: Label
var _hud_on := true
var _next_step_ms := 0.0
var _t0 := 0

func letter(x: int, y: int) -> String:
	if y < 0 or y >= rows.size() or x < 0 or x >= rows[y].length():
		return "#"
	return rows[y][x]

func paved(x: int, y: int) -> bool:
	if letter(x, y) == "C":
		return false
	return TownTest.PAVED.contains(letter(x, y)) or TownTest.APRON.has_point(Vector2i(x, y))

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	art = WorldArt.load_default()
	var m: Variant = JSON.parse_string(FileAccess.get_file_as_string(TownTest.MAP_PATH))
	for line in m.rows:
		rows.append(str(line))
	for a in OS.get_cmdline_user_args():
		var s := str(a)
		if s.begins_with("--at="):
			var p := s.substr(5).split(",")
			cell = Vector2i(int(p[0]), int(p[1]))
		elif s.begins_with("--tile="):
			_tile = clampf(float(s.substr(7)), 24.0, 224.0)
		elif s == "--nohud":
			_hud_on = false
	if not art.ok or rows.size() != 70:
		push_error("town_world: data missing")
		return
	for n in ["flank", "sidefringe", "shadow", "glow", "base_graded", "fringe", "over"]:
		_tex[n] = load(TownTest.DIR + "town_tamer_center__%s.png" % n) as Texture2D
	_tex["lamp"] = load(TownTest.DIR + "town_lamp__on.png") as Texture2D
	_tex["lamp_shadow"] = load(TownTest.DIR + "town_lamp__shadow.png") as Texture2D
	_tex["sign"] = load(TownTest.DIR + "town_tamer_center__sign.png") as Texture2D
	_tex["edge_west"] = load(TownTest.EDGE_WEST) as Texture2D
	_tex["edge_east"] = load(TownTest.EDGE_EAST) as Texture2D
	_tex["terrain"] = load(WorldArt.DIR + "world_ph__terrain_atlas.png") as Texture2D
	_tex["props"] = load(WorldArt.DIR + "world_ph__props_atlas.png") as Texture2D
	_load_props()
	_make_decals()
	_make_ground()
	for layer_name in ["base", "water", "edge", "decals", "glow", "sorted", "over"]:
		var l := _Layer.new()
		l.painter = Callable(self, "_paint_" + layer_name)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		if layer_name == "glow":
			var mt := CanvasItemMaterial.new()
			mt.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			l.material = mt
		_layers[layer_name] = l
	for n in ["base", "ground", "water", "edge", "decals", "glow", "sorted", "over"]:   # stacking order, bottom first
		add_child(_layers[n])
	_hud = Label.new()
	_hud.position = Vector2(12, 8)
	_hud.add_theme_color_override("font_color", Color(1, 1, 1, 0.95))
	_hud.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_hud.add_theme_constant_override("outline_size", 4)
	add_child(_hud)
	_t0 = Time.get_ticks_msec()
	print("TOWN_WORLD at=%s tile=%d region=%s props=%d decals=%d" % [cell, int(_tile), REGION, _props.size(), _decals.size()])

func _load_props() -> void:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(WorldArt.DATA_PATH))
	var frames: Dictionary = d.props_atlas.frames
	for p in d.props:
		var f: Dictionary = frames.get(p.id, {})
		if f.is_empty():
			continue
		var tx := int(floorf(float(p.x) / 64.0))
		var ty := int(floorf(float(p.y) / 64.0))
		if not REGION.has_point(Vector2i(tx, ty)):
			continue
		var tx2 := int(floorf((float(p.x) - 26.0) / 64.0))   # trunk footprint: a tree whose trunk touches paving or the building body is not drawn
		var tx3 := int(floorf((float(p.x) + 26.0) / 64.0))
		if letter(tx, ty) == "C" or paved(tx, ty) or paved(tx2, ty) or paved(tx3, ty):
			continue
		if LANE_BAND.has_point(Vector2i(tx, ty)) and _crown_over_lane(float(p.x), float(p.y), f):
			continue                                          # spec item 4: no canopy over the lane or its 1 tile margin (ART moves nothing in data; the sprite is simply not drawn in this variant)
		var an: Array = f.anchor
		var r := Rect2(float(p.x) - float(an[0]), float(p.y) - float(an[1]), float(f.w), float(f.h))
		_props.append([float(p.y) / 64.0, Rect2(float(f.x), float(f.y), float(f.w), float(f.h)), r])

## True when a tall prop standing south of the lane (or on its margin) would cover paving of the west lane with its crown. Crown = upper part of the sprite.
func _crown_over_lane(px: float, py: float, f: Dictionary) -> bool:
	if int(f.h) < 160:
		return false                                          # bushes, rocks: low, they may sit beside the lane
	var crown := Rect2(px - 0.5 * float(f.w), py - 0.93 * float(f.h), float(f.w), 0.55 * float(f.h))
	for y in range(LANE_BAND.position.y, LANE_BAND.end.y):
		for x in range(LANE_BAND.position.x, LANE_BAND.end.x):
			if letter(x, y) == "=" and py > float(y + 1) * 64.0 - 8.0 - 64.0 and crown.intersects(Rect2(float(x) * 64.0 - 64.0, float(y) * 64.0 - 64.0, 192.0, 192.0)):
				return true                                       # paving tile grown by 1 tile each side (the clear margin)
	return false

## West lane forest floor (spec item 3): leaf, twig, moss and stone decals on forest floor cells, none within 1 tile of the lane centreline (y=46) or on paving.
func _make_decals() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261225
	var kinds := {"leaf": 0.19, "twig": 0.09, "moss": 0.12, "stone": 0.035}
	var texs: Dictionary = {}
	for k in kinds:
		texs[k] = []
		for i in 6:
			var path := DECAL_DIR + "town_decal__%s_%02d.png" % [k, i]
			if ResourceLoader.exists(path):
				texs[k].append(load(path))
	for y in range(LANE_BAND.position.y, LANE_BAND.end.y):
		for x in range(LANE_BAND.position.x, LANE_BAND.end.x):
			if letter(x, y) != "f" or paved(x, y) or absi(y - 46) < 2 and x >= 15:
				continue
			for k in kinds:
				if (texs[k] as Array).is_empty() or rng.randf() > float(kinds[k]) * (1.15 if x < 15 else 1.0):
					continue
				var t: Texture2D = (texs[k] as Array)[rng.randi() % (texs[k] as Array).size()]
				var w := rng.randf_range(0.35, 0.6) * 64.0
				var sz := Vector2(w, w * float(t.get_height()) / float(t.get_width()))
				_decals.append([t, (Vector2(x, y) + Vector2(rng.randf(), rng.randf())) * 64.0, sz])

func _make_ground() -> void:
	var idx: Variant = JSON.parse_string(FileAccess.get_file_as_string(TownTest.INDEX_PATH))
	var cells := Image.create_empty(REGION.size.x, REGION.size.y, false, Image.FORMAT_RGBA8)
	for y in REGION.size.y:
		for x in REGION.size.x:
			var wx := REGION.position.x + x
			var wy := REGION.position.y + y
			if paved(wx, wy):
				var e: Dictionary = idx.index[str(TownTest.autotile_case(Callable(self, "paved"), wx, wy))]
				cells.set_pixel(x, y, Color8(int(e.col), int(e.row), 255, 255))
	var soft := FastNoiseLite.new()
	soft.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	soft.frequency = 0.06
	soft.seed = 11
	var edge := FastNoiseLite.new()
	edge.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	edge.frequency = 0.045
	edge.seed = 31
	var sm := ShaderMaterial.new()
	sm.shader = load("res://src/world/town_ground.gdshader") as Shader
	sm.set_shader_parameter("grass_a", load(TownTest.GROUND + "town_ground__grass_a.png"))
	sm.set_shader_parameter("grass_b", load(TownTest.GROUND + "town_ground__grass_b.png"))
	sm.set_shader_parameter("paver", load(TownTest.GROUND + "town_ground__paver_a.png"))
	sm.set_shader_parameter("mask_atlas", load(TownTest.GROUND + "town_ground__road_mask.png"))
	sm.set_shader_parameter("kerb_atlas", load(TownTest.GROUND + "town_ground__road_kerb.png"))
	sm.set_shader_parameter("cells", ImageTexture.create_from_image(cells))
	sm.set_shader_parameter("soft_noise", ImageTexture.create_from_image(soft.get_seamless_image(64, 64)))
	sm.set_shader_parameter("edge_noise", ImageTexture.create_from_image(_two_channel(edge)))
	sm.set_shader_parameter("origin", Vector2(REGION.position))
	sm.set_shader_parameter("region_size", Vector2(REGION.size))
	var g := ColorRect.new()
	g.name = "Ground"
	g.material = sm
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layers["ground"] = g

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

func _unhandled_key_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_H:
		_hud_on = not _hud_on

func _held() -> String:
	if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W): return "up"
	if Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S): return "down"
	if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A): return "left"
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D): return "right"
	return ""

func _process(dt: float) -> void:
	var now := float(Time.get_ticks_msec())
	var dir := _held()
	art.set_input(dir, int(now))
	if dir != "" and now >= _next_step_ms:
		var to: Vector2i = cell + (TownTest.DIRS[dir] as Vector2i)
		if WALK.contains(letter(to.x, to.y)) and not _on_body(to):
			cell = to
			_next_step_ms = now + TownTest.STEP_MS
	art.tamer_update(cell, now)
	var s := _tile / TownTest.T
	_origin = (art.tamer_pos() + Vector2(0.5, 0.5)) * TownTest.T - size * 0.5 / s
	var g := _layers["ground"] as ColorRect
	g.position = (Vector2(REGION.position) * TownTest.T - _origin) * s
	g.size = Vector2(REGION.size) * TownTest.T * s
	for l in _layers.values():
		if l is _Layer:
			l.queue_redraw()
	_hud.visible = _hud_on
	_hud.text = "TOWN V2 VISUAL VARIANT (ART review, not the game)   tile %d,%d   WASD walk, H hide text" % [cell.x, cell.y]

func _on_body(p: Vector2i) -> bool:
	return letter(p.x, p.y) == "C"

func _to_screen(world_px: Vector2) -> Vector2:
	return (world_px - _origin) * (_tile / TownTest.T)

func _paint_base(c: CanvasItem) -> void:
	var view := Vector2i(_odd(ceili(size.x / _tile) + 2), _odd(ceili(size.y / _tile) + 2))
	c.draw_set_transform(size / 2.0 - (Vector2(view / 2) + Vector2(0.5, 0.5)) * _tile)
	art.draw(c, cell, view, _tile, Time.get_ticks_msec() - _t0, [], false)

static func _odd(n: int) -> int:
	return n if n % 2 == 1 else n + 1

func _draw_layer(c: CanvasItem, layer: String, offset: Vector2) -> void:
	var t: Texture2D = _tex[layer]
	var k := TownTest.T / TownTest.SPRITE_PX_PER_TILE
	var pos := TownTest.BASE_TOPLEFT * TownTest.T + offset * k
	c.draw_texture_rect(t, Rect2(_to_screen(pos), Vector2(t.get_size()) * k * (_tile / TownTest.T)), false)

## Water stays water: the painted ground covers the whole region, so the placeholder water cells (art layer ground index 0..3, animated loop) are drawn back over it.
func _paint_water(c: CanvasItem) -> void:
	var tex: Texture2D = _tex["terrain"]
	var frame := int(float(Time.get_ticks_msec() - _t0) / 1000.0 * WorldArt.WATER_FPS) & 3
	var k := _tile / TownTest.T
	var first := Vector2i(floori(_origin.x / TownTest.T), floori(_origin.y / TownTest.T))
	for y in range(first.y, first.y + ceili(size.y / _tile) + 2):
		for x in range(first.x, first.x + ceili(size.x / _tile) + 2):
			if not REGION.has_point(Vector2i(x, y)):
				continue
			var idx := art.ground_index(x, y)
			if idx < 0 or idx >= 4:
				continue
			idx = (idx + frame) & 3
			var src := Rect2((idx % WorldArt.GROUND_COLUMNS) * 68 + 2, (idx / WorldArt.GROUND_COLUMNS) * 68 + 2, 64, 64)
			c.draw_texture_rect_region(tex, Rect2(_to_screen(Vector2(x, y) * TownTest.T), Vector2(_tile + 0.6, _tile + 0.6)), src)

func _paint_edge(c: CanvasItem) -> void:
	var k := _tile / TownTest.T
	for n in ["edge_west", "edge_east"]:
		var t: Texture2D = _tex[n]
		var tile0: Vector2 = TownTest.EDGE_WEST_TILE if n == "edge_west" else TownTest.EDGE_EAST_TILE
		c.draw_texture_rect(t, Rect2(_to_screen(tile0 * TownTest.T), Vector2(t.get_size()) * k), false, TownTest.EDGE_MODULATE)

func _paint_decals(c: CanvasItem) -> void:
	var k := _tile / TownTest.T
	for d in _decals:
		var sz: Vector2 = d[2]
		c.draw_texture_rect(d[0], Rect2(_to_screen(d[1]) - sz * k * 0.5, sz * k), false)
	for l in _lamps():
		var st: Texture2D = _tex["lamp_shadow"]
		var sc := TownTest.LAMP_TILES_TALL * TownTest.T / (_tex["lamp"] as Texture2D).get_size().y
		c.draw_texture_rect(st, Rect2(_to_screen((l as Vector2) * TownTest.T + TownTest.LAMP_SHADOW_OFFSET * sc), st.get_size() * sc * k), false)
	_draw_layer(c, "flank", TownTest.OFFSETS.flank)
	_draw_layer(c, "sidefringe", TownTest.OFFSETS.sidefringe)
	_draw_layer(c, "shadow", TownTest.OFFSETS.shadow)

func _lamps() -> Array:
	var l: Array = (TownTest.LAMPS as Array).duplicate()
	l.append(WEST_LAMP)
	return l

func _paint_glow(c: CanvasItem) -> void:
	_draw_layer(c, "glow", TownTest.OFFSETS.glow)

func _paint_sorted(c: CanvasItem) -> void:
	var k := _tile / TownTest.T
	var items: Array = [[TownTest.SORT_Y, "base"], [TownTest.SORT_Y + 0.5 / TownTest.T, "sign"], [TownTest.SORT_Y + 1.0 / TownTest.T, "fringe"], [art.tamer_pos().y + 0.5, "tamer"]]
	for l in _lamps():
		items.append([(l as Vector2).y, "lamp", l])
	var view_rect := Rect2(_origin - Vector2(256, 256), size / k + Vector2(512, 512))
	for p in _props:
		if (p[2] as Rect2).intersects(view_rect):
			items.append([p[0], "prop", p])
	items.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	for it in items:
		match str(it[1]):
			"base": _draw_layer(c, "base_graded", TownTest.OFFSETS.base)
			"sign": _draw_layer(c, "sign", TownTest.SIGN_OFFSET)
			"fringe": _draw_layer(c, "fringe", TownTest.OFFSETS.fringe)
			"tamer": art.tamer_draw(c, _origin, k, float(Time.get_ticks_msec()))
			"lamp":
				var t: Texture2D = _tex["lamp"]
				var sc := TownTest.LAMP_TILES_TALL * TownTest.T / t.get_size().y
				var foot: Vector2 = (it[2] as Vector2) * TownTest.T
				c.draw_texture_rect(t, Rect2(_to_screen(foot - TownTest.LAMP_BASE_PX * sc), t.get_size() * sc * k), false)
			"prop":
				var p: Array = it[2]
				c.draw_texture_rect_region(_tex["props"], Rect2(_to_screen((p[2] as Rect2).position), (p[2] as Rect2).size * k), p[1] as Rect2)

func _paint_over(c: CanvasItem) -> void:
	_draw_layer(c, "over", TownTest.OFFSETS.over)

class _Layer extends Control:
	var painter: Callable
	func _draw() -> void:
		if painter.is_valid():
			painter.call(self)
