# ENG-023. Main scene of the Android/Web device-capture build (feature tag device_preview): a menu of the capture scenes, so one APK covers the
# battle/VFX capture, the phone layout + ruler check and the formation screens. A "Hub" button (top right, inside the safe area) returns here.
# Debug build for testing only: no server, example data, placeholders. Nothing here is a game result.
class_name DeviceHub
extends Control

const ENTRIES := [
	["1  Battle UI + VFX capture (recorded battles)", "res://scenes/device_capture.tscn"],
	["2  Battlefield layout + ruler (Back-row size check)", "res://scenes/device_layout.tscn"],
	["3  Formation and pre-battle confirmation screens", "res://scenes/device_formation.tscn"],
]

var ui: UiScale
var _menu: Control
var _open: Node
var _back: Button

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var safe := UiScale.safe_insets(get_viewport())
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, 24 + int(safe[side]))
	add_child(m)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 16)
	m.add_child(v)
	_menu = m
	var t := Label.new()
	t.text = "HIRAYA WILDLANDS - device capture build (DEBUG, placeholders, no server)"
	t.add_theme_font_size_override("font_size", ui.text_px())
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(t)
	for e in ENTRIES:
		var b := Button.new()
		b.name = "Entry_" + str(e[1]).get_file().get_basename()
		b.text = e[0]
		b.custom_minimum_size = Vector2(0, ui.button_h() * 1.3)
		b.add_theme_font_size_override("font_size", ui.text_px())
		b.pressed.connect(open_scene.bind(e[1]))
		v.add_child(b)
	_back = Button.new()
	_back.name = "HubButton"
	_back.text = "Hub"
	_back.visible = false
	_back.custom_minimum_size = Vector2(ui.tap_px() * 2.0, ui.button_h())
	_back.add_theme_font_size_override("font_size", ui.text_px())
	_back.pressed.connect(close_scene)
	var layer := CanvasLayer.new()
	layer.layer = 50
	add_child(layer)
	layer.add_child(_back)
	_back.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_back.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_back.offset_right = -(8.0 + safe.right)
	_back.offset_top = 8.0 + safe.top
	_back.offset_left = _back.offset_right
	get_tree().set_auto_accept_quit(false)

func open_scene(path: String) -> void:
	if _open != null:
		return
	var s: Node = (load(path) as PackedScene).instantiate()
	_open = s
	_menu.visible = false
	add_child(s)
	_back.visible = true

func close_scene() -> void:
	if _open != null:
		_open.queue_free()
		_open = null
	_menu.visible = true
	_back.visible = false

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:      # Android back gesture
		if _open != null:
			close_scene()
		else:
			get_tree().quit()
