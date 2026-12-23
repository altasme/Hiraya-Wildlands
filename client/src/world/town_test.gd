# Tamer Center test scene (D-ENG-079, R-ART-063): ART's approved Tamer Center layers and lamps running in Godot on ART's E1 ground, with the animated
# Tamer walking around it. A review scene, not the game world: the collision here is the building body from DES's layout-v2 cover (client-side copy, not the server's), nothing talks to the server,
# and trees/props are not drawn. Open it with `?scene=town_test` in the web build or `-- --town-test` on desktop.
# Layer stack (BUILDING_INTEGRATION_STANDARD_v1): ground, flank + side fringe + shadow decals, additive glow, y-sorted {base, fringe, lamps, Tamer}, overhead.
class_name TownTest
extends Control

const DIR := "res://assets/world/town/"
const GROUND := "res://assets/world/town/ground/"
const MAP_PATH := "res://data/town_test_map.json"
const COVER_PATH := "res://data/town_test_cover.json"
const INDEX_PATH := "res://data/town_road_autotile_index.json"
const T := 64.0                                    # world pixels per tile (the logic space the art layer uses)
const SPRITE_PX_PER_TILE := 100.07                 # the Tamer Center sprite's native px per tile (phase_a_manifest); draw scale for 64 px = 0.6395
const BASE_TOPLEFT := Vector2(38.65, 41.3)         # tiles
const SORT_Y := 50.0                               # base sort origin (bottom centre), tiles
const LAMPS := [Vector2(39.0, 52.6), Vector2(52.3, 52.7)]   # tiles (ART)
const LAMP_TILES_TALL := 3.0                       # ESTIMATE from ART's preview; tune against the Tamer
const LAMP_BASE_PX := Vector2(61.0, 591.0)         # the lamp's base centre in its 215x594 image
const OFFSETS := {"flank": Vector2(-60, 0), "sidefringe": Vector2(-60, 0), "shadow": Vector2(-90, 771), "glow": Vector2(-90, 846), "base": Vector2(0, 0), "fringe": Vector2(0, 816), "over": Vector2(0, 0)}
const REGION := Rect2i(26, 34, 44, 28)             # tiles drawn (ground is a GPU shader over this rectangle)
const MARGIN := Vector2i(10, 6)                    # the Tamer stays this far from the region edge so the void is never on screen
const APRON := Rect2i(37, 48, 17, 8)               # x37-53, y48-55: plaza paving to the foundation (R-ART-064 b)
const PAVED := ".=eSsB"
const START := Vector2i(46, 53)
const STEP_MS := 260.0
const ENTRANCE := Vector2i(45, 50)                 # DES entrance (layout v2, D-DES-078): the painted door centre is at about x 45.5
const SIGN_OFFSET := Vector2(443, 541)             # base px of the sign's top-left (ART, H-ART-0178); drawn right after the base
const LAMP_SHADOW_OFFSET := Vector2(-4, -4)        # lamp contact shadow: decal px from the lamp's base centre (ART)
const DECAL_CLASSES := {"flower": 0.42, "clover": 0.40, "tuft": 0.30, "kerbtuft": 0.26}   # decal width in tiles (ART scatter rules, BUILDING_INTEGRATION_STANDARD_v1)
const DECAL_COUNTS := {"flower": 5, "clover": 4, "tuft": 8, "kerbtuft": 6}
const DECAL_SEED := 20261223
const KEYS := {KEY_UP: "up", KEY_W: "up", KEY_DOWN: "down", KEY_S: "down", KEY_LEFT: "left", KEY_A: "left", KEY_RIGHT: "right", KEY_D: "right"}
const DIRS := {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}

var art: WorldArt
var rows: PackedStringArray = []
var body: Dictionary = {}                          # "x,y" -> true: tiles of the building body (letter C) that the layout-v2 cover blocks
var trees: Dictionary = {}                         # "x,y" -> true: other cover tiles (trees, rocks, water): NOT enforced here, shown by the overlay
var cell := START
var _decals: Array = []                            # [Texture2D, world px centre (Vector2), width px]: seeded ground scatter, built once
var _next_step_ms := 0.0
var _anim := ""                                    # review script (animation correction, H-ENG-0104): "" = play by hand, "inplace" | "dirs" | "idle"
var _clock_ms := 0.0                               # script clock, advances by the frame delta so a fixed-fps movie capture runs at game speed
var _script: Array = []                            # [dir, count]: hold `dir` for `count` steps; dir "" = stand for `count` ms
var _script_i := 0
var _script_left := 0.0
var _script_dir := ""
var _preview_phase := 0.0
var _script_cell := Vector2i(-1, -1)
var _script_started := false
var _tex: Dictionary = {}
var _layers: Dictionary = {}
var _hud: Label
var _overlay_on := false
var _over_on := true
var _hud_on := true
var _view_17x9 := false
var _frame_ms := 0.0
var _tile := 64.0
var _origin := Vector2.ZERO

## True when this scene was asked for (web: ?scene=town_test; desktop: -- --town-test).
static func requested() -> bool:
	if OS.has_feature("web"):
		return str(JavaScriptBridge.eval("new URLSearchParams(window.location.search).get('scene') || ''")) == "town_test"
	return OS.get_cmdline_user_args().has("--town-test")

## Review script requested (web: &anim=inplace|dirs|idle; desktop: --anim=<name>), or "".
static func anim_requested() -> String:
	if OS.has_feature("web"):
		return str(JavaScriptBridge.eval("new URLSearchParams(window.location.search).get('anim') || ''"))
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--anim="):
			return str(a).substr(7)
	return ""

func _now_ms() -> float:
	return _clock_ms if _anim != "" else float(Time.get_ticks_msec())

## The 47-case road autotile number of a cell: 8-neighbour bitmask, a diagonal counts only when both its cardinal neighbours are set (ART's e1_lib.canon).
static func autotile_case(paved: Callable, x: int, y: int) -> int:
	var m := 0
	var offs := {1: Vector2i(0, -1), 2: Vector2i(1, -1), 4: Vector2i(1, 0), 8: Vector2i(1, 1), 16: Vector2i(0, 1), 32: Vector2i(-1, 1), 64: Vector2i(-1, 0), 128: Vector2i(-1, -1)}
	for bit in offs:
		var o: Vector2i = offs[bit]
		if bool(paved.call(x + o.x, y + o.y)):
			m |= int(bit)
	if not (m & 1 and m & 4): m &= ~2
	if not (m & 4 and m & 16): m &= ~8
	if not (m & 16 and m & 64): m &= ~32
	if not (m & 64 and m & 1): m &= ~128
	return m

func letter(x: int, y: int) -> String:
	if y < 0 or y >= rows.size() or x < 0 or x >= rows[y].length():
		return "#"
	return rows[y][x]

## Paved ground: the map's road/plaza letters plus the apron up to the foundation (the building's own tiles are not paving).
func paved(x: int, y: int) -> bool:
	if letter(x, y) == "C":
		return false
	return PAVED.contains(letter(x, y)) or APRON.has_point(Vector2i(x, y))

## Can the Tamer stand on this tile? Inside the walk bounds and not on the building body (the cover's C tiles).
func walkable(p: Vector2i) -> bool:
	var inner := Rect2i(REGION.position + MARGIN, REGION.size - MARGIN * 2)
	return inner.has_point(p) and not body.has("%d,%d" % [p.x, p.y])

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	art = WorldArt.load_default()
	_anim = anim_requested()
	if not _load_data():
		push_error("town test: data missing")
		return
	for n in ["flank", "sidefringe", "shadow", "glow", "base_graded", "fringe", "over"]:
		_tex[n] = load(DIR + "town_tamer_center__%s.png" % n) as Texture2D
	_tex["lamp"] = load(DIR + "town_lamp__on.png") as Texture2D
	_tex["lamp_shadow"] = load(DIR + "town_lamp__shadow.png") as Texture2D
	_tex["sign"] = load(DIR + "town_tamer_center__sign.png") as Texture2D
	_scatter_decals()
	_make_ground()
	var sequence := ["decals", "glow", "sorted", "over", "debug"]
	for layer_name in sequence:
		var l := _Layer.new()
		l.painter = Callable(self, "_paint_" + layer_name)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		if layer_name == "glow":
			var m := CanvasItemMaterial.new()
			m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			l.material = m
		add_child(l)
		_layers[layer_name] = l
	_hud = Label.new()
	_hud.position = Vector2(12, 8)
	_hud.add_theme_color_override("font_color", Color(1, 1, 1, 0.95))
	_hud.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_hud.add_theme_constant_override("outline_size", 4)
	add_child(_hud)
	set_process(true)

func _load_data() -> bool:
	var f := FileAccess.open(MAP_PATH, FileAccess.READ)
	if f == null:
		return false
	var m: Variant = JSON.parse_string(f.get_as_text())
	for line in m.rows:
		rows.append(str(line))
	var c := FileAccess.open(COVER_PATH, FileAccess.READ)
	if c == null or rows.size() != 70:
		return false
	var d: Variant = JSON.parse_string(c.get_as_text())
	for r in d.blocked_cover:
		for y in range(int(r[1]), int(r[1]) + int(r[3])):
			for x in range(int(r[0]), int(r[0]) + int(r[2])):
				if letter(x, y) == "C":
					body["%d,%d" % [x, y]] = true
				else:
					trees["%d,%d" % [x, y]] = true
	return art.ok and not body.is_empty()

## Seeded ground scatter from ART's 46 decal sprites (rules: BUILDING_INTEGRATION_STANDARD_v1): flowers and clover in loose patches and tufts on open grass at least two tiles
## from paving; kerb tufts on the grass side of paving edges; none on paving or under the building. Forest-floor classes (leaves, twigs, moss) and stones are not used here: the
## scene window has no forest floor or earth path.
func _scatter_decals() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = DECAL_SEED
	var textures := {}
	for cls in DECAL_CLASSES:
		textures[cls] = []
		for i in DECAL_COUNTS[cls]:
			textures[cls].append(load(DIR + "decals/town_decal__%s_%02d.png" % [cls, i]) as Texture2D)
	for ty in range(REGION.position.y, REGION.end.y):
		for tx in range(REGION.position.x, REGION.end.x):
			if paved(tx, ty) or letter(tx, ty) == "C":
				continue
			var near_paving := false
			var dist2 := false
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					if paved(tx + dx, ty + dy):
						dist2 = true
						if absi(dx) <= 1 and absi(dy) <= 1:
							near_paving = true
			var roll := rng.randf()
			var cls := ""
			if near_paving:
				if (paved(tx + 1, ty) or paved(tx - 1, ty) or paved(tx, ty + 1) or paved(tx, ty - 1)) and roll < 0.34:
					cls = "kerbtuft"
			elif not dist2:
				if roll < 0.025: cls = "flower"
				elif roll < 0.05: cls = "clover"
				elif roll < 0.15: cls = "tuft"
			if cls == "":
				continue
			var list: Array = textures[cls]
			var tex: Texture2D = list[rng.randi() % list.size()]
			_decals.append([tex, (Vector2(tx, ty) + Vector2(rng.randf_range(0.15, 0.85), rng.randf_range(0.15, 0.85))) * T, float(DECAL_CLASSES[cls]) * T])

func _make_ground() -> void:
	var idx: Variant = JSON.parse_string(FileAccess.get_file_as_string(INDEX_PATH))
	var cells := Image.create_empty(REGION.size.x, REGION.size.y, false, Image.FORMAT_RGBA8)
	for y in REGION.size.y:
		for x in REGION.size.x:
			var wx := REGION.position.x + x
			var wy := REGION.position.y + y
			if paved(wx, wy):
				var e: Dictionary = idx.index[str(autotile_case(paved, wx, wy))]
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
	sm.set_shader_parameter("grass_a", load(GROUND + "town_ground__grass_a.png"))
	sm.set_shader_parameter("grass_b", load(GROUND + "town_ground__grass_b.png"))
	sm.set_shader_parameter("paver", load(GROUND + "town_ground__paver_a.png"))
	sm.set_shader_parameter("mask_atlas", load(GROUND + "town_ground__road_mask.png"))
	sm.set_shader_parameter("kerb_atlas", load(GROUND + "town_ground__road_kerb.png"))
	sm.set_shader_parameter("cells", ImageTexture.create_from_image(cells))
	sm.set_shader_parameter("soft_noise", ImageTexture.create_from_image(soft.get_seamless_image(64, 64)))
	sm.set_shader_parameter("edge_noise", ImageTexture.create_from_image(_two_channel(edge)))
	sm.set_shader_parameter("origin", Vector2(REGION.position))
	sm.set_shader_parameter("region_size", Vector2(REGION.size))
	var g := ColorRect.new()
	g.name = "Ground"
	g.material = sm
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(g)
	_layers["ground"] = g

## Two decorrelated noise fields in the red and green channels (the edge warp needs an x and a y offset).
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

## Scripted review input. "dirs": every supported direction, turning while held and stopping between legs; "idle": idle, walk, stop, idle; "inplace": the walk cycle in place, close up,
## one direction at a time at the live step cadence (one tile per STEP_MS) then the idle pose.
func _run_script(dt: float) -> void:
	if _anim == "inplace":
		_preview_phase += dt
		var seg := 3.0                                   # seconds per direction: 2 s walking, 1 s idle
		var i := int(_preview_phase / seg) % 4
		var within := fmod(_preview_phase, seg)
		art.tamer_preview(["down", "left", "up", "right"][i], within < 2.0, dt)
		return
	if _script.is_empty():
		_script = [["", 1200], ["right", 4], ["", 1500], ["down", 3], ["", 1500]] if _anim == "idle" else [
			["", 600], ["right", 5], ["", 500], ["down", 2], ["", 500], ["left", 8], ["", 500], ["up", 4], ["", 500], ["right", 6], ["", 500], ["down", 3], ["", 800],
			["up", 3], ["left", 2], ["down", 1], ["right", 2], ["up", 1], ["", 1000]]          # last legs: direction changes while a key is held down
		_script_left = -1.0
	if _script_i >= _script.size():
		_script_dir = ""
		return
	var leg: Array = _script[_script_i]
	if str(leg[0]) == "":
		_script_dir = ""
		if _script_left < 0.0:
			_script_left = float(leg[1])
		_script_left -= dt * 1000.0
		if _script_left <= 0.0:
			_script_i += 1
			_script_left = -1.0
	else:
		_script_dir = str(leg[0])
		if _script_left < 0.0:
			_script_left = float(leg[1])
		if cell != _script_cell:
			_script_cell = cell
			if _script_started:
				_script_left -= 1.0
		_script_started = true
		if _script_left <= 0.0:
			_script_i += 1
			_script_left = -1.0
			_script_started = false

func _unhandled_key_input(e: InputEvent) -> void:
	var k := e as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	match k.keycode:
		KEY_C: _overlay_on = not _overlay_on
		KEY_O: _over_on = not _over_on
		KEY_H: _hud_on = not _hud_on
		KEY_V: _view_17x9 = not _view_17x9                     # ART's review view: 17 x 9 tiles visible

func _held() -> String:
	if _anim != "":
		return _script_dir
	for key in KEYS:
		if Input.is_key_pressed(key):
			return KEYS[key]
	return ""

func _process(dt: float) -> void:
	if _anim != "":
		_clock_ms += dt * 1000.0
		_run_script(dt)
	var now := _now_ms()
	_frame_ms = lerpf(_frame_ms, dt * 1000.0, 0.1)
	var dir := _held()
	art.set_input(dir, int(now))
	if dir != "" and now >= _next_step_ms:
		var to: Vector2i = cell + DIRS[dir]
		if walkable(to):
			cell = to
			_next_step_ms = now + STEP_MS
	art.tamer_update(cell, now)
	_tile = 224.0 if _anim == "inplace" else clampf(floorf(minf(size.x / 17.0, size.y / 9.0)), 24.0, 160.0) if _view_17x9 else clampf(roundf(size.y / 11.25), 40.0, 160.0)
	var s := _tile / T
	var fp := art.tamer_pos()
	_origin = (fp + Vector2(0.5, 0.5)) * T - size * 0.5 / s
	var g := _layers["ground"] as ColorRect
	g.position = (Vector2(REGION.position) * T - _origin) * s
	g.size = Vector2(REGION.size) * T * s
	for l in _layers.values():
		if l is _Layer:
			l.queue_redraw()
	_hud.visible = _hud_on
	_hud.text = "TAMER CENTER TEST SCENE (review, not the game)   tile %d,%d   %d fps  %.1f ms  tex %.0f MB  draws %d\n%s" % [cell.x, cell.y, Engine.get_frames_per_second(), _frame_ms, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), ("pose: " + art.tamer_pose() + ("   [review script: %s]" % _anim if _anim != "" else "")) if _anim != "" else "Arrows/WASD walk   C collision   O overhead layer   V 17x9 view   H hide this text"]

func _to_screen(world_px: Vector2) -> Vector2:
	return (world_px - _origin) * (_tile / T)

## Draws one layer image: `top_left_px` is the layer's offset in sprite pixels from the base's top-left.
func _draw_layer(canvas: CanvasItem, layer: String, offset: Vector2) -> void:
	var t: Texture2D = _tex[layer]
	var k := T / SPRITE_PX_PER_TILE
	var pos := BASE_TOPLEFT * T + offset * k
	canvas.draw_texture_rect(t, Rect2(_to_screen(pos), Vector2(t.get_size()) * k * (_tile / T)), false)

func _paint_decals(c: CanvasItem) -> void:
	var view := Rect2(Vector2.ZERO, size).grow(80.0)
	var k := _tile / T
	for d in _decals:
		var tex: Texture2D = d[0]
		var w: float = d[2]
		var h := w * tex.get_size().y / tex.get_size().x
		var tl := _to_screen((d[1] as Vector2) - Vector2(w, h) * 0.5)
		if view.has_point(tl):
			c.draw_texture_rect(tex, Rect2(tl, Vector2(w, h) * k), false)
	for l in LAMPS:                                                      # lamp contact shadows, under the lamps and under the characters
		var st: Texture2D = _tex["lamp_shadow"]
		var sc := LAMP_TILES_TALL * T / (_tex["lamp"] as Texture2D).get_size().y
		c.draw_texture_rect(st, Rect2(_to_screen((l as Vector2) * T + LAMP_SHADOW_OFFSET * sc), st.get_size() * sc * k), false)
	_draw_layer(c, "flank", OFFSETS.flank)
	_draw_layer(c, "sidefringe", OFFSETS.sidefringe)
	_draw_layer(c, "shadow", OFFSETS.shadow)

func _paint_glow(c: CanvasItem) -> void:
	_draw_layer(c, "glow", OFFSETS.glow)

func _paint_sorted(c: CanvasItem) -> void:
	var items: Array = [[SORT_Y, "base"], [SORT_Y + 0.5 / T, "sign"], [SORT_Y + 1.0 / T, "fringe"], [art.tamer_pos().y + 0.5, "tamer"]]
	for l in LAMPS:
		items.append([(l as Vector2).y, "lamp", l])
	items.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	for it in items:
		match str(it[1]):
			"base": _draw_layer(c, "base_graded", OFFSETS.base)
			"sign": _draw_layer(c, "sign", SIGN_OFFSET)
			"fringe": _draw_layer(c, "fringe", OFFSETS.fringe)
			"tamer": art.tamer_draw(c, _origin, _tile / T, _now_ms())
			"lamp":
				var t: Texture2D = _tex["lamp"]
				var sc := LAMP_TILES_TALL * T / t.get_size().y
				var foot: Vector2 = (it[2] as Vector2) * T
				c.draw_texture_rect(t, Rect2(_to_screen(foot - LAMP_BASE_PX * sc), t.get_size() * sc * (_tile / T)), false)

func _paint_over(c: CanvasItem) -> void:
	if _over_on:
		_draw_layer(c, "over", OFFSETS.over)

func _paint_debug(c: CanvasItem) -> void:
	if not _overlay_on:
		return
	var s := _tile
	var inner := Rect2i(REGION.position + MARGIN, REGION.size - MARGIN * 2)
	for key in trees:
		var p := (key as String).split(",")
		var r := Rect2(_to_screen(Vector2(int(p[0]), int(p[1])) * T), Vector2(s, s))
		if r.intersects(Rect2(Vector2.ZERO, size)):
			c.draw_rect(r, Color(0.9, 0.7, 0.1, 0.22), true)
	for key in body:
		var p := (key as String).split(",")
		var r := Rect2(_to_screen(Vector2(int(p[0]), int(p[1])) * T), Vector2(s, s))
		if r.intersects(Rect2(Vector2.ZERO, size)):
			c.draw_rect(r, Color(0.9, 0.1, 0.1, 0.35), true)
			c.draw_rect(r, Color(0.9, 0.1, 0.1, 0.7), false, 1.0)
	var e := Rect2(_to_screen(Vector2(ENTRANCE) * T), Vector2(s, s))
	c.draw_rect(e, Color(0.1, 0.9, 0.3, 0.9), false, 3.0)
	var door := _to_screen(BASE_TOPLEFT * T + Vector2(674.0, 836.0) * (T / SPRITE_PX_PER_TILE))
	c.draw_circle(door, 6.0, Color(0.2, 0.6, 1.0, 0.95))
	c.draw_rect(Rect2(_to_screen(Vector2(inner.position) * T), Vector2(inner.size) * s), Color(1, 1, 1, 0.25), false, 1.0)

class _Layer extends Control:
	var painter: Callable
	func _draw() -> void:
		if painter.is_valid():
			painter.call(self)
