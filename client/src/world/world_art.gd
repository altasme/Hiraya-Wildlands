# ENG: draws ART's placeholder (PH_) overworld (R-ART-043, D-ART-074) in the world scene: ground tiles (water animated), feathered overlays, flat decals, then y-sorted props, landmarks and
# characters, in the draw order the art layer file gives. Presentation only: the server still owns positions, collision, encounters and flags; this class never decides anything.
# Data: res://data/world_ph__art_layer_v2.json is a copy of documentation/art/overworld/placeholder_world_v2/world_ph__art_layer_v2.json (the validator allows no .json under
# client/assets, and the export needs it under an include filter). Placeholders are replaced later keeping ids, sizes and anchors, so nothing here names a placeholder look.
class_name WorldArt
extends RefCounted

const DATA_PATH := "res://data/world_ph__art_layer_v2.json"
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
## Animated Tamer (ART placeholder sheet, H-ART-0126, wired by ART at the director's request): 14 columns (idle x6, walk x8) x 4 rows (down, up, left, right), frame 96 x 144, feet pivot (48,128).
## Presentation only: the server still decides every step; this only slides the picture from the old tile to the new one and picks the frame.
const TAMER_FILE := "world_ph__tamer_sheet_v3.png"      # ART v3 sheet (front/back v5 knees, side v4): 16 columns, idle 0-5, walk 6-13, stop pose 14, start pose 15; right row = mirror of left
const TAMER_FRAME := Vector2(96.0, 144.0)
const TAMER_PIVOT := Vector2(48.0, 128.0)
const TAMER_ROWS := {"down": 0, "up": 1, "left": 2, "right": 3}
const IDLE_FRAMES := 6
const IDLE_FPS := 6.0
const WALK_FRAMES := 8
const STEP_MS := 260.0                             # time to slide one tile = the step cadence of a held key (WorldScene.STEP_GAP_MS; the server allows 4 steps a second)
## Walk phase = distance travelled, not a clock (H-ENG-0104, ART data `tamer_walk_v5_data.json`): one 8-frame cycle takes GROUND_PX_PER_CYCLE pixels of ground (side 64 = one tile, so two steps a tile;
## front and back 40, so 1.6 cycles a tile). Walk frames 0 and 4 (sheet columns 6 and 10) are the contact poses: a walk starts on frame 0 and stops on the nearest contact frame.
const TILE_PX := 64.0
const GROUND_PX_PER_CYCLE := {"down": 40.0, "up": 40.0, "left": 64.0, "right": 64.0}
const STOP_COLUMN := 14
const START_COLUMN := 15
const START_MS := 60.0                             # the start pose shows this long when leaving idle (ART)
const CONTACT_MS := 50.0                           # a stop shows the contact frame this long, then the stop pose, then idle
const STOP_MS := 80.0
const LINGER_MS := 180.0                           # keeps the walk pose across the short gap between two chained steps (server round trip) while a direction is held
const GATE_NPC := "npc_ph_04"                      # the Gate Warden; the Cave Gate opens once the server reports that fight as done

var ok := false
## Optional hooks for ART's painted Town v2 (TownArt, H-ART-0202). All default to "off", so WorldArt alone draws exactly what it always did.
var paint_ground := true                           # false: draw() skips the ground pass (TownArt draws it in a layer below, via draw_ground)
var prop_filter: Callable                          # Callable(prop: Dictionary) -> bool; false = that prop is not drawn
var skip_landmarks: Array = []                     # landmark ids not drawn (the painted Tamer Center replaces the placeholder)
var extra_sorted: Callable                         # Callable(origin_px: Vector2, s: float) -> Array of [sort_y_px: float, painter: Callable(canvas)], merged into the y-sort
var size_tiles := Vector2i.ZERO
var _ground: Array = []
var _overlays: Dictionary = {}
var _props: Array = []
var _frames: Dictionary = {}
var _landmarks: Array = []
var _pitch := 68.0                                 # atlas cell pitch and margin (a 2 px extruded gutter around every tile), read from the art layer file
var _margin := 2.0
var _tex: Dictionary = {}                          # file name -> Texture2D
var _seen := Vector2i(-99999, -99999)              # the Tamer tile last drawn
var _from := Vector2.ZERO                          # float tile position the current slide started from
var _fp := Vector2.ZERO                            # float tile position of the Tamer now
var _t0 := 0.0                                     # time the current slide started
var _phase := 0.0                                  # walk cycles completed since the last idle pose: drives the walk frame (distance locked, so the feet cannot drift against the slide)
var _walk_began := -1.0e9                          # time (ms) the current walk left idle (start pose window)
var _was_walking := false
var _stopped_at := -1.0e9
var _preview_walk := false                         # review mode: walk in place (tamer_preview)
var _held := ""                                    # direction held right now ("" = none)
var _slide_end := -1.0e9                           # time (ms) the last slide finished, for the linger
var _facing := "down"
var _moving := false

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
	for file in [d.ground_atlas.file, d.overlay_atlas.file, d.props_atlas.file, PLAYER_FILE, TAMER_FILE] + NPC_FILES.values() + _landmarks.map(func(l: Dictionary) -> String: return l.file):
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

## True while the Tamer slides between tiles, so the scene redraws every frame instead of at the slow tick.
func animating() -> bool:
	return _moving or _held != ""

## The sub-tile distance the camera is from the Tamer's tile while it slides (0 when standing): things drawn outside this class shift by it to stay on the ground.
func camera_offset() -> Vector2:
	return _fp - Vector2(_seen)

## The input state, called every frame by the scene: the direction held ("" = none). The Tamer turns to face it at once (also against a wall),
## and the walk pose continues between two chained steps. Presentation only.
func set_input(dir: String, _now_ms: int) -> void:
	_held = dir
	if dir != "":
		_facing = dir

func _update_tamer(center: Vector2i, now: float) -> void:
	var before := _fp
	var d := center - _seen
	if absi(d.x) > 1 or absi(d.y) > 1 or (d.x != 0 and d.y != 0):        # first draw or a teleport / resync: no slide
		_fp = Vector2(center)
		_from = _fp
		_t0 = -1.0e9
		_moving = false
	elif d != Vector2i.ZERO:
		_from = _fp                                                        # a new step while still sliding continues from where the picture is
		_t0 = now
		_facing = "left" if d.x < 0 else ("right" if d.x > 0 else ("up" if d.y < 0 else "down"))
	_seen = center
	var t := clampf((now - _t0) / STEP_MS, 0.0, 1.0)
	if d.x != 0 or d.y != 0 or _moving:
		_fp = _from.lerp(Vector2(center), t)
		if _moving and t >= 1.0:
			_slide_end = now
		_moving = t < 1.0
	if not _moving:
		_fp = Vector2(center)
	if not (absi(d.x) > 1 or absi(d.y) > 1 or (d.x != 0 and d.y != 0)):
		_phase += (_fp - before).length() * TILE_PX / float(GROUND_PX_PER_CYCLE[_facing])

## Review mode (the Tamer Center test scene's close-up): show the walk cycle in place at the live step cadence (one tile per STEP_MS) or the idle pose, facing `dir`.
func tamer_preview(dir: String, walking: bool, dt: float) -> void:
	_facing = dir
	_preview_walk = walking
	if walking:
		_phase += dt / (STEP_MS / 1000.0) * TILE_PX / float(GROUND_PX_PER_CYCLE[_facing])

## What the Tamer is showing, for the review HUD.
func tamer_pose() -> String:
	return "%s walk %.2f cycles, frame %d" % [_facing, _phase, _walk_frame()] if _phase > 0.0 else "%s idle" % _facing

func _walk_frame() -> int:
	return int(floor(_phase * float(WALK_FRAMES) + 0.0001)) % WALK_FRAMES

## The contact frame a stop lands on: the nearest of walk frames 0 and 4 (half a cycle apart).
func _contact_frame() -> int:
	return (int(roundf(_phase * 2.0)) % 2) * 4

## For other scenes that show the animated Tamer (the town test scene, D-ENG-079): advance the slide to `center` and draw it. Same code as the world view.
func tamer_update(center: Vector2i, now_ms: float) -> void:
	_update_tamer(center, now_ms)

## The Tamer's float tile position (it slides between tiles).
func tamer_pos() -> Vector2:
	return _fp

func tamer_draw(canvas: CanvasItem, origin_px: Vector2, s: float, now_ms: float) -> void:
	_draw_tamer(canvas, origin_px, s, now_ms)

## Source rectangle of atlas cell `i`: tile origin = col * pitch + margin (the gutter around it is extruded, so linear filtering never mixes in a neighbour).
func _cell(i: int, columns: int) -> Rect2:
	return Rect2((i % columns) * _pitch + _margin, (i / columns) * _pitch + _margin, T, T)

func ground_index(x: int, y: int) -> int:
	if y < 0 or y >= _ground.size() or x < 0 or x >= (_ground[y] as Array).size():
		return -1
	return int(_ground[y][x])

## Draws the view onto `canvas` (a CanvasItem inside its draw callback). `center` is the Tamer's tile, `view` the tile count shown, `tile` the on-screen tile size in pixels.
## The ground and feathered overlays of the view (placeholder world). Public so TownArt can draw it in its own layer under the painted ground.
func draw_ground(canvas: CanvasItem, center: Vector2i, view: Vector2i, tile: float, time_ms: int) -> void:
	_update_tamer(center, float(time_ms))
	_ground_pass(canvas, center - view / 2, _fp - Vector2(center), view, tile, time_ms)

func _ground_pass(canvas: CanvasItem, o: Vector2i, off: Vector2, view: Vector2i, tile: float, time_ms: int) -> void:
	var view_px := Vector2(view) * T
	var s := tile / T
	var frame := int(time_ms / 1000.0 * WATER_FPS) & 3
	var ground_tex: Texture2D = _tex["world_ph__terrain_atlas.png"]
	var overlay_tex: Texture2D = _tex["world_ph__overlay_atlas.png"]
	canvas.draw_rect(Rect2(Vector2.ZERO, view_px * s), Color(0.08, 0.09, 0.1))
	for gy in range(-1, view.y + 1):
		for gx in range(-1, view.x + 1):
			var cx := o.x + gx
			var cy := o.y + gy
			var idx := ground_index(cx, cy)
			if idx < 0:
				continue
			if idx < 4:
				idx = (idx + frame) & 3             # water_0..3 are one seamless loop
			var dest := Rect2((gx - off.x) * tile, (gy - off.y) * tile, tile + 0.6, tile + 0.6)   # slight overlap so scaling never leaves a hairline between tiles
			canvas.draw_texture_rect_region(ground_tex, dest, _cell(idx, GROUND_COLUMNS))
			for oid in _overlays.get("%d,%d" % [cx, cy], []):
				canvas.draw_texture_rect_region(overlay_tex, dest, _cell(int(oid), OVERLAY_COLUMNS))

func draw(canvas: CanvasItem, center: Vector2i, view: Vector2i, tile: float, time_ms: int, npcs: Array, gate_is_open: bool) -> void:
	var s := tile / T
	_update_tamer(center, float(time_ms))
	var off := _fp - Vector2(center)                # sub-tile camera offset while sliding (0 when standing)
	var o := center - view / 2                      # first visible tile
	var origin_px := (Vector2(o) + off) * T
	var view_px := Vector2(view) * T
	if paint_ground:
		_ground_pass(canvas, o, off, view, tile, time_ms)
	var view_rect := Rect2(origin_px - Vector2(MARGIN, MARGIN), view_px + Vector2(MARGIN, MARGIN) * 2.0)
	var props_tex: Texture2D = _tex["world_ph__props_atlas.png"]
	var sorted: Array = []                           # [sort_y, kind, payload...]
	for p in _props:
		if not view_rect.has_point(Vector2(float(p.x), float(p.y))):
			continue
		if prop_filter.is_valid() and not bool(prop_filter.call(p)):
			continue
		if p.layer == "decal":
			_draw_prop(canvas, props_tex, p, origin_px, s)
		else:
			sorted.append([float(p.y), 0, p])
	for l in _landmarks:
		if skip_landmarks.has(str(l.id)):
			continue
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
	sorted.append([_fp.y * T + T * 0.5, 3, null])
	if extra_sorted.is_valid():
		for x in extra_sorted.call(origin_px, s):
			sorted.append([float(x[0]), 4, x[1]])
	sorted.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for e in sorted:
		match int(e[1]):
			0: _draw_prop(canvas, props_tex, e[2], origin_px, s)
			1:
				var l: Dictionary = e[2]
				canvas.draw_texture_rect(_tex[l.file], Rect2((Vector2(float(l.x), float(l.y)) - origin_px) * s, Vector2(float(l.w), float(l.h)) * s), false)
			3:
				_draw_tamer(canvas, origin_px, s, float(time_ms))
			4:
				(e[2] as Callable).call(canvas)
			_:
				var t: Texture2D = _tex[e[2][0]]
				var feet := (Vector2(e[2][1]) + Vector2(0.5, 0.5)) * T - origin_px       # NPC frame 96x128
				canvas.draw_texture_rect(t, Rect2((feet - FEET) * s, Vector2(96.0, 128.0) * s), false)

func _draw_tamer(canvas: CanvasItem, origin_px: Vector2, s: float, now: float) -> void:
	var col: int
	var walking := _preview_walk or _moving or (_held != "" and now - _slide_end <= LINGER_MS)
	if walking and not _was_walking and _phase == 0.0 and not _preview_walk:
		_walk_began = now
	if _was_walking and not walking:
		_stopped_at = now
	_was_walking = walking
	if walking:
		col = START_COLUMN if (not _preview_walk and now - _walk_began < START_MS) else IDLE_FRAMES + _walk_frame()
	elif _phase > 0.0 and now - _stopped_at < CONTACT_MS + STOP_MS:
		col = IDLE_FRAMES + _contact_frame() if now - _stopped_at < CONTACT_MS else STOP_COLUMN
	else:
		_phase = 0.0
		col = int(now / 1000.0 * IDLE_FPS) % IDLE_FRAMES
	var feet := (_fp + Vector2(0.5, 0.5)) * T - origin_px
	var src := Rect2(Vector2(float(col), float(int(TAMER_ROWS[_facing]))) * TAMER_FRAME, TAMER_FRAME)
	canvas.draw_texture_rect_region(_tex[TAMER_FILE], Rect2((feet - TAMER_PIVOT) * s, TAMER_FRAME * s), src)

func _draw_prop(canvas: CanvasItem, tex: Texture2D, p: Dictionary, origin_px: Vector2, s: float) -> void:
	var fr: Variant = _frames.get(str(p.id))
	if fr == null:
		return
	var a: Array = fr.anchor
	var at := (Vector2(float(p.x), float(p.y)) - Vector2(float(a[0]), float(a[1])) - origin_px) * s
	canvas.draw_texture_rect_region(tex, Rect2(at, Vector2(float(fr.w), float(fr.h)) * s), Rect2(float(fr.x), float(fr.y), float(fr.w), float(fr.h)))
