# DES prototype (standalone, NOT wired into the game): Tamer Center recovery summary.
# `source` is anything with recovery_center() and start_recovery(ids, all) returning {ok, data|code}: the real ApiClient or RecoveryMock.
# Layout is a landscape two-column on wide screens and one column on narrow ones; every control is >= tap_px; keyboard: Tab/arrows move focus,
# Enter activates, R = Recover all, Esc = Close. Texts are DES PROPOSED ui.tc.* wording.
class_name RecoverySummaryScreen
extends Control

signal closed
signal party_requested          # the production Party screen is ENG's; the prototype only raises the request (parity with TamerCenterScreen)

const POTION_ID := "item_healing_potion"

var source: Object
var center: Dictionary = {}
var toast := ""
var summary: Dictionary = {}
var ui := UiScale.new()
var _root: VBoxContainer
var _tick := 0.0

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

func _unhandled_key_input(e: InputEvent) -> void:
	var k := e as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	if k.keycode == KEY_ESCAPE:
		closed.emit()
		get_viewport().set_input_as_handled()
	elif k.keycode == KEY_R and summary.get("action", "") == RecoverySummary.A_RECOVER:
		recover([], true)
		get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	_tick += dt
	if _tick < 1.0:
		return
	_tick = 0.0
	var due := false
	for b: Dictionary in center.get("beasts", []):
		if str(b.get("state", "")) == "recovering":
			b["secondsLeft"] = int(b.get("secondsLeft", 0)) - 1
			due = due or int(b["secondsLeft"]) <= 0
	if summary.get("recovering", 0) > 0:
		if due:
			reload()
		else:
			_render()

func reload() -> void:
	var r: Dictionary = await source.recovery_center()
	if not r.ok:
		toast = "Can't reach the game. Recovery keeps running." if str(r.get("code", "")) == "network" else "Something went wrong. Try again."
	else:
		var before: Array = center.get("beasts", [])
		center = r.data.get("center", {})
		for sp in RecoverySummary.newly_recovered(before, center.get("beasts", [])):
			toast = "%s has recovered." % DisplayNames.of(sp)
	summary = RecoverySummary.build(center)
	_render()

func recover(ids: Array, all := false) -> void:
	var r: Dictionary = await source.start_recovery(ids, all)
	if r.ok:
		toast = "Recovery started." if not (r.data.get("started", []) as Array).is_empty() else "Your Beasts are all healthy."
	else:
		var code := str(r.get("code", ""))
		toast = "Finish your battle first." if code == "in_battle" else ("Can't reach the game. Recovery keeps running." if code == "network" else "Something went wrong. Try again.")
	await reload()

func use_potion(beast_id: String) -> void:
	var r: Dictionary = await source.use_item(beast_id, POTION_ID)
	if r.ok:
		var u: Dictionary = r.data.get("used", {})
		toast = "Healing Potion used: HP %d to %d." % [int(u.get("hpBefore", 0)), int(u.get("hpAfter", 0))]
	else:
		toast = "Finish your battle first." if str(r.get("code", "")) == "in_battle" else "Something went wrong. Try again."
	await reload()

func _potions() -> int:
	for i: Dictionary in center.get("items", []):
		if str(i.get("itemId", "")) == POTION_ID:
			return int(i.get("qty", 0))
	return 0

func _label(text: String, size: int, parent: Node, node_name: String) -> Label:
	var l := Label.new()
	l.name = node_name
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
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

static func badge(b: Dictionary) -> String:
	match str(b.get("state", "")):
		"healthy": return "Healthy"
		"damaged": return "Damaged"
		"fainted": return "Fainted"
		"recovering": return "Recovering %s" % RecoverySummary.clock(int(b.get("secondsLeft", 0) if b.get("secondsLeft", null) != null else 0))
	return ""

func _render() -> void:
	if _root == null:
		return
	for c in _root.get_children():
		_root.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	_root.add_child(head)
	_label("Tamer Center", ui.text_px() + 8, head, "Title").size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button("Party", head, "Party", func() -> void: party_requested.emit())
	_button("Close (Esc)", head, "Close", func() -> void: closed.emit())
	if center.is_empty():
		_label(toast if toast != "" else "Loading...", ui.text_px(), _root, "Loading")
		return
	var wide := get_viewport().get_visible_rect().size.x >= get_viewport().get_visible_rect().size.y * 1.4   # landscape phone or desktop: summary left, party right
	var body: BoxContainer = HBoxContainer.new() if wide else VBoxContainer.new()
	body.name = "Body"
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 16)
	_root.add_child(body)
	var side := VBoxContainer.new()
	side.name = "Summary"
	side.add_theme_constant_override("separation", 8)
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	side.size_flags_stretch_ratio = 0.8
	body.add_child(side)
	_label(summary.headline, ui.text_px() + 4, side, "Headline")
	if str(summary.hint) != "":
		_label(summary.hint, ui.small_px(), side, "Hint")
	_label("Need recovery %d   Recovering %d   Healthy %d" % [summary.need, summary.recovering, summary.healthy], ui.small_px(), side, "Counts")
	var primary: Button
	match str(summary.action):
		RecoverySummary.A_RECOVER: primary = _button("Recover all (R)", side, "Primary", func() -> void: recover([], true))
		RecoverySummary.A_WAIT: primary = _button("Recovering... %s" % RecoverySummary.clock(int(summary.next_ready)), side, "Primary", func() -> void: pass, true)
		RecoverySummary.A_LEAVE: primary = _button("Back to the world", side, "Primary", func() -> void: closed.emit())
	if toast != "":
		_label(toast, ui.text_px(), side, "Toast")
	var times: Dictionary = center.get("times", {})
	if times.has("damagedSeconds"):          # read from the server, never hard-coded here
		_label("Recovery takes %s for a damaged Beast and %s for a fainted one." % [RecoverySummary.clock(int(times.damagedSeconds)), RecoverySummary.clock(int(times.faintedSeconds))], ui.small_px(), side, "Times")
	_label("Healing Potions: %d" % _potions(), ui.small_px(), side, "Potions")
	_label("Beast Candy: purchases are not available yet.", ui.small_px(), side, "Candy")
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(scroll)
	var list := VBoxContainer.new()
	list.name = "Beasts"
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 8)
	scroll.add_child(list)
	for b: Dictionary in center.get("beasts", []):
		var row := HBoxContainer.new()
		row.name = "Row_" + str(b.get("beastId", ""))
		list.add_child(row)
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(col)
		_label("%s  L%d  %s" % [DisplayNames.of(str(b.get("speciesId", ""))), int(b.get("level", 0)), badge(b)], ui.text_px(), col, "Info")
		var hp := HBoxContainer.new()
		col.add_child(hp)
		var bar := ProgressBar.new()
		bar.name = "Hp"
		bar.max_value = maxf(1.0, float(b.get("maxHp", 1)))
		bar.value = float(b.get("hp", 0))
		bar.custom_minimum_size = Vector2(0, ui.small_px() + 6.0)
		bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.show_percentage = false
		hp.add_child(bar)
		var ht := _label("%d/%d" % [int(b.get("hp", 0)), int(b.get("maxHp", 0))], ui.small_px(), hp, "HpText")
		ht.autowrap_mode = TextServer.AUTOWRAP_OFF
		if str(b.get("state", "")) in ["damaged", "fainted"]:
			var rb := _button("Recover", row, "Recover", recover.bind([str(b.get("beastId", ""))]))
			rb.custom_minimum_size.x = ui.tap_px() * 1.8
			if _potions() > 0 and str(b.get("state", "")) == "damaged":
				var pb := _button("Potion", row, "Potion", use_potion.bind(str(b.get("beastId", ""))))
				pb.custom_minimum_size.x = ui.tap_px() * 1.8
	if primary != null and not primary.disabled:
		primary.grab_focus()
