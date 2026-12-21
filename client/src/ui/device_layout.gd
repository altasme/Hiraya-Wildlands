# ENG-023. Phone layout check scene: the real BattleScreen on recorded battles plus a RULER overlay for the 1.2 / 1.5 cm Back-row question
# (DES battlefield_scale.md R3). The bars are computed from the DPI the device reports; that is only a guide: the evidence is a photo of the
# screen next to a physical ruler (the bars must measure 1.2 and 1.5 cm) and the Back-row Beast measured the same way. EXAMPLE DATA, placeholders.
extends Control

const FIXTURES := ["res://test/fixtures/battle_sequence.json", "res://test/fixtures/vfx_sequence.json"]

var ui: UiScale
var _screen: BattleScreen
var _info: Label
var _views: Array = []
var _index := 0

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	var f1 := FileAccess.open(FIXTURES[0], FileAccess.READ)
	_views.append(JSON.parse_string(f1.get_as_text()).first)
	var f2 := FileAccess.open(FIXTURES[1], FileAccess.READ)
	for b in JSON.parse_string(f2.get_as_text()).battles:
		_views.append(b.first)
	_show(0)
	var layer := CanvasLayer.new()
	layer.layer = 40
	add_child(layer)
	var box := VBoxContainer.new()
	layer.add_child(box)
	var toggle := Button.new()
	toggle.name = "RulerToggle"
	toggle.text = "Ruler on/off"
	toggle.custom_minimum_size = Vector2(0, ui.button_h())
	toggle.add_theme_font_size_override("font_size", ui.text_px())
	box.add_child(toggle)
	var panel := PanelContainer.new()
	panel.name = "RulerPanel"
	box.add_child(panel)
	toggle.pressed.connect(func() -> void: panel.visible = not panel.visible)
	var v := VBoxContainer.new()
	panel.add_child(v)
	_info = Label.new()
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_info.custom_minimum_size = Vector2(maxf(420.0, ui.tap_px() * 4.5), 0)
	_info.add_theme_font_size_override("font_size", ui.small_px())
	v.add_child(_info)
	var cm_px := _cm_to_canvas_px(1.0)
	for cm in [1.2, 1.5]:
		var bar := ColorRect.new()
		bar.name = "Bar_%s" % str(cm)
		bar.color = Color(1.0, 0.85, 0.2) if cm == 1.2 else Color(0.3, 0.85, 1.0)
		bar.custom_minimum_size = Vector2(cm_px * cm, maxf(10.0, ui.tap_px() * 0.18))
		bar.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(bar)
		var l := Label.new()
		l.text = "%.1f cm" % cm
		l.add_theme_font_size_override("font_size", ui.small_px())
		v.add_child(l)
	var next := Button.new()
	next.name = "NextBattle"
	next.text = "Next battle view"
	next.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	next.custom_minimum_size = Vector2(0, ui.button_h())
	next.add_theme_font_size_override("font_size", ui.text_px())
	next.pressed.connect(func() -> void: _show(_index + 1))
	v.add_child(next)
	var safe := UiScale.safe_insets(get_viewport())
	box.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.offset_right = -(8.0 + safe.right)
	box.offset_bottom = -(8.0 + safe.bottom)
	box.offset_left = box.offset_right
	box.offset_top = box.offset_bottom
	_update_info()

## Canvas px for `cm` centimetres, from the DPI the OS reports (a guide only; see the header).
func _cm_to_canvas_px(cm: float) -> float:
	var dpi := float(DisplayServer.screen_get_dpi())
	var win := float(DisplayServer.window_get_size().x)
	var to_canvas := get_viewport().get_visible_rect().size.x / maxf(1.0, win)
	return cm / 2.54 * dpi * to_canvas

func _show(i: int) -> void:
	_index = i % _views.size()
	if _screen != null:
		_screen.queue_free()
	_screen = BattleScreen.new()
	_screen.speed_scale = 0.0
	add_child(_screen)
	move_child(_screen, 0)
	_screen.show_recorded(_views[_index], [])
	_update_info()

func _update_info() -> void:
	if _info == null:
		return
	var vp := get_viewport().get_visible_rect().size
	_info.text = "RULER (guide from reported DPI; measure with a real ruler)\nview %d/%d  dpi %d  window %s  canvas %s  dp scale %.2f  art k %.2f" % [
		_index + 1, _views.size(), DisplayServer.screen_get_dpi(), DisplayServer.window_get_size(), vp, ui.canvas_per_dp, _screen._art_k if _screen != null else 0.0]
