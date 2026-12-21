# ENG-017. Wallet (documentation/design/ux/wallet.md): the BC and BE balances and the last entries of each ledger. Presentation only:
# numbers come from the server and are shown as received; the client never adds, converts or predicts. No PHP figure is ever shown for BE.
class_name WalletScreen
extends Control

signal closed

var api: Node            # ApiClient (injected for tests)
var _card: VBoxContainer
var _last: Dictionary = {}        # last wallet the server sent, shown stale when offline
var _status: Label

## 1250 -> "1,250"
static func grouped(n: int) -> String:
	var neg := n < 0
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if neg else "") + s + out

static func bc_text(n: int) -> String:
	return "%s BC" % grouped(n)

## BE keeps up to 6 decimals, trailing zeros trimmed, thousands grouped on the whole part.
static func be_text(micro: int) -> String:
	var whole := micro / 1000000
	var frac := ("%06d" % (micro % 1000000)).rstrip("0")
	return "%s%s BE" % [grouped(whole), "" if frac == "" else "." + frac]

## Reason keys from the server -> words. Never a raw id (wallet.md).
static func reason_text(reason: String) -> String:
	match reason:
		"battle_reward": return "Victory"
		"discovery": return "Discovery"
		"capture_bonus": return "Capture bonus"
		"healing_potion_purchase": return "Healing Potion"
		"harvest": return "Harvest"
		_: return reason.replace("_", " ").capitalize()

static func entry_text(e: Dictionary, bc: bool) -> String:
	var amount := int(e.amount)
	var shown := (bc_text(absi(amount)) if bc else be_text(absi(amount)))
	return "%s%s  %s" % ["+" if amount > 0 else "−", shown, reason_text(str(e.reason))]

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_card = VBoxContainer.new()
	_card.custom_minimum_size = Vector2(620, 0)
	_card.add_theme_constant_override("separation", 10)
	center.add_child(_card)
	refresh()

func _label(text: String, node_name: String, size := 20) -> Label:
	var l := Label.new()
	l.name = node_name
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
	_card.add_child(l)
	return l

func refresh() -> void:
	var r: Dictionary = await api.wallet()
	if r.ok:
		_last = r.data.wallet
		_build(false)
	elif _last.is_empty():
		_build(true)     # nothing known yet: placeholders, no numbers
	else:
		_build(true)

func _build(offline: bool) -> void:
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	_label("Wallet", "Title", 34)
	var known := not _last.is_empty()
	_label(bc_text(int(_last.bc)) if known else "— BC", "BcBalance", 28)
	_label("Gained in play", "BcHint", 14)
	_label(be_text(int(_last.be.availableMicro)) if known else "— BE", "BeBalance", 28)
	_label("From harvesting", "BeHint", 14)
	if known and int(_last.bc) == 0 and int(_last.be.availableMicro) == 0 and _last.bcActivity.is_empty() and _last.beActivity.is_empty():
		_label("Nothing here yet. BC is earned in play; BE comes from harvesting.", "ZeroHint", 14)
	if known:
		for e in _last.bcActivity:
			_label(entry_text(e, true), "BcEntry", 16)
		for e in _last.beActivity:
			_label(entry_text(e, false), "BeEntry", 16)
	_label("Reference values are not payouts.", "Note", 14)
	var wd := Button.new()
	wd.name = "Withdraw"
	wd.text = "Withdraw – soon"
	wd.disabled = true      # withdrawals_enabled is off (CA: needs client approval); shown, not hidden
	_card.add_child(wd)
	_label("Withdrawals open later.", "WithdrawNote", 14)
	if offline:
		_status = _label("Can't reach the game. Showing the last known balance.", "Offline", 16)
		var retry := Button.new()
		retry.name = "Retry"
		retry.text = "Retry"
		retry.pressed.connect(refresh)
		_card.add_child(retry)
	var close := Button.new()
	close.name = "Close"
	close.text = "Close"
	close.pressed.connect(func() -> void: closed.emit())
	_card.add_child(close)
