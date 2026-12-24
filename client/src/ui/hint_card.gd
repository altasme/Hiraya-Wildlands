# Dismissible one-shot hint card (DES prototype_strings_v1.json ui.hint.*). DES-owned, isolated: nothing in WorldScene or the battle flow calls it yet.
# Rules (vs1_first_session.md): max 2 lines, shown once per key, dismissible, never blocks input (mouse_filter IGNORE except the dismiss button).
# The client invents no rule: text is fixed per key and "shown once" is tracked by the caller-owned `seen` Dictionary (persistence is ENG's call).
# Hook contract for ENG (not wired): on the Warden challenge confirmation view (kind "npc", npc id npc_ph_04) call
#   `if HintCard.should_show(HintCard.H10, seen): host.add_child(HintCard.make(HintCard.H10, seen))`
class_name HintCard
extends Control

signal dismissed(key: String)

const H10 := "ui.hint.h10"
## Approved text only. PROPOSED hints (ui.hint.round30, ui.hint.h8_demo) are deliberately NOT here until the director approves them.
const TEXT := {
	"ui.hint.h10": "Beasts around Level 7 do best. Mix different Beast types and try another order if you lose.",
}
const MAX_LINES := 2

var key := ""
var ui := UiScale.new()

## True if the key has approved text and was not shown yet.
static func should_show(k: String, seen: Dictionary) -> bool:
	return TEXT.has(k) and not bool(seen.get(k, false))

## Builds the card and marks the key as seen at once (shown once even if the player never taps dismiss).
static func make(k: String, seen: Dictionary) -> HintCard:
	var c := HintCard.new()
	c.key = k
	seen[k] = true
	return c

func _ready() -> void:
	ui = UiScale.from_viewport(get_viewport())
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var anchor := MarginContainer.new()
	anchor.name = "Anchor"
	anchor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	anchor.add_theme_constant_override("margin_top", int(ui.small_px()))
	anchor.add_theme_constant_override("margin_left", int(ui.small_px()))
	anchor.add_theme_constant_override("margin_right", int(ui.small_px()))
	add_child(anchor)
	var panel := PanelContainer.new()
	panel.name = "Card"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor.add_child(panel)
	var pad := MarginContainer.new()
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		pad.add_theme_constant_override(side, int(ui.small_px() * 0.6))
	panel.add_child(pad)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_child(row)
	var l := Label.new()
	l.name = "Text"
	l.text = str(TEXT.get(key, ""))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.max_lines_visible = MAX_LINES
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", ui.small_px())
	row.add_child(l)
	var x := Button.new()
	x.name = "Dismiss"
	x.text = "OK"
	x.custom_minimum_size = Vector2(ui.tap_px() * 1.5, ui.tap_px())
	x.add_theme_font_size_override("font_size", ui.text_px())     # first phone-size render showed a tiny OK: size it like every other button
	x.pressed.connect(func() -> void:
		dismissed.emit(key)
		queue_free())
	row.add_child(x)
