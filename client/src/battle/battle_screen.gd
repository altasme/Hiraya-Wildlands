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
const BATTLER_SPECIES := ["beast_ph_01", "beast_ph_02"]
const BATTLER_PATH := "res://assets/beasts/%s/%s__battler.png"
## Battler size on screen per row (the art is delivered at 1080p size-class height: S 360, M 420). Depth, not game rules.
const ROW_SCALE := {"front": 0.8, "mid": 0.64, "back": 0.52}
const ROW_LABEL_H := 64.0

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
var _pending_pick: Dictionary = {}  # an action waiting for the player's target choice

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build_layout()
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
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 12)
	add_child(root)
	_status = Label.new()
	_status.name = "Status"
	_status.add_theme_font_size_override("font_size", 28)
	root.add_child(_status)
	var world := Control.new()          # the battlefield: the shake moves everything inside `ShakeRoot`, never the UI around it
	world.name = "World"
	world.size_flags_vertical = Control.SIZE_EXPAND_FILL
	world.custom_minimum_size = Vector2(0, 560)
	world.clip_contents = true
	root.add_child(world)
	_shake_root = Control.new()
	_shake_root.name = "ShakeRoot"
	_shake_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shake_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	world.add_child(_shake_root)
	_stage = Control.new()
	_stage.name = "Stage"
	_stage.set_anchors_preset(Control.PRESET_FULL_RECT)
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
	_fx_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shake_root.add_child(_fx_layer)
	_stage.resized.connect(_place_slots)
	_place_slots()
	_log = Label.new()
	_log.name = "Log"
	_log.custom_minimum_size = Vector2(0, 150)
	_log.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_log)
	_actions = HFlowContainer.new()
	_actions.name = "Actions"
	_actions.custom_minimum_size = Vector2(0, 140)
	_actions.add_theme_constant_override("h_separation", 12)
	_actions.add_theme_constant_override("v_separation", 12)
	root.add_child(_actions)

## Stage geometry: the player's Beasts stand left, the foe's right; Front is nearest the centre and largest, Mid and Back step
## outwards and up (depth). Positions are presentation only; the rows themselves come from the server.
func _place_slots() -> void:
	var w := _stage.size.x
	var h := _stage.size.y
	if w <= 0.0 or h <= 0.0:
		return
	var col := {"front": 0.19, "mid": 0.33, "back": 0.45}       # distance from the centre line, share of the width
	var ground := {"front": 0.97, "mid": 0.86, "back": 0.76}    # feet line, share of the height
	for side in BattleEventPlayer.SIDES:
		for row in BattleEventPlayer.ROWS:
			var slot: Control = _slots["%s/%s" % [side, row]]
			var cx := w * 0.5 + (-1.0 if side == "player" else 1.0) * w * float(col[row])
			var bottom := h * float(ground[row])
			var sh := ROW_LABEL_H + 440.0 * float(ROW_SCALE[row])
			slot.position = Vector2(cx - 190.0, bottom - sh)
			slot.size = Vector2(380.0, sh)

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
		model.apply_event(e)
		if e.type == "capture_attempt" and bool(e.success):
			_gone[str(e.target)] = true
		_refresh()
		if d.hold > 0.0 and speed_scale > 0.0 and is_inside_tree():
			await get_tree().create_timer(minf(d.hold, 0.25) * speed_scale if fx != null else d.hold * speed_scale).timeout
			if gen != _gen:
				return
	_view = item.view
	model.sync(item.view)
	_refresh()
	_busy = not _queue.is_empty()
	if _queue.is_empty():
		_after_update()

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
		spr.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())
		spr.flip_h = u.side == "enemy"           # the art faces right; the foe faces the player
		var m := ShaderMaterial.new()
		m.shader = BattleFx.FLASH_SHADER
		spr.material = m
		anchor.add_child(spr)
		holder.resized.connect(func() -> void: anchor.position = Vector2(holder.size.x / 2.0, holder.size.y - 4.0))
	else:
		var box := ColorRect.new()          # species without approved battler art yet
		box.name = "Body"
		box.set_anchors_preset(Control.PRESET_FULL_RECT)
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
	info.add_theme_font_size_override("font_size", 14)
	v.add_child(info)
	_rigs[uid] = rig
	return rig

func _battler(species: String) -> Texture2D:
	if not BATTLER_SPECIES.has(species):
		return null
	if not _textures.has(species):
		var path := BATTLER_PATH % [species, species]
		_textures[species] = load(path) if ResourceLoader.exists(path) else null
	return _textures[species]

func _fill(rig: Panel, uid: String, row: String) -> void:
	var u: Dictionary = model.units[uid]
	var spr := rig.find_child("Sprite", true, false) as Sprite2D
	if spr != null:
		spr.scale = Vector2.ONE * float(ROW_SCALE[row])
		spr.modulate = Color(0.45, 0.45, 0.5) if u.fainted else Color.WHITE
	else:
		(rig.find_child("Body", true, false) as ColorRect).color = ELEMENT_COLORS.get(u.element, DEFAULT_COLOR).darkened(0.35 if u.fainted else 0.0)
	(rig.find_child("NameLabel", true, false) as Label).text = "PH %s  L%d%s" % [u.species.trim_prefix("beast_ph_"), u.level, "  (turn)" if uid == model.current else ""]
	var hp := rig.find_child("HpBar", true, false) as ProgressBar
	hp.max_value = u.max_hp
	hp.value = u.hp
	var info := rig.find_child("Info", true, false) as Label
	var st := ", ".join(u.statuses.map(func(s: String) -> String: return s.trim_prefix("status_")))
	info.text = "HP %d/%d  AP %d%s%s" % [u.hp, u.max_hp, u.ap, "  [defend]" if u.defending else "", ("  " + st) if st != "" else ""]

func _set_status(t: String) -> void:
	_status.text = t

func _add_log(t: String) -> void:
	_log_lines.append(t)
	if _log_lines.size() > 6:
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
	b.custom_minimum_size = Vector2(240, 64)
	b.pressed.connect(on_press)
	_actions.add_child(b)
	return b

func _add_action_button(action: Dictionary) -> void:
	match action.type:
		"basic_attack": _button("Basic Attack", _choose.bind(action))
		"card": _button(BattleEventPlayer._pretty(str(action.cardId)), _choose.bind(action))
		"defend": _button("Defend", _choose.bind(action))
		"switch": _button("Switch...", _choose.bind(action))
		"reposition": _button("Move...", _choose.bind(action))
		"capsule": _button("Throw Capsule", _choose.bind(action))
		"flee": _button("Flee", _choose.bind(action))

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
		parts.append("Caught a level %d %s" % [int(r.captured.level), str(r.captured.speciesId)])
	return ", ".join(parts)
