# ENG-021 (KI-ENG-040). MINIMUM world scene: it exists to host and test the encounter flow end to end, nothing more. It shows a flat PLACEHOLDER grid
# around the Tamer (no terrain: the server does not send tiles; blocked tiles come back as move_reject), markers for the NPCs and discovery points
# the server lists, four step buttons and an Interact button per NPC/POI. Every rule stays on the server: a step is a request, an encounter is the
# server's answer, and the pre-battle confirmation (PreBattleFlow + FormationScreen) and the battle screen are hosted here unchanged.
# Not a world: no camera, no collision, no pathing, no new mechanics. ART's placeholder (PH_) overworld is drawn behind the markers by WorldArt (R-ART-043); it falls back to the flat grid if it cannot load.
class_name WorldScene
extends Control

signal exited                                    # the player left (for tests and the boot scene)

const VIEW_W := 17
const VIEW_H := 9
const TILE := 56                                  # fallback; the real tile size follows the viewport height (see _build)
const STEP_GAP_MS := 260                          # >= 1000 / region movement.max_steps_per_second (4) with a little margin, so a held key is never refused as too_fast
const KEYS := {KEY_UP: "up", KEY_W: "up", KEY_DOWN: "down", KEY_S: "down", KEY_LEFT: "left", KEY_A: "left", KEY_RIGHT: "right", KEY_D: "right"}
const DIRS := {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}

var api: Node                                    # ApiClient
var rt: RealtimeClient
var flow: PreBattleFlow
var snapshot: Dictionary = {}
var pos := Vector2i.ZERO
var waiting_id := ""                             # a wild encounter that is Pending after "Not now": same encounter, resume it from here
var ui := UiScale.new()

var _map: Control
var _status: Label
var _list: VBoxContainer
var _resume: Button
var _pad: Control
var _battle: BattleScreen
var _collection: CollectionScreen                # the Collection list and Beast details, opened from the "Collection" button
var _stepping := false                           # one step request at a time
var _order: Array[String] = []                   # direction keys in the order they were pressed (last = wins), so a held key repeats steps (D-ENG-072)
var _pad_dir := ""                               # the on-screen pad button currently held
var _last_send_ms := -100000                     # when the last step request left; the next waits for STEP_GAP_MS (the server allows 4 steps a second)
var _ready_once := false
var _bg: ColorRect
var _root: Control
var tile := TILE
var art: WorldArt                                # null or not ok: the flat placeholder grid is drawn instead
var _t0 := Time.get_ticks_msec()

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	_build()
	if rt == null:
		rt = RealtimeClient.new()
		rt.token_provider = func() -> String: return api.access_token
		add_child(rt)
	rt.authenticated.connect(_on_authenticated)
	rt.world_state.connect(_on_world_state)
	rt.move_ok.connect(_on_move_ok)
	rt.move_reject.connect(_on_move_reject)
	rt.server_error.connect(_on_error)
	rt.closed.connect(func(_c: int, _r: String) -> void: _set_status("Connection lost. Reconnecting..."))
	flow = PreBattleFlow.new()
	add_child(flow)
	flow.start(rt, api, self)
	flow.battle_started.connect(_on_battle_started)
	flow.left.connect(_on_left)
	flow.failed.connect(_on_failed)
	rt.battle_state.connect(_on_battle_state)
	rt.encounter_started.connect(_on_encounter_started)
	if rt.is_ready():
		_on_authenticated()
	elif rt.state == RealtimeClient.State.DISCONNECTED:
		rt.open()

## A step that started an encounter was committed by the server first: the message carries the tile the Tamer now stands on.
func _on_encounter_started(m: Dictionary) -> void:
	if m.has("x") and m.has("y"):
		pos = Vector2i(int(m.x), int(m.y))
	_stepping = false
	_refresh()

func _on_authenticated() -> void:
	rt.world_resume("world")
	rt.resume("resume")                          # a pending or open encounter, or a running battle, comes back as battle_state

# ---- build ------------------------------------------------------------------------------------------------------------------------

func _build() -> void:
	_bg = ColorRect.new()
	_bg.color = Color("20262c")
	_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_bg)
	var root := HBoxContainer.new()
	_root = root
	root.name = "Root"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 24)
	var safe := UiScale.safe_insets(get_viewport())               # keep the map and the pad inside the notch / gesture-bar safe area
	root.offset_left = safe.left + 16.0
	root.offset_top = safe.top + 8.0
	root.offset_right = -(safe.right + 16.0)
	root.offset_bottom = -(safe.bottom + 8.0)
	add_child(root)
	var vs := get_viewport().get_visible_rect().size
	var avail_w: float = vs.x - safe.left - safe.right - 32.0 - 24.0 - ui.tap_px() * 6.0     # what is left of the width beside the pad column
	tile = clampi(mini(int(vs.y * 0.55 / VIEW_H), int(avail_w / VIEW_W)), 24, 110)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(left)
	var tag := Label.new()
	tag.text = "PLACEHOLDER WORLD VIEW (PH_ art, test host for the encounter flow)"
	tag.add_theme_font_size_override("font_size", ui.small_px())
	tag.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART        # never let the caption push the pad off a narrow screen
	left.add_child(tag)
	_map = Control.new()
	_map.name = "Map"
	_map.custom_minimum_size = Vector2(VIEW_W * tile, VIEW_H * tile)
	_map.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN        # exactly VIEW_W x VIEW_H tiles, so the clip below is the drawn view
	_map.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_map.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR        # no mipmap level mixing (ART: no mipmaps needed at scale 1.0)
	_map.clip_contents = true                     # tall props and landmarks near the edge must not spill over the status line and the pad
	_map.draw.connect(_draw_map)
	left.add_child(_map)
	art = WorldArt.load_default()
	if art.ok:
		var tick := Timer.new()                      # steps the water loop (about 5 frames a second); nothing else moves on its own
		tick.wait_time = 0.1
		tick.timeout.connect(func() -> void: if _map.is_visible_in_tree(): _map.queue_redraw())
		add_child(tick)
		tick.start()
	_status = Label.new()
	_status.name = "Status"
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.add_theme_font_size_override("font_size", ui.text_px())
	left.add_child(_status)
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(ui.tap_px() * 6.0, 0)
	root.add_child(right)
	_pad = GridContainer.new()
	_pad.name = "Pad"
	(_pad as GridContainer).columns = 2
	right.add_child(_pad)
	for d in ["up", "down", "left", "right"]:
		var b := Button.new()
		b.name = "Step_" + d
		b.text = d.capitalize()
		b.custom_minimum_size = Vector2(ui.tap_px() * 2.5, ui.button_h())
		b.add_theme_font_size_override("font_size", ui.text_px())
		b.button_down.connect(func() -> void: _pad_dir = d)      # holding a pad button walks, like holding the key
		b.button_up.connect(func() -> void: if _pad_dir == d: _pad_dir = "")
		_pad.add_child(b)
	_resume = Button.new()
	_resume.name = "ResumeEncounter"
	_resume.text = "Resume encounter"
	_resume.visible = false
	_resume.custom_minimum_size = Vector2(0, ui.button_h())
	_resume.add_theme_font_size_override("font_size", ui.text_px())
	_resume.pressed.connect(resume_encounter)
	right.add_child(_resume)
	var coll := Button.new()
	coll.name = "OpenCollection"
	coll.text = "Collection"
	coll.custom_minimum_size = Vector2(0, ui.button_h())
	coll.add_theme_font_size_override("font_size", ui.text_px())
	coll.pressed.connect(open_collection)
	right.add_child(coll)
	_list = VBoxContainer.new()
	_list.name = "Nearby"
	right.add_child(_list)

# ---- input ------------------------------------------------------------------------------------------------------------------------

func _unhandled_key_input(e: InputEvent) -> void:
	if not (e is InputEventKey) or (e as InputEventKey).echo:
		return
	var d: String = KEYS.get((e as InputEventKey).keycode, "")
	if d == "":
		return
	_order.erase(d)
	if e.pressed:
		_order.append(d)
		_walk_tick()                             # the first step leaves at once (when the gap allows), so a tap still moves one tile

## The direction being held now, or "": the pad button, else the most recently pressed key that is still down (a key released while the window
## had no focus must not walk forever).
func held_dir() -> String:
	if _pad_dir != "":
		return _pad_dir
	for i in range(_order.size() - 1, -1, -1):
		var d := _order[i]
		for k in KEYS:
			if KEYS[k] == d and Input.is_key_pressed(k):
				return d
	return ""

func _process(_dt: float) -> void:
	_walk_tick()
	if art != null and art.ok and art.animating() and _map != null and _map.is_visible_in_tree():
		_map.queue_redraw()                      # the Tamer is sliding or a key is held: one redraw a frame until it stops (never from inside the draw call)

## Walks while a direction is held: one request per STEP_GAP_MS, the next only after the server answered the last one (nothing is predicted).
func _walk_tick() -> void:
	var d := held_dir()
	if art != null and art.ok:
		art.set_input(d, Time.get_ticks_msec())
	if d == "" or _stepping or _locked():
		return
	if Time.get_ticks_msec() - _last_send_ms < STEP_GAP_MS:
		return
	step(d)

func _locked() -> bool:
	return _battle != null or _collection != null or (flow != null and flow.screen != null)

## Opens the Collection list (read only). Not while a battle or a confirmation is on screen.
func open_collection() -> void:
	if _locked():
		return
	_collection = CollectionScreen.new()
	_collection.api = api
	_collection.closed.connect(_close_collection)
	add_child(_collection)

func _close_collection() -> void:
	if _collection != null:
		_collection.queue_free()
		_collection = null

## One step to an adjacent tile. The server may refuse (blocked, too fast, in a confirmation or battle); nothing is predicted here.
func step(dir: String) -> void:
	if _stepping or _locked():
		return
	_stepping = true
	_last_send_ms = Time.get_ticks_msec()
	var to: Vector2i = pos + DIRS[dir]
	rt.move_step(to.x, to.y, "step")

func interact_npc(id: String) -> void:
	if not _locked():
		rt.npc_interact(id, "npc")

func interact_poi(id: String) -> void:
	if not _locked():
		rt.poi_interact(id, "poi")

## Reopens the Pending wild encounter: asks the server for the live encounter, which comes back as the same one.
func resume_encounter() -> void:
	rt.resume("resume")

# ---- server answers -----------------------------------------------------------------------------------------------------------------

func _on_world_state(m: Dictionary) -> void:
	snapshot = m
	pos = Vector2i(int(m.x), int(m.y))
	_stepping = false
	_set_status("At (%d, %d)." % [pos.x, pos.y])
	_refresh()

func _on_move_ok(x: int, y: int) -> void:
	pos = Vector2i(x, y)
	_stepping = false
	_set_status("At (%d, %d)." % [x, y])
	_refresh()

func _on_move_reject(reason: String, x: int, y: int) -> void:
	pos = Vector2i(x, y)
	_stepping = false
	print("[reason] move_reject: %s" % reason)            # the technical code goes to the log; DES has approved no movement wording (KI-ENG-046)
	_set_status(FormationScreen.error_text(reason))
	_refresh()

func _on_error(code: String, message: String, ref: String) -> void:
	if ref in ["step", "npc", "poi"]:
		_stepping = false
		print("[reason] %s (%s)" % [code, message])        # e.g. in_battle, too_far: logged; no approved wording yet, so the neutral placeholder shows
		_set_status(FormationScreen.error_text(code))
		_refresh()

func _on_left(persisted: bool) -> void:
	waiting_id = flow.battle_id_last if persisted else ""
	_set_status("The encounter is waiting. You can resume it." if persisted else "Cancelled.")
	_refresh()

func _on_failed(code: String) -> void:
	waiting_id = ""
	_set_status(FormationScreen.error_text(code, "", flow.kind_last))
	_refresh()

## A battle that is already running (the app was restarted mid-battle): hosted by the battle screen, not by the confirmation.
func _on_battle_state(view: Dictionary) -> void:
	if str(view.get("status", "")) == "active" and _battle == null:
		_on_battle_started(str(view.id), [], view)

func _on_battle_started(_id: String, _events: Array, _view: Dictionary) -> void:
	waiting_id = ""
	_battle = BattleScreen.new()
	_root.visible = false                        # the battle screen owns the display while a battle runs
	add_child(_battle)
	_battle.start(rt)
	_battle.finished.connect(func(_r: Dictionary) -> void:
		_battle.queue_free()
		_battle = null
		_root.visible = true
		rt.world_resume("world")
		_set_status("Battle over."))
	_refresh()

# ---- view -------------------------------------------------------------------------------------------------------------------------

func _set_status(t: String) -> void:
	if _status != null:
		_status.text = t

func _refresh() -> void:
	if _map == null:
		return
	_map.queue_redraw()
	_resume.visible = waiting_id != ""
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	for n in snapshot.get("npcs", []):
		if _near(n):
			_add_interact("NPC %s" % BattleEventPlayer._pretty(str(n.id)), bool(n.available), interact_npc.bind(str(n.id)), "Npc_" + str(n.id), _npc_why(n))
	for p in snapshot.get("pois", []):
		if _near(p):
			_add_interact("Point %s" % BattleEventPlayer._pretty(str(p.id)), bool(p.available), interact_poi.bind(str(p.id)), "Poi_" + str(p.id), "" if bool(p.available) else FormationScreen.error_text("poi_unavailable"))

func _near(o: Dictionary) -> bool:
	return absi(int(o.x) - pos.x) <= VIEW_W / 2 and absi(int(o.y) - pos.y) <= VIEW_H / 2

## DES's prompt for an NPC that cannot be fought (locked / done / cooldown), from the server's reason; the cooldown time uses the server's retryAtMs.
func _npc_why(n: Dictionary) -> String:
	if bool(n.available):
		return ""
	return FormationScreen.error_text(str(n.get("reason", "npc_unavailable")), "", "", int(n.retryAtMs) if n.has("retryAtMs") else -1, int(snapshot.get("serverTimeMs", Time.get_unix_time_from_system() * 1000.0)))      # the server clock, so a skewed phone clock cannot change the time shown

func _add_interact(text: String, available: bool, cb: Callable, node_name: String, why := "") -> void:
	var b := Button.new()
	b.name = node_name
	b.text = "Interact: " + text + ("\n" + why if why != "" else "")        # why = DES's NPC/discovery prompt for an unavailable one (R-ENG-016)
	b.disabled = not available
	b.custom_minimum_size = Vector2(0, ui.button_h())
	b.add_theme_font_size_override("font_size", ui.small_px())
	b.pressed.connect(cb)
	_list.add_child(b)

func _draw_map() -> void:
	var origin := pos - Vector2i(VIEW_W / 2, VIEW_H / 2)
	var font := ThemeDB.fallback_font
	var npcs: Array = snapshot.get("npcs", [])
	if art != null and art.ok:
		art.draw(_map, pos, Vector2i(VIEW_W, VIEW_H), float(tile), Time.get_ticks_msec() - _t0, npcs, WorldArt.gate_open(npcs))
	else:
		for gy in VIEW_H:
			for gx in VIEW_W:
				var r := Rect2(gx * tile, gy * tile, tile - 2, tile - 2)
				_map.draw_rect(r, Color(0.16, 0.2, 0.24) if (gx + gy) % 2 == 0 else Color(0.18, 0.22, 0.26))
	for n in npcs:
		if not (art != null and art.ok and WorldArt.has_npc_art(str(n.id))):
			_mark(origin, Vector2i(int(n.x), int(n.y)), Color(0.85, 0.55, 0.2), "N", font)
	for p in snapshot.get("pois", []):
		_mark(origin, Vector2i(int(p.x), int(p.y)), Color(0.3, 0.7, 0.85), "P", font)      # discovery points have no art yet
	if not (art != null and art.ok):
		_mark(origin, pos, Color(0.4, 0.85, 0.45), "T", font)

func _mark(origin: Vector2i, at: Vector2i, color: Color, letter: String, font: Font) -> void:
	var g := at - origin
	if g.x < 0 or g.y < 0 or g.x >= VIEW_W or g.y >= VIEW_H:
		return
	var r := Rect2(g.x * tile + 6, g.y * tile + 6, tile - 14, tile - 14)
	_map.draw_rect(r, color)
	_map.draw_string(font, r.position + Vector2(r.size.x * 0.3, r.size.y * 0.72), letter, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.BLACK)
