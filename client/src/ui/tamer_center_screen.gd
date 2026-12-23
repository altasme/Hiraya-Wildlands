# Tamer Center screen for the playable demo (DES documentation/design/ux/tamer_center_demo_spec.md, TC-F1, F2, F3, F5). Presentation only: every state,
# time and count comes from GET /recovery and POST /recovery/start; the screen never decides who is damaged, how long recovery takes or what a potion heals.
# Texts are the spec's PROPOSED wording (ui.tc.*) or marked ENG placeholder.
class_name TamerCenterScreen
extends Control

signal closed
signal party_requested

const TITLE := "Tamer Center"
const T_LOADING := "Loading..."
const T_ALL_HEALTHY := "Your Beasts are all healthy."          # spec §4
const T_OFFLINE := "Can't reach the game. Recovery keeps running."   # spec §4
const T_IN_BATTLE := "Finish your battle first."                # spec §4
const T_ERROR := "Something went wrong. Try again."             # DES ux.err.generic
const T_RECOVER := "Recover"                                    # ENG placeholder
const T_RECOVER_ALL := "Recover all"                            # ENG placeholder
const T_PARTY := "Party"                                        # spec TC-F3
const T_CLOSE := "Close"                                        # ENG placeholder
const T_POTION := "Use Healing Potion"                          # ENG placeholder
const T_CANDY := "Beast Candy: purchases are not available yet."   # spec §3
const T_NO_EMPTY := "You have no Beasts yet."                   # ENG placeholder
const POTION_ID := "item_healing_potion"

var api: Node                       # ApiClient
var center: Dictionary = {}
var toast := ""
var ui := UiScale.new()

var _root: VBoxContainer
var _acc_ms := 0                              # milliseconds since the last whole second was counted
var _last_ms := Time.get_ticks_msec()

static func state_text(b: Dictionary) -> String:
	match str(b.get("state", "")):
		"healthy": return "Healthy"
		"damaged": return "Damaged"
		"fainted": return "Fainted"
		"recovering": return "Recovering %s" % clock_text(int(b.get("secondsLeft", 0) if b.get("secondsLeft", null) != null else 0))
	return ""

static func clock_text(seconds: int) -> String:
	return "%02d:%02d" % [maxi(seconds, 0) / 60, maxi(seconds, 0) % 60]

## The per-Beast "Recover" button is offered only for a Beast the server calls damaged or fainted.
static func needs_recovery(b: Dictionary) -> bool:
	return str(b.get("state", "")) in ["damaged", "fainted"]

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var safe := UiScale.safe_insets(get_viewport())
	_root = VBoxContainer.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.offset_left = safe.left + 16.0
	_root.offset_top = safe.top + 8.0
	_root.offset_right = -(safe.right + 16.0)
	_root.offset_bottom = -(safe.bottom + 8.0)
	_root.add_theme_constant_override("separation", 10)
	add_child(_root)
	await reload()

func _process(_dt: float) -> void:
	var now := Time.get_ticks_msec()                # the countdown follows the wall clock, so a slow frame rate or a throttled background tab does not slow it
	_acc_ms += now - _last_ms
	_last_ms = now
	if _acc_ms < 1000:
		return
	var secs := _acc_ms / 1000
	_acc_ms = _acc_ms % 1000
	var any := false                              # a running timer: count down locally, ask the server when one reaches zero
	var due := false
	for b: Dictionary in center.get("beasts", []):
		if str(b.get("state", "")) == "recovering":
			any = true
			b["secondsLeft"] = int(b.get("secondsLeft", 0)) - secs
			due = due or int(b["secondsLeft"]) <= 0
	if any:
		if due:
			reload()
		else:
			_render()

func reload() -> void:
	var r: Dictionary = await api.recovery_center()
	if not r.ok:
		toast = T_OFFLINE if str(r.get("code", "")) == "network" else T_ERROR
	else:
		center = r.data.get("center", {})
	_render()

func recover(ids: Array, all := false) -> void:
	var r: Dictionary = await api.start_recovery(ids, all)
	if r.ok:
		var started: Array = r.data.get("started", [])
		toast = "Recovery started." if not started.is_empty() else T_ALL_HEALTHY
	else:
		var code := str(r.get("code", ""))
		toast = T_IN_BATTLE if code == "in_battle" else (T_OFFLINE if code == "network" else T_ERROR)
	await reload()

func use_potion(beast_id: String) -> void:
	var r: Dictionary = await api.use_item(beast_id, POTION_ID)
	if r.ok:
		var u: Dictionary = r.data.get("used", {})
		toast = "Healing Potion used: HP %d to %d." % [int(u.get("hpBefore", 0)), int(u.get("hpAfter", 0))]
	else:
		toast = T_IN_BATTLE if str(r.get("code", "")) == "in_battle" else T_ERROR
	await reload()

func _label(text: String, size: int, parent: Node, node_name := "") -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
	if node_name != "":
		l.name = node_name
	parent.add_child(l)
	return l

func _button(text: String, parent: Node, node_name: String, cb: Callable, disabled := false) -> Button:
	var b := Button.new()
	b.name = node_name
	b.text = text
	b.disabled = disabled
	b.custom_minimum_size = Vector2(ui.tap_px() * 2.5, ui.button_h())
	b.add_theme_font_size_override("font_size", ui.text_px())
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

func _render() -> void:
	if _root == null:
		return
	for c in _root.get_children():
		_root.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	_root.add_child(head)
	var t := _label(TITLE, ui.text_px() + 8, head, "Title")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(T_PARTY, head, "Party", func() -> void: party_requested.emit())
	_button(T_CLOSE, head, "Close", func() -> void: closed.emit())
	if center.is_empty():
		_label(T_LOADING if toast == "" else toast, ui.text_px(), _root, "Loading")
		return
	var beasts: Array = center.get("beasts", [])
	var any_need := false
	for b: Dictionary in beasts:
		any_need = any_need or needs_recovery(b)
	if beasts.is_empty():
		_label(T_NO_EMPTY, ui.text_px(), _root, "Empty")
	elif not any_need and not _any_recovering(beasts):
		_label(T_ALL_HEALTHY, ui.text_px(), _root, "AllHealthy")
	_button(T_RECOVER_ALL, _root, "RecoverAll", func() -> void: recover([], true), not any_need)
	if toast != "":
		_label(toast, ui.text_px(), _root, "Toast")
	var times: Dictionary = center.get("times", {})
	if times.has("damagedSeconds"):
		_label("Recovery takes %s for a damaged Beast and %s for a fainted one." % [clock_text(int(times.damagedSeconds)), clock_text(int(times.faintedSeconds))], ui.small_px(), _root, "Times")
	var potions := _potions()
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_root.add_child(scroll)
	var list := VBoxContainer.new()
	list.name = "Beasts"
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for b: Dictionary in beasts:
		var row := HBoxContainer.new()
		row.name = "Row_" + str(b.get("beastId", ""))
		list.add_child(row)
		var info := _label("%s  L%d   HP %d / %d   %s" % [DisplayNames.of(str(b.get("speciesId", ""))), int(b.get("level", 0)), int(b.get("hp", 0)), int(b.get("maxHp", 0)), state_text(b)], ui.text_px(), row, "Info")
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if needs_recovery(b):
			_button(T_RECOVER, row, "Recover", recover.bind([str(b.get("beastId", ""))]))
			if potions > 0 and str(b.get("state", "")) == "damaged":
				_button(T_POTION, row, "Potion", use_potion.bind(str(b.get("beastId", ""))))
	_label("Healing Potions: %d" % potions, ui.small_px(), _root, "Potions")
	_label(T_CANDY, ui.small_px(), _root, "Candy")

func _any_recovering(beasts: Array) -> bool:
	for b: Dictionary in beasts:
		if str(b.get("state", "")) == "recovering":
			return true
	return false

func _potions() -> int:
	for i: Dictionary in center.get("items", []):
		if str(i.get("itemId", "")) == POTION_ID:
			return int(i.get("qty", 0))
	return 0
