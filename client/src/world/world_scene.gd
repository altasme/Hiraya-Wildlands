# ENG-021 (KI-ENG-040). MINIMUM world scene: it exists to host and test the encounter flow end to end, nothing more. It shows a flat PLACEHOLDER grid
# around the Tamer (no terrain: the server does not send tiles; blocked tiles come back as move_reject), markers for the NPCs and discovery points
# the server lists, four step buttons and an Interact button per NPC/POI. Every rule stays on the server: a step is a request, an encounter is the
# server's answer, and the pre-battle confirmation (PreBattleFlow + FormationScreen) and the battle screen are hosted here unchanged.
# Not a world: no camera, no collision, no pathing, no new mechanics. ART's placeholder (PH_) overworld is drawn behind the markers by WorldArt (R-ART-043); it falls back to the flat grid if it cannot load.
class_name WorldScene
extends Control

signal exited                                    # the player left (for tests and the boot scene)

const TILES_ACROSS_HEIGHT := 11.25                # tile = window height / 11.25: 64 px (scale 1.0 of the art) at 720 p. The camera, tile scale and Tamer proportions stay the same at every height
const TILE := 64                                  # fallback; the real tile size follows the viewport height (see _build)
const STEP_GAP_MS := 260                          # >= 1000 / region movement.max_steps_per_second (4) with a little margin, so a held key is never refused as too_fast
const CENTER_TILE := Vector2i(45, 50)             # the Tamer Center entrance (DES D-DES-078); the button shows within REACH_TILES of it (server REACH_TILES = 1)
const CENTER_REACH := 1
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
var _result: ResultPanel                         # the post-battle panel (DES ui.result.*), shown after every battle until Continue
var _objective: Label                            # the objective line (DES ui.objective.*)
var _before_beasts: Array = []                   # GET /beasts when the battle began, to show level-ups and new cards afterwards
var _last_kind := ""
var _last_npc := ""
var _center: TamerCenterScreen                   # the Tamer Center screen, opened by the Interact button next to the entrance
var _collection: CollectionScreen                # the Collection list and Beast details, opened from the "Collection" button
var _stepping := false                           # one step request at a time
var _order: Array[String] = []                   # direction keys in the order they were pressed (last = wins), so a held key repeats steps (D-ENG-072)
var _pad_dir := ""                               # the on-screen pad button currently held
var _last_send_ms := -100000                     # when the last step request left; the next waits for STEP_GAP_MS (the server allows 4 steps a second)
var _ready_once := false
var _bg: ColorRect
var _root: Control
var tile := TILE
var view_tiles := Vector2i(21, 13)               # tiles drawn: the whole map control plus a tile of margin, always odd so the Tamer's tile is the exact centre
var art: WorldArt                                # null or not ok: the flat placeholder grid is drawn instead
var town: TownArt                                # ART (H-ART-0202): painted Town v2 layers around the map canvas; null = the placeholder town as before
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
	var setup: Dictionary = (m.get("view", {}) as Dictionary).get("setup", {})
	_last_kind = str(setup.get("kind", ""))
	_last_npc = str(setup.get("npcId", "")) if setup.get("npcId", null) != null else ""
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
	var root := Control.new()                     # the whole window is the world; everything else is a small overlay on top of it (PT-04)
	_root = root
	root.name = "Root"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var vs := get_viewport().get_visible_rect().size
	tile = clampi(roundi(vs.y / TILES_ACROSS_HEIGHT), 40, 160)       # 64 px (the art's own size, scale 1.0) at 720 p, 96 at 1080 p: the same camera and proportions at every height
	_map = Control.new()
	_map.name = "Map"
	_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR        # no mipmap level mixing (ART: no mipmaps needed at scale 1.0)
	_map.clip_contents = true
	_map.draw.connect(_draw_map)
	root.add_child(_map)
	art = WorldArt.load_default()
	if art.ok:
		town = TownArt.attach(art, root, _map, func() -> Dictionary: return {"pos": pos, "tile": float(tile), "size": _map.size, "t0": _t0})
		var tick := Timer.new()                      # steps the water loop (about 5 frames a second); nothing else moves on its own
		tick.wait_time = 0.1
		tick.timeout.connect(func() -> void: if _map.is_visible_in_tree(): _map.queue_redraw())
		add_child(tick)
		tick.start()
	var safe := UiScale.safe_insets(get_viewport())               # keep the controls inside the notch / gesture-bar safe area; the world itself runs edge to edge
	var hud := MarginContainer.new()
	hud.name = "Hud"
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_theme_constant_override("margin_left", int(safe.left) + 12)
	hud.add_theme_constant_override("margin_top", int(safe.top) + 8)
	hud.add_theme_constant_override("margin_right", int(safe.right) + 12)
	hud.add_theme_constant_override("margin_bottom", int(safe.bottom) + 8)
	root.add_child(hud)
	var frame := Control.new()
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(frame)
	_status = Label.new()                          # bottom left: where the Tamer is and what just happened
	_status.name = "Status"
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.custom_minimum_size = Vector2(minf(560.0, vs.x * 0.45), 0)
	_status.add_theme_font_size_override("font_size", ui.text_px())
	_status.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_status.add_theme_constant_override("outline_size", 6)
	_status.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_status.grow_vertical = Control.GROW_DIRECTION_BEGIN
	frame.add_child(_status)
	var tag := Label.new()                         # top left: a review-only note that the art is placeholder; players of a playtest build do not see it (director, 2026-12-23)
	tag.text = "PLACEHOLDER WORLD (PH_ art)"
	tag.name = "PlaceholderTag"
	tag.visible = OS.get_cmdline_user_args().has("--placeholder-tag")
	tag.add_theme_font_size_override("font_size", ui.small_px())
	tag.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	tag.add_theme_constant_override("outline_size", 5)
	frame.add_child(tag)
	_objective = Label.new()                       # under the tag: one line of guidance from DES's strings, chosen from server data only
	_objective.name = "Objective"
	_objective.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_objective.custom_minimum_size = Vector2(minf(620.0, vs.x * 0.5), 0)
	_objective.position = Vector2(0, (ui.small_px() + 12) if tag.visible else 0)
	_objective.add_theme_font_size_override("font_size", ui.small_px() + 2)
	_objective.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_objective.add_theme_constant_override("outline_size", 6)
	frame.add_child(_objective)
	var top_right := VBoxContainer.new()           # top right: Collection and the people / places you can interact with
	top_right.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	top_right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	top_right.custom_minimum_size = Vector2(ui.tap_px() * 5.0, 0)
	frame.add_child(top_right)
	var coll := Button.new()
	coll.name = "OpenCollection"
	coll.text = "Collection"
	coll.custom_minimum_size = Vector2(0, ui.button_h())
	coll.add_theme_font_size_override("font_size", ui.text_px())
	coll.pressed.connect(open_collection)
	top_right.add_child(coll)
	_list = VBoxContainer.new()
	_list.name = "Nearby"
	top_right.add_child(_list)
	var bottom_right := VBoxContainer.new()        # bottom right: the step pad (touch) under the thumb, and Resume
	bottom_right.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	bottom_right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	bottom_right.grow_vertical = Control.GROW_DIRECTION_BEGIN
	frame.add_child(bottom_right)
	_resume = Button.new()
	_resume.name = "ResumeEncounter"
	_resume.text = "Resume encounter"
	_resume.visible = false
	_resume.custom_minimum_size = Vector2(0, ui.button_h())
	_resume.add_theme_font_size_override("font_size", ui.text_px())
	_resume.pressed.connect(resume_encounter)
	bottom_right.add_child(_resume)
	_pad = GridContainer.new()
	_pad.name = "Pad"
	(_pad as GridContainer).columns = 2
	_pad.modulate = Color(1, 1, 1, 0.8)
	bottom_right.add_child(_pad)
	for d in ["up", "down", "left", "right"]:
		var b := Button.new()
		b.name = "Step_" + d
		b.text = d.capitalize()
		b.custom_minimum_size = Vector2(ui.tap_px() * 2.5, ui.button_h())
		b.add_theme_font_size_override("font_size", ui.text_px())
		b.button_down.connect(func() -> void: _pad_dir = d)      # holding a pad button walks, like holding the key
		b.button_up.connect(func() -> void: if _pad_dir == d: _pad_dir = "")
		_pad.add_child(b)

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

## A one-time message over the world (the starter-kit notice), closed with OK.
func show_notice(text: String) -> void:
	var panel := PanelContainer.new()
	panel.name = "Notice"
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)    # bottom centre: clear of the Tamer, the painted Tamer Center sign at the top, the objective line, the buttons at the right and the status line
	panel.offset_bottom = -72.0
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	panel.add_child(box)
	var l := Label.new()
	l.name = "NoticeText"
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(minf(520.0, get_viewport().get_visible_rect().size.x * 0.4), 0)
	l.add_theme_font_size_override("font_size", ui.text_px())
	box.add_child(l)
	var ok := Button.new()
	ok.name = "NoticeOk"
	ok.text = "OK"
	ok.custom_minimum_size = Vector2(0, ui.button_h())
	ok.add_theme_font_size_override("font_size", ui.text_px())
	ok.pressed.connect(panel.queue_free)
	box.add_child(ok)
	add_child(panel)

func _locked() -> bool:
	return _battle != null or _result != null or _collection != null or _center != null or (flow != null and flow.screen != null)

## Opens the Collection list (read only). Not while a battle or a confirmation is on screen.
func open_collection() -> void:
	if _locked():
		return
	_collection = CollectionScreen.new()
	_collection.api = api
	_collection.closed.connect(_close_collection)
	add_child(_collection)

## The Tamer Center screen (recover, potions, party). Not while a battle, a confirmation or another screen is on.
func open_center() -> void:
	if _locked():
		return
	_center = TamerCenterScreen.new()
	_center.api = api
	_center.closed.connect(_close_center)
	_center.party_requested.connect(func() -> void:
		_close_center()
		open_collection())
	add_child(_center)

func _close_center() -> void:
	if _center != null:
		_center.queue_free()
		_center = null
		refresh_objective()

func center_in_reach() -> bool:
	return maxi(absi(pos.x - CENTER_TILE.x), absi(pos.y - CENTER_TILE.y)) <= CENTER_REACH

func _close_collection() -> void:
	if _collection != null:
		_collection.queue_free()
		_collection = null
		refresh_objective()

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
	refresh_objective()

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
	_snapshot_beasts()
	_battle.finished.connect(func(r: Dictionary) -> void:
		var foe := ""                                                  # the wild Beast's name, for the draw line, read before the screen is freed
		for u: Dictionary in _battle.model.units.values():
			if str(u.side) == "enemy":
				foe = DisplayNames.of(str(u.species))
				break
		_battle.queue_free()
		_battle = null
		_root.visible = true
		rt.world_resume("world")
		_set_status("Battle over.")
		_show_result(r, foe))
	_refresh()

## Remembers the Beasts as they were when the battle began (for the level-up and new-card lines of the result panel).
func _snapshot_beasts() -> void:
	var r: Dictionary = await api.beasts()
	if r.ok:
		_before_beasts = r.data.get("beasts", [])

## The post-battle panel: the result lines from the server's result and the before/after difference, then the next objective. Continue closes it.
func _show_result(result: Dictionary, foe_name := "") -> void:
	var after: Array = []
	var r: Dictionary = await api.beasts()
	if r.ok:
		after = r.data.get("beasts", [])
	_result = ResultPanel.new()
	_result.lines = ResultPanel.build(result, _last_kind, _last_npc, _before_beasts, after, foe_name)
	_result.next_line = Objective.text(after, snapshot.get("npcs", []), snapshot.get("pois", [])) if r.ok else ""
	add_child(_result)
	await _result.continued
	_result.queue_free()
	_result = null
	_refresh()
	refresh_objective()

## Picks DES's objective line from the server's current Beasts and world snapshot.
func refresh_objective() -> void:
	if _objective == null or api == null:
		return
	var r: Dictionary = await api.beasts()
	if r.ok:
		_objective.text = Objective.text(r.data.get("beasts", []), snapshot.get("npcs", []), snapshot.get("pois", []))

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
	if center_in_reach():
		_add_interact("Tamer Center", true, open_center, "Center")
	for n in snapshot.get("npcs", []):
		if _near(n):
			_add_interact("NPC %s" % BattleEventPlayer._pretty(str(n.id)), bool(n.available), interact_npc.bind(str(n.id)), "Npc_" + str(n.id), _npc_why(n))
	for p in snapshot.get("pois", []):
		if _near(p):
			_add_interact("Point %s" % BattleEventPlayer._pretty(str(p.id)), bool(p.available), interact_poi.bind(str(p.id)), "Poi_" + str(p.id), "" if bool(p.available) else FormationScreen.error_text("poi_unavailable"))

func _near(o: Dictionary) -> bool:
	return absi(int(o.x) - pos.x) <= view_tiles.x / 2 and absi(int(o.y) - pos.y) <= view_tiles.y / 2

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
	# The view is as many tiles as the control needs (plus a margin), always odd, and is shifted so the Tamer's tile is the exact centre of the window.
	view_tiles = Vector2i(_odd(ceili(_map.size.x / float(tile)) + 2), _odd(ceili(_map.size.y / float(tile)) + 2))
	var origin := pos - view_tiles / 2
	var shift := _map.size / 2.0 - (Vector2(view_tiles / 2) + Vector2(0.5, 0.5)) * float(tile)
	_map.draw_set_transform(shift)
	var font := ThemeDB.fallback_font
	var npcs: Array = snapshot.get("npcs", [])
	var cam := Vector2.ZERO
	if art != null and art.ok:
		art.draw(_map, pos, view_tiles, float(tile), Time.get_ticks_msec() - _t0, npcs, WorldArt.gate_open(npcs))
		cam = art.camera_offset()
	else:
		for gy in view_tiles.y:
			for gx in view_tiles.x:
				var r := Rect2(gx * tile, gy * tile, tile - 2, tile - 2)
				_map.draw_rect(r, Color(0.16, 0.2, 0.24) if (gx + gy) % 2 == 0 else Color(0.18, 0.22, 0.26))
	for n in npcs:
		if not (art != null and art.ok and WorldArt.has_npc_art(str(n.id))):
			_mark(origin, cam, Vector2i(int(n.x), int(n.y)), Color(0.85, 0.55, 0.2), "N", font)
	for p in snapshot.get("pois", []):
		_mark(origin, cam, Vector2i(int(p.x), int(p.y)), Color(0.3, 0.7, 0.85), "P", font)      # discovery points have no art yet
	if not (art != null and art.ok):
		_mark(origin, cam, pos, Color(0.4, 0.85, 0.45), "T", font)
	_map.draw_set_transform(Vector2.ZERO)

static func _odd(n: int) -> int:
	return n if n % 2 == 1 else n + 1

func _mark(origin: Vector2i, cam: Vector2, at: Vector2i, color: Color, letter: String, font: Font) -> void:
	var g := at - origin
	if g.x < 0 or g.y < 0 or g.x >= view_tiles.x or g.y >= view_tiles.y:
		return
	var r := Rect2((Vector2(g) - cam) * float(tile) + Vector2(6, 6), Vector2(tile - 14, tile - 14))      # cam: the sub-tile slide, so markers move with the ground
	_map.draw_rect(r, color)
	_map.draw_string(font, r.position + Vector2(r.size.x * 0.3, r.size.y * 0.72), letter, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.BLACK)
