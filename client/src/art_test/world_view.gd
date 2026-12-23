# ART test scene (T1, director-approved 2026-12-23): server-free world view. Draws ENG's real placeholder/painted world layer (WorldArt, read-only reuse)
# centred on a tile, with the Tamer standing there, exactly as world_scene.gd frames it. No server, login, input or gameplay; ENG files are not modified.
# Run: tools/art_capture.sh shot res://src/art_test/world_view.tscn OUT.png 30 -- --at=40,18 [--tile=112] [--gate=open]
# Notes: the world is 96 x 70 tiles. --tile is screen px per tile (112 gives about the 17 x 9 tile view at 1920 x 1080). Dev only; never shipped as gameplay.
extends Node2D

var _art: WorldArt
var _at := Vector2i(45, 52)
var _tile := 112
var _gate_open := false
var _t0 := 0

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var s := str(a)
		if s.begins_with("--at="):
			var p := s.substr(5).split(",")
			if p.size() == 2:
				_at = Vector2i(int(p[0]), int(p[1]))
		elif s.begins_with("--tile="):
			_tile = maxi(16, int(s.substr(7)))
		elif s == "--gate=open":
			_gate_open = true
	_art = WorldArt.load_default()
	_t0 = Time.get_ticks_msec()
	if _art == null or not _art.ok:
		push_error("world_view: WorldArt did not load (ART layer data or atlases missing)")
	print("WORLD_VIEW at=%s tile=%d ok=%s" % [_at, _tile, str(_art != null and _art.ok)])

func _process(_dt: float) -> void:
	queue_redraw()

func _draw() -> void:
	if _art == null or not _art.ok:
		return
	var size := get_viewport_rect().size
	var view := Vector2i(_odd(ceili(size.x / float(_tile)) + 2), _odd(ceili(size.y / float(_tile)) + 2))
	var shift := size / 2.0 - (Vector2(view / 2) + Vector2(0.5, 0.5)) * float(_tile)   # same framing as WorldScene._draw_map: the centre tile is the window centre
	draw_set_transform(shift)
	_art.draw(self, _at, view, float(_tile), Time.get_ticks_msec() - _t0, [], _gate_open)

static func _odd(n: int) -> int:
	return n if n % 2 == 1 else n + 1
