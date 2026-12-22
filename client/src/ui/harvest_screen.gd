# ENG-016. Harvest summary and confirmation (GDD §6.5, documentation/design/ux/harvest.md). Presentation only: every figure comes from
# the server's preview and result, nothing is computed here. Shows the Beast, rarity, level, BE reward, that harvesting is permanent and
# that the Beast cannot be recovered; Cancel has the default focus; the harvest is sent only after a 1.5 s press-and-hold.
class_name HarvestScreen
extends Control

## `harvested` is true when the server confirmed the harvest; the caller refreshes the collection either way.
signal finished(harvested: bool)

var api: Node                       # ApiClient (injected so tests can pass their own)
var preview: Dictionary = {}        # the server's harvest-preview
var beast_name: String = ""         # display name; placeholder until the client has a content database (KI-ENG-019)
var tracker := HoldTracker.new()

var _idem_key := ""                 # one per harvest attempt; reused on retry so the server never pays twice
var _busy := false
var _done := false
var _card: VBoxContainer
var _status: Label
var _cancel: Button
var _hold: Button
var _ring: ProgressBar

# ---- formatting (integer arithmetic only; D-19 display rules apply when the client has them) ---------------------------------------

## micro-BE -> "2 BE" or "2.5 BE" (trailing zeros dropped)
static func be_text(micro: int) -> String:
	var whole := micro / 1000000
	var frac := micro % 1000000
	if frac == 0:
		return "%d BE" % whole
	var f := ("%06d" % frac).rstrip("0")
	return "%d.%s BE" % [whole, f]

## centavos -> "₱600" or "₱312.50"
static func php_text(centavos: int) -> String:
	if centavos % 100 == 0:
		return "₱%d" % (centavos / 100)
	return "₱%d.%02d" % [centavos / 100, centavos % 100]

static func new_uuid() -> String:
	var b := Crypto.new().generate_random_bytes(16)
	b[6] = (b[6] & 0x0f) | 0x40
	b[8] = (b[8] & 0x3f) | 0x80
	var h := b.hex_encode()
	return "%s-%s-%s-%s-%s" % [h.substr(0, 8), h.substr(8, 4), h.substr(12, 4), h.substr(16, 4), h.substr(20, 12)]

# ---- build -------------------------------------------------------------------------------------------------------------------------

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_card = VBoxContainer.new()
	_card.custom_minimum_size = Vector2(560, 0)
	_card.add_theme_constant_override("separation", 12)
	center.add_child(_card)
	_idem_key = new_uuid()
	if beast_name == "":
		beast_name = DisplayNames.of(str(preview.get("speciesId", "")))
	_build_summary()

func _label(text: String, node_name: String, size := 22) -> Label:
	var l := Label.new()
	l.name = node_name
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
	_card.add_child(l)
	return l

func _button(text: String, node_name: String) -> Button:
	var b := Button.new()
	b.name = node_name
	b.text = text
	b.custom_minimum_size = Vector2(0, 56)
	_card.add_child(b)
	return b

func _build_summary() -> void:
	_label("Harvest %s?" % beast_name, "Title", 36)
	_label("%s · Level %d" % [str(preview.get("rarity", "")).capitalize(), int(preview.get("level", 0))], "Facts")
	if not bool(preview.get("eligible", false)):
		_label(_ineligible_text(str(preview.get("reason", ""))), "Reason")
		_cancel = _button("Close", "Cancel")
		_cancel.pressed.connect(func() -> void: finished.emit(false))
		_cancel.grab_focus()
		return
	var reward := _label("You receive: %s" % be_text(int(preview.beMicro)), "Reward", 28)
	reward.add_theme_color_override("font_color", Color(0.95, 0.85, 0.35))
	_label("(reference value %s – not a payout)" % php_text(int(preview.phpReferenceCentavos)), "Reference", 16)
	var nxt: Variant = preview.get("next")
	if nxt is Dictionary and (nxt as Dictionary).get("beMicro") != null:
		_label("Next tier at Level %d: %s (%d levels to go)" % [int(nxt.tier), be_text(int(nxt.beMicro)), int(nxt.levelsRemaining)], "Next")
	_label("⚠ Harvesting is PERMANENT.", "WarnPermanent")
	_label("⚠ This Beast cannot be recovered, traded back or re-tamed.", "WarnUnrecoverable")
	_status = _label("", "Status", 18)
	_ring = ProgressBar.new()
	_ring.name = "HoldProgress"
	_ring.max_value = 1.0
	_ring.step = 0.01
	_ring.show_percentage = false
	_card.add_child(_ring)
	_cancel = _button("Cancel", "Cancel")
	_cancel.pressed.connect(func() -> void: finished.emit(false))
	_hold = _button("Hold to harvest permanently", "Hold")
	_hold.button_down.connect(func() -> void: press_hold(Time.get_ticks_msec()))
	_hold.button_up.connect(release_hold)
	_cancel.grab_focus()   # the safe choice has the default focus (UX harvest.md)

func _ineligible_text(reason: String) -> String:
	match reason:
		"too_low": return "Harvest unlocks at Level 10."
		"in_battle": return "This Beast is busy right now."
		_: return "Only tamed Beasts can be harvested."

# ---- hold and send -----------------------------------------------------------------------------------------------------------------

func press_hold(now_ms: int) -> void:
	if _busy or _done or _hold == null:   # ineligible Beasts have no hold button
		return
	tracker.press(now_ms)

func release_hold() -> void:
	tracker.release()
	if _ring:
		_ring.value = 0.0

## Called every frame (and directly by tests with a fake clock). Sends the harvest when the hold completes.
func tick(now_ms: int) -> void:
	if _ring and tracker.is_holding():
		_ring.value = tracker.progress(now_ms)
	if tracker.update(now_ms):
		_send()

func _process(_delta: float) -> void:
	tick(Time.get_ticks_msec())

func _send() -> void:
	_busy = true
	_hold.disabled = true
	_cancel.disabled = true
	_status.text = "Harvesting…"
	var r: Dictionary = await api.harvest(str(preview.beastId), _idem_key, int(preview.beMicro))
	_busy = false
	if r.ok:
		_show_result(r.data.harvest)
		return
	tracker.reset()
	_ring.value = 0.0
	_cancel.disabled = false
	match str(r.code):
		"network", "http_502", "http_503", "http_504":
			_hold.disabled = false
			_status.text = "We couldn't confirm. Your Beast is safe until you see the result. Hold again to retry."   # same idem key
		"in_battle":
			_status.text = "This Beast is busy right now."
			_hold.disabled = true
		_:
			_status.text = "This Beast can't be harvested any more."
			_hold.disabled = true

func _show_result(h: Dictionary) -> void:
	_done = true
	for c in _card.get_children():
		c.queue_free()
	_label("%s was harvested" % beast_name, "ResultTitle", 36)
	_label("You received %s" % be_text(int(h.beMicro)), "ResultReward", 28)
	_label("New BE balance: %s" % be_text(int(h.balanceBeAvailableMicro)), "ResultBalance")
	var ok := _button("Continue", "Continue")
	ok.pressed.connect(func() -> void: finished.emit(true))
	ok.grab_focus()
