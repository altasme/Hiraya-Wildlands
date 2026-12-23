# ART test harness for the production Town v2 renderer (TownArt), server-free: the same wiring WorldScene uses (a map canvas drawn by WorldArt, TownArt layers around it),
# with the Tamer placed by --at and walked by hand. No server, login or gameplay. Run: tools/art_capture.sh shot res://src/art_test/town_world.tscn OUT.png 20 -- --at=45,53 --tile=112 --nohud
# Keys: WASD / arrows walk (review only: any `.=eSsBf` map tile), H hides the text.
extends Control

const WALK := ".=eSsBf"
const STEP_MS := 260.0

var art: WorldArt
var town: TownArt
var cell := Vector2i(45, 53)
var tile := 112.0
var _map: Control
var _hud: Label
var _hud_on := true
var _t0 := 0
var _next_step_ms := 0.0
var _viewport := Vector2.ZERO                       # --viewport=WxH: lay the world out in a centred W×H box (phone aspect review; the rest is black)
var _plain := false                                # --plain: draw the unmodified placeholder world (WorldArt only), for before/after captures

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	for a in OS.get_cmdline_user_args():
		var s := str(a)
		if s.begins_with("--at="):
			var p := s.substr(5).split(",")
			cell = Vector2i(int(p[0]), int(p[1]))
		elif s.begins_with("--tile="):
			tile = clampf(float(s.substr(7)), 24.0, 224.0)
		elif s == "--nohud":
			_hud_on = false
		elif s.begins_with("--viewport="):
			var q := s.substr(11).split("x")
			_viewport = Vector2(float(q[0]), float(q[1]))
		elif s == "--plain":
			_plain = true
	art = WorldArt.load_default()
	_t0 = Time.get_ticks_msec()
	var root := Control.new()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.clip_contents = true
	if _viewport == Vector2.ZERO:
		root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	else:
		var full := get_viewport_rect().size
		root.position = ((full - _viewport) / 2.0).round()
		root.size = _viewport
	add_child(root)
	_map = Control.new()
	_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.clip_contents = true
	_map.draw.connect(_draw_map)
	root.add_child(_map)
	if not _plain:
		town = TownArt.attach(art, root, _map, func() -> Dictionary: return {"pos": cell, "tile": tile, "size": _map.size, "t0": _t0})
	_hud = Label.new()
	_hud.position = Vector2(12, 8)
	_hud.add_theme_color_override("font_color", Color(1, 1, 1, 0.95))
	_hud.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_hud.add_theme_constant_override("outline_size", 4)
	add_child(_hud)
	print("TOWN_WORLD at=%s tile=%d townart=%s art_ok=%s" % [cell, int(tile), str(town != null), str(art.ok)])

func _draw_map() -> void:                          # the same framing as WorldScene._draw_map
	var view := Vector2i(_odd(ceili(_map.size.x / tile) + 2), _odd(ceili(_map.size.y / tile) + 2))
	_map.draw_set_transform(_map.size / 2.0 - (Vector2(view / 2) + Vector2(0.5, 0.5)) * tile)
	art.draw(_map, cell, view, tile, Time.get_ticks_msec() - _t0, [], false)
	_map.draw_set_transform(Vector2.ZERO)

static func _odd(n: int) -> int:
	return n if n % 2 == 1 else n + 1

func _unhandled_key_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_H:
		_hud_on = not _hud_on

func _held() -> String:
	if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W): return "up"
	if Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S): return "down"
	if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A): return "left"
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D): return "right"
	return ""

func _process(_dt: float) -> void:
	var now := float(Time.get_ticks_msec())
	var dir := _held()
	art.set_input(dir, int(now))
	if dir != "" and now >= _next_step_ms:
		var d := {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}[dir] as Vector2i
		var to := cell + d
		var ch := "#" if town == null else town.letter(to.x, to.y)
		if WALK.contains(ch):
			cell = to
			_next_step_ms = now + STEP_MS
	if art.animating() or true:
		_map.queue_redraw()
	_hud.visible = _hud_on
	_hud.text = "TOWN V2 (ART review harness, not the game)   tile %d,%d   WASD walk, H hide text" % [cell.x, cell.y]
