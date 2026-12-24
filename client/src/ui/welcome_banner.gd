# Defeat-return banner (DES D-DES-099/105, PROPOSED wording ui.tc.welcome_back + ui.tc.welcome_back_hint). Non-blocking top banner, max 2 lines,
# dismissible, closes itself after `seconds`. DES-owned and isolated; shown only through GuidanceOverlay and only when the caller allows PROPOSED text.
class_name WelcomeBanner
extends Control

signal dismissed

const T_TITLE := "Welcome back."                                              # ui.tc.welcome_back (PROPOSED)
const T_HINT := "Your Beasts need recovery. Open the Tamer Center to heal them."   # ui.tc.welcome_back_hint (PROPOSED)
var seconds := 5.0
var show_hint := true
var ui := UiScale.new()

func _ready() -> void:
	ui = UiScale.from_viewport(get_viewport())
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var anchor := MarginContainer.new()
	anchor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	for side in ["margin_top", "margin_left", "margin_right"]:
		anchor.add_theme_constant_override(side, int(ui.small_px()))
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
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(col)
	var t := Label.new()
	t.name = "Title"
	t.text = T_TITLE
	t.add_theme_font_size_override("font_size", ui.text_px())
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(t)
	if show_hint:
		var h := Label.new()
		h.name = "Hint"
		h.text = T_HINT
		h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		h.add_theme_font_size_override("font_size", ui.small_px())
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_child(h)
	var x := Button.new()
	x.name = "Dismiss"
	x.text = "OK"
	x.custom_minimum_size = Vector2(ui.tap_px() * 1.5, ui.tap_px())
	x.add_theme_font_size_override("font_size", ui.text_px())     # first phone-size render showed a tiny OK: size it like every other button
	x.pressed.connect(_close)
	row.add_child(x)
	if seconds > 0.0:
		get_tree().create_timer(seconds).timeout.connect(_close)

func _close() -> void:
	if is_queued_for_deletion():
		return
	dismissed.emit()
	queue_free()
