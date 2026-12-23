# ENG-011b / VFX prototype. Battle screen: approved static battler art where it exists (Sprigdeer, Mudhorn), a coloured box for any other
# species, and combat presentation by BattleFx. Presentation only: it shows the server's
# snapshot, plays the server's events one by one, and sends the player's choice as a command. It decides nothing.
# The player's side is on the left, the enemy's on the right, Front/Mid/Back rows from the centre outwards.
class_name BattleScreen
extends Control

## Emitted when the player leaves the finished battle. `result` is the server's BattleResult.
signal finished(result: Dictionary)

const ELEMENT_COLORS := {
	"elem_flora": Color("5c9e4c"), "elem_aqua": Color("4c86c8"), "elem_pyro": Color("d2603a"), "elem_terra": Color("a07a4a"),
	"elem_volt": Color("d8c443"), "elem_arcane": Color("8a62c8"), "elem_venom": Color("9a4cae"),
}
const DEFAULT_COLOR := Color("8a8a8a")
## Species whose approved battler art is shown. The director limited the first validation to these two (D-ENG-034): ART has delivered
## all eight, but the others stay boxes until the review gates close. Adding a species here is the only change needed.
const BATTLER_SPECIES := ["beast_ph_01", "beast_ph_02", "beast_ph_03", "beast_ph_04", "beast_ph_05", "beast_ph_06", "beast_ph_07", "beast_ph_08"]   # all eight approved battlers (director, 2026-12-22)
const BATTLER_PATH := "res://assets/beasts/%s/%s__battler.png"
## Review only: Batch 1 candidates (ART H-ART-0105), NOT approved. `art_variant = "candidate"` draws them instead of the approved files; the game never sets it.
const CANDIDATE_BATTLER_PATH := "res://assets/_candidates/%s/%s__battler_v2.png"
## Battler size on screen per row (the art is delivered at 1080p size-class height: S 360, M 420). Depth, not game rules.
const HUD_Z := 5                                 # name, HP bar, info line, target marker and status badges draw above all sprites (R-ENG-015)
## Where each approved Beast touches the ground, as a share of the image width (ART `battler_anchor_spec.md`, re-measured H-ART-0069; 07 estimated).
## The row position is this point, so shadows, rings and dust (which use the feet anchor) sit under the feet. Candidates and unknown species use the
## image centre until ART measures them.
const GROUND_X := {"beast_ph_01": 0.63, "beast_ph_02": 0.52, "beast_ph_03": 0.57, "beast_ph_04": 0.68, "beast_ph_05": 0.70, "beast_ph_06": 0.66, "beast_ph_07": 0.60, "beast_ph_08": 0.40}
const ROW_SCALE := {"front": 0.8, "mid": 0.64, "back": 0.52}
## Battlefield geometry, kept apart from the art and the HUD so each can be changed alone (ART is redesigning the battle background).
## `col`: distance of each row from the centre line (share of the stage width); `ground`: feet line (share of the stage height).
const LAYOUT := {
	"col": {"front": 0.18, "mid": 0.30, "back": 0.42},      # pitch kept (0.12 / 0.11); the whole group moved outwards so the two sides stand well apart on the backdrop (front was 0.13, back 0.365)
	"ground": {"front": 0.97, "mid": 0.86, "back": 0.76},
}
## The battle environment is a replaceable asset: any texture dropped at this path is shown behind the stage, and nothing else changes.
## Absent = the plain colour below (the fallback that always works). Never hardcode an environment into the scene.
const ENVIRONMENT_PATH := "res://assets/environments/battle_bg__hab_forest_v0.png"      # ART Tier 0 forest backdrop (temporary stand-in, D-ENG-072); the path is the only thing that changes when the final one arrives
const FALLBACK_BG := Color("20262c")

var rt: RealtimeClient
var model := BattleEventPlayer.new()
## Multiplies the hold time between events; tests set 0 so playback is instant.
var speed_scale := 1.0
## Combat presentation (hit flash, shake, effects). Tests that only care about logic can set it to null.
var fx: BattleFx

var _view: Dictionary = {}
var _battle_id := ""
var _busy := false
var _rigs: Dictionary = {}          # uid -> Panel
var _slots: Dictionary = {}         # "player/front" -> Control
var _stage: Control
var _shake_root: Control
var _fx_layer: Control
var _gen := 0                       # bumped by every authoritative snapshot; playback of older batches stops
var _queue: Array = []              # batches waiting to be played, oldest first
var _playing := false
var _latest_seq := 0                # highest `seq` received (played or queued)
var _gone: Dictionary = {}          # uid -> true: a captured Beast stays off the field
var _textures: Dictionary = {}
var _log: Label
var _status: Label
var _actions: HFlowContainer
var _overlay: PanelContainer
var _log_lines: Array[String] = []
var _round30_hint_shown := false                # DES ui.hint.round30 (PROPOSED, D-DES-091): said once in a wild battle (the one with a Flee action) that drags on
var _pending_pick: Dictionary = {}  # an action waiting for the player's target choice
var _bg: ColorRect
var _environment: TextureRect
var _party: HBoxContainer
var _order: HBoxContainer
var layout: Dictionary = LAYOUT.duplicate(true)
## Sizes for a phone (UiScale): icons >= 24 dp, text >= 12 sp, tap targets >= 48 dp. Set again by tests to emulate a density.
var ui := UiScale.new()
var _root: VBoxContainer
var art_variant := "approved"       # "candidate" only for the side-by-side review tool (tools/art_review.sh)
var _art_k := 1.0                   # shrinks all rows together when the screen is short (phones); the 0.8 / 0.64 / 0.52 ratios stay
var _inspect_panel: PanelContainer
var _inspected := ""                # uid shown in the inspection panel, or ""
var _focus: Dictionary = {}         # uids acting or targeted by the event being presented: their status strips are shown (back-row fallback)

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	_build_layout()
	_apply_safe_area()
	get_viewport().size_changed.connect(_apply_safe_area)
	fx = BattleFx.new()
	fx.host = self
	fx.layer = _fx_layer
	fx.shake_root = _shake_root
	fx.model = model
	fx.catalog = FxCatalog.load_default()
	fx.rig_of = func(uid: String) -> Control: return _rigs.get(uid)
	if rt != null:
		_connect(rt)

## Wires the screen to the realtime client and asks the server for the current battle.
func start(client: RealtimeClient) -> void:
	rt = client
	if is_node_ready():
		_connect(rt)
	rt.resume("resume")

func _connect(c: RealtimeClient) -> void:
	if not c.battle_state.is_connected(_on_state):
		c.battle_state.connect(_on_state)
		c.battle_events.connect(_on_events)
		c.battle_none.connect(func() -> void: _set_status("No battle in progress."))
		c.server_error.connect(_on_error)
		c.reconnected.connect(func() -> void: c.resume("resume"))
		c.closed.connect(func(_code: int, _reason: String) -> void: _set_status("Connection lost. Reconnecting..."))

# --- layout ------------------------------------------------------------------

func _build_layout() -> void:
	_bg = ColorRect.new()
	_bg.name = "Background"
	_bg.color = FALLBACK_BG
	_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_bg)
	var root := VBoxContainer.new()
	root.name = "Hud"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 12)
	add_child(root)
	_root = root
	_status = Label.new()
	_status.name = "Status"
	_status.add_theme_font_size_override("font_size", maxi(28, ui.small_px() + 8))
	root.add_child(_status)
	var info := HFlowContainer.new()              # party panel and turn order share a row where the screen is wide (phones are short, not narrow)
	info.name = "Info"
	info.add_theme_constant_override("h_separation", 28)
	info.add_theme_constant_override("v_separation", 4)
	root.add_child(info)
	_party = HBoxContainer.new()                  # party panel: every Beast the player brought, fainted ones dimmed (never hidden)
	_party.name = "Party"
	_party.add_theme_constant_override("separation", 8)
	info.add_child(_party)
	_party.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_order = HBoxContainer.new()                  # turn-order bar: the server's order for the round, so a Slow shows up in it
	_order.name = "Order"
	_order.add_theme_constant_override("separation", 10)
	info.add_child(_order)
	var world := Control.new()          # the battlefield: the shake moves everything inside `ShakeRoot`, never the UI around it
	world.name = "World"
	world.size_flags_vertical = Control.SIZE_EXPAND_FILL
	world.custom_minimum_size = Vector2(0, 560)
	world.clip_contents = true
	root.add_child(world)
	_environment = TextureRect.new()
	_environment.name = "Environment"
	_environment.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_environment.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_environment.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_environment.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_environment.visible = false
	world.add_child(_environment)
	if ResourceLoader.exists(ENVIRONMENT_PATH):
		set_environment(load(ENVIRONMENT_PATH))
	_shake_root = Control.new()
	_shake_root.name = "ShakeRoot"
	_shake_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shake_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	world.add_child(_shake_root)
	_stage = Control.new()
	_stage.name = "Stage"
	_stage.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stage.mouse_filter = Control.MOUSE_FILTER_PASS
	_shake_root.add_child(_stage)
	# draw order back to front: back rows first, so nearer Beasts overlap farther ones
	for row in ["back", "mid", "front"]:
		for side in ["player", "enemy"]:
			var slot := Control.new()
			slot.name = "Slot_%s_%s" % [side, row]
			slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_stage.add_child(slot)
			_slots["%s/%s" % [side, row]] = slot
	_fx_layer = Control.new()
	_fx_layer.name = "FxLayer"
	_fx_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fx_layer.z_index = HUD_Z + 1              # effects and damage numbers stay above the labels, as they were above everything before
	_shake_root.add_child(_fx_layer)
	_stage.resized.connect(_place_slots)
	_place_slots()
	var bottom := HBoxContainer.new()             # actions on the left, the short battle log on the right: one band, so the battlefield keeps the height
	bottom.name = "Bottom"
	bottom.add_theme_constant_override("separation", 16)
	root.add_child(bottom)
	_actions = HFlowContainer.new()
	_actions.name = "Actions"
	_actions.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_actions.custom_minimum_size = Vector2(0, 140)
	_actions.add_theme_constant_override("h_separation", 12)
	_actions.add_theme_constant_override("v_separation", 12)
	bottom.add_child(_actions)
	_log = Label.new()
	_log.name = "Log"
	_log.custom_minimum_size = Vector2(maxf(360.0, ui.tap_px() * 5.0), 0)
	_log.size_flags_vertical = Control.SIZE_SHRINK_END
	_log.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log.clip_contents = true
	_log.add_theme_font_size_override("font_size", ui.small_px())
	bottom.add_child(_log)

## Keeps the HUD inside the display's safe area (notch, rounded corners, gesture bar). A no-op on a desktop window.
func _apply_safe_area() -> void:
	if _root == null or not is_inside_tree():
		return
	var m := UiScale.safe_insets(get_viewport())
	_root.offset_left = m.left
	_root.offset_top = m.top
	_root.offset_right = -m.right
	_root.offset_bottom = -m.bottom

## Height under each Beast for name, HP bar, info and one row of status badges. Grows with the phone sizes so labels never overlap the art.
func _label_h() -> float:
	return float(ui.small_px()) * 1.45 * 3.0 + maxf(18.0, ui.tap_px() * 0.2) + 14.0

## Shows `tex` behind the stage, or the plain fallback colour when `tex` is null. Layout and HUD are not touched.
func set_environment(tex: Texture2D) -> void:
	_environment.texture = tex
	_environment.visible = tex != null

## Stage geometry: the player's Beasts stand left, the foe's right; Front is nearest the centre and largest, Mid and Back step
## outwards and up (depth). Positions are presentation only; the rows themselves come from the server.
func _place_slots() -> void:
	var w := _stage.size.x
	var h := _stage.size.y
	if w <= 0.0 or h <= 0.0:
		return
	var col: Dictionary = layout.col
	var ground: Dictionary = layout.ground
	var lh := _label_h()
	h -= float(ui.icon_px()) * 2.0 + 12.0                # room under the feet line for the two-badge strip that hangs below each slot
	# One factor for every row, so the depth ratios stay as approved: the largest k at which each row's art plus its label still fits
	# between the top of the stage and its feet line (phones have little height left after the bigger HUD).
	_art_k = 1.0
	for row in BattleEventPlayer.ROWS:
		_art_k = minf(_art_k, (float(ground[row]) * h - lh - 8.0) / (440.0 * float(ROW_SCALE[row])))
	_art_k = clampf(_art_k, 0.4, 1.0)
	# A slot is as wide as the gap to its neighbour, so labels of neighbouring Beasts never overlap (art may overhang, labels may not).
	var gap := minf(float(col.mid) - float(col.front), float(col.back) - float(col.mid)) * w
	var slot_w := minf(380.0, maxf(gap - 8.0, 170.0))      # never narrower than a name plus "(turn)" (real names are longer than the old PH 01 labels); only a 3-Beast row of labels could touch
	for side in BattleEventPlayer.SIDES:
		for row in BattleEventPlayer.ROWS:
			var slot: Control = _slots["%s/%s" % [side, row]]
			var cx := w * 0.5 + (-1.0 if side == "player" else 1.0) * w * float(col[row])
			var bottom := h * float(ground[row])
			var sh := lh + 440.0 * float(ROW_SCALE[row]) * _art_k
			slot.position = Vector2(cx - slot_w / 2.0, bottom - sh)
			slot.size = Vector2(slot_w, sh)

## Plays a recorded battle the way the gateway sent it: the first view, then for each step its events and the view after them.
## Used by the VFX demo and the tests. `steps` is [{events, after}].
func show_recorded(first: Dictionary, steps: Array) -> void:
	_on_state(first)
	for st in steps:
		await _on_events(str(first.id), st.events, st.after)

# --- server messages ---------------------------------------------------------------

## A full snapshot from the server (first view, resume after a reconnect). It is authoritative: anything still playing is stopped,
## queued events are dropped, and the picture jumps to the snapshot.
func _on_state(view: Dictionary) -> void:
	if str(view.get("status", "")) == "setup":
		return                              # a battle waiting for its confirmation belongs to PreBattleFlow
	_gen += 1
	_queue.clear()
	if fx != null:
		fx.finish_all()
	_view = view
	_battle_id = str(view.id)
	_gone = {}
	model.load_view(view)
	_latest_seq = model.seq
	_hide_captured(view)
	_busy = false
	_refresh()
	_after_update()

## A batch of events and the view after them. Batches are played one at a time, in the order they arrive. A batch whose result the screen
## already has or is already going to show (same or older `seq`, e.g. a resend after a reconnect) is ignored.
func _on_events(battle_id: String, events: Array, view: Dictionary) -> void:
	var seq := int(view.state.seq)
	if seq <= _latest_seq:
		return
	_latest_seq = seq
	_queue.append({"battle_id": battle_id, "events": events, "view": view})
	if _playing:
		return
	_playing = true
	while not _queue.is_empty():
		await _play_batch(_queue.pop_front())
	_playing = false

func _play_batch(item: Dictionary) -> void:
	var gen := _gen
	var events: Array = item.events
	_battle_id = item.battle_id
	_busy = true
	_clear_actions()
	_set_status("...")
	for i in events.size():
		var e: Dictionary = events[i]
		var d := model.describe(e)
		if d.text != "":
			_add_log(d.text)
		# Presentation first, then the display model catches up (a fainting Beast must still be on screen while it falls).
		if fx != null and speed_scale > 0.0 and is_inside_tree():
			fx.speed = speed_scale
			await fx.play(events, i)
			if gen != _gen:
				return          # a snapshot arrived meanwhile and already drew the truth
		_note_focus(e)
		model.apply_event(e)
		if e.type == "capture_attempt" and bool(e.success):
			_gone[str(e.target)] = true
			for uid in model.units:                          # the other wild Beasts left (CR-16.4): none stays on the field
				if model.units[uid].side == "enemy":
					_gone[uid] = true
		_refresh()
		if d.hold > 0.0 and speed_scale > 0.0 and is_inside_tree():
			await get_tree().create_timer(minf(d.hold, 0.25) * speed_scale if fx != null else d.hold * speed_scale).timeout
			if gen != _gen:
				return
	_view = item.view
	_focus = {}
	model.sync(item.view)
	_refresh()
	_busy = not _queue.is_empty()
	if _queue.is_empty():
		_after_update()

## The Beasts an event is about (actor, target): their status strips are shown while it plays, even in the back row.
func _note_focus(e: Dictionary) -> void:
	for key in ["uid", "source", "target"]:
		if e.has(key) and e[key] != null:
			_focus[str(e[key])] = true

## A battle that already ended in a capture (resumed after a reconnect): the caught Beast is not shown.
func _hide_captured(view: Dictionary) -> void:
	var r: Variant = view.get("result")
	if r is Dictionary and r.get("outcome") == "captured":
		for uid in model.units:
			if model.units[uid].side == "enemy":
				_gone[uid] = true

func _on_error(code: String, message: String, _ref: String) -> void:
	_set_status("Server: %s" % message)
	if code == "stale_command" or code == "not_your_turn":
		rt.resume("resume")        # our picture was out of date: ask for the stored snapshot
	else:
		_after_update()

## Decides what the player can do now: pick an action, wait for the foe, or leave.
func _after_update() -> void:
	_pending_pick = {}
	_clear_actions()
	if _view.is_empty():
		return
	if _view.result != null:
		_show_result(_view.result)
		return
	var cur := model.current
	if cur == "" or not model.units.has(cur) or model.units[cur].side != "player":
		_set_status("Waiting...")
		return
	_set_status("Round %d - %s: choose an action" % [model.round_no, model.name_of(cur)])
	for action in _view.legal:
		_add_action_button(action)

# --- drawing ---------------------------------------------------------------------

func _refresh() -> void:
	for uid in _rigs:
		(_rigs[uid] as Control).visible = false
	for side in BattleEventPlayer.SIDES:
		for row in BattleEventPlayer.ROWS:
			var uid: String = model.rows[side][row]
			if uid == "" or _gone.has(uid):
				continue
			var rig := _rig_for(uid)
			rig.visible = true
			var slot: Control = _slots["%s/%s" % [side, row]]
			if rig.get_parent() != slot:
				if rig.get_parent() != null:
					rig.get_parent().remove_child(rig)
				slot.add_child(rig)
			rig.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			_fill(rig, uid, row)
	_refresh_party()
	_refresh_order()
	if _inspected != "" and _inspect_panel != null and _inspect_panel.visible and model.units.has(_inspected):
		_build_inspect_panel()

func _rig_for(uid: String) -> Panel:
	if _rigs.has(uid):
		return _rigs[uid]
	var rig := Panel.new()
	rig.name = "Rig_%s" % uid
	rig.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 2)
	rig.add_child(v)
	# Holder is the art area. `Anchor` (feet, bottom centre) and the sprite are Node2Ds so tweens (nudge, recoil, sink) are not
	# undone by container layout.
	var mark := Label.new()                       # explicit default-target marker (DES §6.2); invisible, not removed, so rows never shift
	mark.name = "TargetMark"
	mark.text = "▼ Target"
	mark.add_theme_color_override("font_color", Color("ffd86a"))
	mark.add_theme_color_override("font_outline_color", Color("2b2118"))
	mark.add_theme_constant_override("outline_size", 5)
	mark.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(mark)
	var holder := Control.new()
	holder.name = "Holder"
	holder.size_flags_vertical = Control.SIZE_EXPAND_FILL
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(holder)
	var u: Dictionary = model.units[uid]
	var tex := _battler(str(u.species))
	if tex != null:
		var anchor := Node2D.new()
		anchor.name = "Anchor"
		holder.add_child(anchor)
		var spr := Sprite2D.new()
		spr.name = "Sprite"
		spr.texture = tex
		spr.centered = false
		var gx: float = float(GROUND_X.get(str(u.species), 0.5)) if art_variant == "approved" else 0.5
		spr.flip_h = u.side == "enemy"           # the art faces right; the foe faces the player (the foot point mirrors with it)
		spr.offset = Vector2(-tex.get_width() * ((1.0 - gx) if spr.flip_h else gx), -tex.get_height())
		var m := ShaderMaterial.new()
		m.shader = BattleFx.FLASH_SHADER
		spr.material = m
		anchor.add_child(spr)
		holder.resized.connect(func() -> void: anchor.position = Vector2(holder.size.x / 2.0, holder.size.y - 4.0))
	else:
		var box := ColorRect.new()          # species without approved battler art yet
		box.name = "Body"
		box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(box)
	var name_label := Label.new()
	name_label.name = "NameLabel"
	v.add_child(name_label)
	var hp := ProgressBar.new()
	hp.name = "HpBar"
	hp.show_percentage = false
	hp.custom_minimum_size = Vector2(0, 18)
	v.add_child(hp)
	var info := Label.new()
	info.name = "Info"
	v.add_child(info)
	# R-ENG-015 (director, 2026-12-22): a Beast's art may overhang its slot (wide or tall sprites), so the next Beast's name, HP bar, AP line and
	# target marker are drawn ABOVE every sprite. No spacing, scale or row factor is touched; the label plate keeps text readable over art.
	for hud: Control in [mark, name_label, hp, info]:
		hud.z_index = HUD_Z
	var hp_bg := StyleBoxFlat.new()                 # the bar's empty part is opaque, so art behind it never shows through the bar
	hp_bg.bg_color = Color(0.13, 0.15, 0.18, 1.0)
	hp.add_theme_stylebox_override("background", hp_bg)
	for lab: Label in [name_label, info]:
		var plate := StyleBoxFlat.new()
		plate.bg_color = Color(0.09, 0.11, 0.13, 0.94)
		plate.content_margin_left = 6.0
		plate.content_margin_right = 6.0
		plate.content_margin_top = 0.0
		plate.content_margin_bottom = 0.0
		lab.add_theme_stylebox_override("normal", plate)
	var strip := HFlowContainer.new()             # persistent status badges with the server's remaining turns (DES C2)
	strip.name = "Strip"
	strip.z_index = HUD_Z
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.add_theme_constant_override("h_separation", 8)
	strip.add_theme_constant_override("v_separation", 0)
	# Hangs below the slot instead of inside the label column: a wrapped strip (3+ badges in a narrow slot) must never squeeze the art.
	rig.add_child(strip)
	strip.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	strip.anchor_top = 1.0
	strip.anchor_bottom = 1.0
	strip.offset_top = 0.0
	strip.offset_bottom = 0.0
	strip.grow_vertical = Control.GROW_DIRECTION_END
	var tap := Button.new()                       # the whole Beast is one inspection tap target (>= 48 dp on both sides, see _fill)
	tap.name = "Inspect"
	tap.flat = true
	tap.focus_mode = Control.FOCUS_NONE
	tap.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tap.mouse_filter = Control.MOUSE_FILTER_STOP
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		tap.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	tap.pressed.connect(func() -> void: _inspect(uid))
	rig.add_child(tap)
	_rigs[uid] = rig
	return rig

func _battler(species: String) -> Texture2D:
	if not BATTLER_SPECIES.has(species):
		return null
	if not _textures.has(species):
		var path := (CANDIDATE_BATTLER_PATH if art_variant == "candidate" else BATTLER_PATH) % [species, species]
		_textures[species] = load(path) if ResourceLoader.exists(path) else null
	return _textures[species]

func _fill(rig: Panel, uid: String, row: String) -> void:
	var u: Dictionary = model.units[uid]
	var spr := rig.find_child("Sprite", true, false) as Sprite2D
	if spr != null:
		spr.scale = Vector2.ONE * float(ROW_SCALE[row]) * _art_k
		spr.modulate = Color(0.45, 0.45, 0.5) if u.fainted else Color.WHITE
	else:
		(rig.find_child("Body", true, false) as ColorRect).color = ELEMENT_COLORS.get(u.element, DEFAULT_COLOR).darkened(0.35 if u.fainted else 0.0)
	(rig.find_child("NameLabel", true, false) as Label).text = "%s · %s L%d%s" % [row.capitalize(), DisplayNames.of(str(u.species)), u.level, "  (turn)" if uid == model.current else ""]
	var mark := rig.find_child("TargetMark", true, false) as Label
	mark.modulate.a = 1.0 if uid == default_target() else 0.0
	mark.add_theme_font_size_override("font_size", ui.small_px())
	var nl := rig.find_child("NameLabel", true, false) as Label
	nl.add_theme_font_size_override("font_size", ui.small_px())
	nl.clip_text = true                                   # a long name is cut with an ellipsis, never widens the slot over its neighbour
	nl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var hp := rig.find_child("HpBar", true, false) as ProgressBar
	hp.max_value = u.max_hp
	hp.value = u.hp
	hp.custom_minimum_size = Vector2(0, maxf(18.0, ui.tap_px() * 0.2))
	var info := rig.find_child("Info", true, false) as Label
	info.text = "HP %d/%d  AP %d" % [u.hp, u.max_hp, u.ap]
	info.add_theme_font_size_override("font_size", ui.small_px())
	info.clip_text = true
	info.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var tap := rig.find_child("Inspect", true, false) as Control
	tap.custom_minimum_size = Vector2(ui.tap_px(), ui.tap_px())
	_fill_strip(rig.find_child("Strip", true, false) as Control, u, uid, row)

## The foe a card without a chosen target hits first: the first occupied enemy row, Front then Mid then Back (CR-08). Highlighted so
## the priority is explicit and not left to the size of the sprite.
func default_target() -> String:
	if model.rows.is_empty():
		return ""
	for row in BattleEventPlayer.ROWS:
		var uid: String = model.rows["enemy"][row]
		if uid != "" and not _gone.has(uid):
			return uid
	return ""

## Number of status markers a Beast has: each status plus the Defend flag.
static func marker_count(u: Dictionary) -> int:
	return u.statuses.size() + (1 if u.defending else 0)

## Does this Beast show its full status strip? Back-row fallback (DES D-DES-032): the Back row, or any Beast with more than two markers, shows the
## strip only while it is acting or targeted (or being inspected); the rest of the time a compact "N statuses" chip says there is more, and the
## inspection panel lists every status with its turns. Front and Mid with at most two markers always show them.
func strip_shown(uid: String, row: String) -> bool:
	var u: Dictionary = model.units[uid]
	var n := marker_count(u)
	if n == 0:
		return false
	if row != "back" and n <= 2:
		return true
	return uid == model.current or uid == default_target() or _focus.has(uid) or uid == _inspected

## Defend marker + one badge per status, with the turns the server reported. Guard, Defend and Empower stay on screen for as long as the
## server says they last (DES C1/C2/C3). Nothing is dropped: a hidden strip is replaced by a chip, and the inspection panel has all of it.
func _fill_strip(strip: Control, u: Dictionary, uid: String, row: String) -> void:
	for c in strip.get_children():
		strip.remove_child(c)
		c.queue_free()
	var n := marker_count(u)
	if n == 0:
		return
	if not strip_shown(uid, row):
		var chip := Label.new()
		chip.name = "StripChip"
		chip.text = ("%d statuses · tap" % n) if n > 1 else "1 status · tap"
		chip.add_theme_font_size_override("font_size", ui.small_px())
		chip.add_theme_color_override("font_outline_color", Color("2b2118"))
		chip.add_theme_constant_override("outline_size", 4)
		chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		strip.add_child(chip)
		return
	if u.defending:
		strip.add_child(_badge("defend", FxCatalog.DEFEND.label, FxCatalog.DEFEND.shape, FxCatalog.DEFEND.color, -1))
	for id in u.statuses:
		strip.add_child(_badge(id, FxCatalog.status_label(id), str(FxCatalog.STATUS.get(id, {}).get("shape", "shield")), FxCatalog.status_color(id), int(u.status_turns.get(id, 0))))

func _badge(id: String, label: String, shape: String, tint: Color, turns: int) -> StatusBadge:
	var b := StatusBadge.new()
	b.setup(id, label, shape, tint, turns, ui)
	return b

# --- inspection panel ----------------------------------------------------------------------------------------------

## Tapping a Beast lists everything about it: row, HP, AP, Defend and every status with the turns the server reported. This is where the
## statuses hidden by the back-row fallback are read in full. Tap targets are at least 48 dp.
func _inspect(uid: String) -> void:
	if not model.units.has(uid):
		return
	if _inspected == uid and _inspect_panel != null and _inspect_panel.visible:
		_close_inspect()
		return
	_inspected = uid
	_build_inspect_panel()
	_refresh()

## Top edge of the battlefield band in this screen's coordinates (where the inspection panel starts).
func _world_top() -> float:
	var w := _stage.get_parent().get_parent() as Control
	return w.global_position.y - global_position.y + 8.0

func _close_inspect() -> void:
	_inspected = ""
	if _inspect_panel != null:
		_inspect_panel.visible = false
	_refresh()

func _build_inspect_panel() -> void:
	if _inspect_panel == null:
		_inspect_panel = PanelContainer.new()
		_inspect_panel.name = "InspectPanel"
		# Right of the battlefield, below the header and above the action band: it never covers the action buttons (DES B4).
		_inspect_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		_inspect_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		_inspect_panel.grow_vertical = Control.GROW_DIRECTION_END
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.1, 0.12, 0.15, 0.96)
		sb.set_content_margin_all(14)
		_inspect_panel.add_theme_stylebox_override("panel", sb)
		add_child(_inspect_panel)
		var m := UiScale.safe_insets(get_viewport())
		_inspect_panel.offset_right = -(12.0 + m.right)
		_inspect_panel.offset_left = _inspect_panel.offset_right
		_inspect_panel.offset_top = _world_top()
		_inspect_panel.offset_bottom = _inspect_panel.offset_top
	_inspect_panel.visible = true
	for c in _inspect_panel.get_children():
		_inspect_panel.remove_child(c)
		c.queue_free()
	var u: Dictionary = model.units[_inspected]
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_inspect_panel.add_child(v)
	var row := ""
	for r in BattleEventPlayer.ROWS:
		if model.rows[u.side][r] == _inspected:
			row = r.capitalize()
	var title := Label.new()
	title.name = "InspectTitle"
	title.text = "%s %s · L%d · %s" % ["Your" if u.side == "player" else "Foe", DisplayNames.of(str(u.species)), u.level, row if row != "" else ("Fainted" if u.fainted else "Reserve")]
	title.add_theme_font_size_override("font_size", ui.text_px() + 4)
	v.add_child(title)
	var vitals := Label.new()
	vitals.text = "HP %d/%d   AP %d/%d" % [u.hp, u.max_hp, u.ap, u.max_ap]
	vitals.add_theme_font_size_override("font_size", ui.text_px())
	v.add_child(vitals)
	if marker_count(u) == 0:
		var none := Label.new()
		none.name = "InspectNone"
		none.text = "No status effects"
		none.add_theme_font_size_override("font_size", ui.text_px())
		v.add_child(none)
	if u.defending:
		v.add_child(_inspect_line("defend", FxCatalog.DEFEND.label, FxCatalog.DEFEND.shape, FxCatalog.DEFEND.color, -1, "Defend: until its next turn"))
	for id in u.statuses:
		var turns := int(u.status_turns.get(id, 0))
		v.add_child(_inspect_line(id, FxCatalog.status_label(id), str(FxCatalog.STATUS.get(id, {}).get("shape", "shield")), FxCatalog.status_color(id), turns,
			"%s: %d turn%s left" % [FxCatalog.status_label(id), turns, "" if turns == 1 else "s"]))
	var close := Button.new()
	close.name = "InspectClose"
	close.text = "Close"
	close.custom_minimum_size = Vector2(maxf(240.0, ui.tap_px() * 3.0), ui.button_h())
	close.add_theme_font_size_override("font_size", ui.text_px())
	close.pressed.connect(_close_inspect)
	v.add_child(close)

func _inspect_line(id: String, label: String, shape: String, tint: Color, turns: int, text: String) -> Control:
	var h := HBoxContainer.new()
	h.name = "InspectLine_%s" % id
	h.add_theme_constant_override("separation", 12)
	var ic := _badge(id, "", shape, tint, turns)       # the icon only; the sentence says the rest
	ic.text = ""
	ic.custom_minimum_size = Vector2(ui.icon_px() + 4.0, ui.icon_px() + 2.0)
	h.add_child(ic)
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", ui.text_px())
	h.add_child(l)
	return h

## Turn order of the round as the server sent it (`round_start.order`); the Beast acting now is marked. Fainted or departed Beasts drop out.
func _refresh_order() -> void:
	for c in _order.get_children():
		_order.remove_child(c)
		c.queue_free()
	var head := Label.new()
	head.text = "Turn order:"
	head.add_theme_font_size_override("font_size", ui.small_px())
	_order.add_child(head)
	for uid in model.order:
		if not model.units.has(uid) or model.units[uid].fainted or _gone.has(uid):
			continue
		var u: Dictionary = model.units[uid]
		var l := Label.new()
		l.name = "Order_%s" % uid
		l.text = "%s%s %s" % ["▶ " if uid == model.current else "", DisplayNames.of(str(u.species)), "(you)" if u.side == "player" else "(foe)"]
		l.add_theme_font_size_override("font_size", ui.small_px())
		_order.add_child(l)

## Party panel: all of the player's Beasts. Fainted ones stay, dimmed and labelled (they are not lost, GDD §9); reserves are marked.
func _refresh_party() -> void:
	if _party == null:
		return
	for c in _party.get_children():
		_party.remove_child(c)
		c.queue_free()
	var on_stage := {}
	for r in BattleEventPlayer.ROWS:
		on_stage[model.rows["player"][r]] = true
	var foe_reserve := 0
	for uid in model.units:
		var u: Dictionary = model.units[uid]
		if u.side == "enemy":
			if not on_stage.has(uid) and not u.fainted and not model.rows["enemy"].values().has(uid) and not _gone.has(uid):
				foe_reserve += 1
			continue
		var p := PanelContainer.new()
		p.name = "Party_%s" % uid
		var l := Label.new()
		var tag := "Fainted" if u.fainted else ("On stage" if on_stage.has(uid) else "Reserve")
		l.text = "%s L%d  HP %d/%d  %s" % [DisplayNames.of(str(u.species)), u.level, u.hp, u.max_hp, tag]
		l.add_theme_font_size_override("font_size", ui.small_px())
		p.add_child(l)
		p.modulate = Color(1, 1, 1, 0.45) if u.fainted else Color.WHITE
		_party.add_child(p)
	if foe_reserve > 0:
		var f := Label.new()
		f.name = "FoeReserve"
		f.text = "Foe reserve: %d" % foe_reserve
		_party.add_child(f)

func _set_status(t: String) -> void:
	_status.text = t

func _add_log(t: String) -> void:
	_log_lines.append(t)
	if _log_lines.size() > (3 if ui.canvas_per_dp > 1.5 else 6):    # a phone has less height: the last three lines
		_log_lines.pop_front()
	_log.text = "\n".join(_log_lines)

# --- actions ---------------------------------------------------------------------

func _clear_actions() -> void:
	for c in _actions.get_children():
		_actions.remove_child(c)
		c.queue_free()

func _button(text: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(maxf(240.0, ui.tap_px() * 3.0), ui.button_h())     # tap target >= 48 dp
	b.add_theme_font_size_override("font_size", ui.text_px())
	b.pressed.connect(on_press)
	_actions.add_child(b)
	return b

func _add_action_button(action: Dictionary) -> void:
	match action.type:
		"basic_attack": _button("Basic Attack", _choose.bind(action))
		"card": _button(BattleEventPlayer._pretty(str(action.cardId)), _choose.bind(action))
		"defend": _button("Defend", _choose.bind(action))
		"switch": _button("Switch...", _choose.bind(action))
		"reposition": pass                      # VS-1: positions are locked once combat begins (D-DES-035); the server no longer offers it
		"capsule": _button("Use Capsule (%d)" % model.capsules, _choose.bind(action))
		"flee":
			_button("Flee", _choose.bind(action))
			if model.round_no >= 30 and not _round30_hint_shown:
				_round30_hint_shown = true
				_add_log("This fight is dragging on. You can flee, or switch your Beasts.")

## The player pressed an action. If it needs a choice (target, reserve, row), show the choices; otherwise send it.
func _choose(action: Dictionary) -> void:
	if _busy:
		return
	var options := _options_of(action)
	if options.is_empty():
		_send(action, "")
	elif options.size() == 1 and action.type != "switch" and action.type != "reposition":
		_send(action, options[0])
	else:
		_pending_pick = action
		_clear_actions()
		_set_status("Choose:")
		for o in options:
			_button(model.name_of(o) if model.units.has(o) else o.capitalize(), _send.bind(action, o))
		_button("Back", _after_update)

func _options_of(action: Dictionary) -> Array:
	match action.type:
		"switch": return action.reserve
		"reposition": return action.toRows
		"capsule": return action.targets
	if action.has("targets") and action.targets is Array:
		return action.targets
	return []

func _send(action: Dictionary, choice: String) -> void:
	var cmd := RealtimeClient.make_command(action, model.current, model.seq, choice)
	if cmd.is_empty():
		return
	_busy = true
	_clear_actions()
	_set_status("Sending...")
	rt.send_command(_battle_id, cmd, "cmd")

# --- end of battle -----------------------------------------------------------------

func _show_result(result: Dictionary) -> void:
	_set_status(BattleEventPlayer._end_text(result))
	var text := _result_text(result)
	if text != "":
		_add_log(text)
	_button("Continue", func() -> void: finished.emit(result))

func _result_text(r: Dictionary) -> String:
	var parts: Array[String] = []
	if r.rewards != null:
		parts.append("EXP %d each for %d Beast(s)" % [int(r.rewards.expEach), r.rewards.recipients.size()])
	if r.captured != null:
		parts.append("Captured a level %d %s: needs taming" % [int(r.captured.level), str(r.captured.speciesId)])
	return ", ".join(parts)
