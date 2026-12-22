# ENG-006b. Shared layout for the account screens: a centred card with a title, labelled fields,
# an error line, a primary button and a link button. Screens only collect input and show server answers.
class_name FormScreen
extends Control

## Emitted when the screen is finished. `next` is "login", "register", "tamer_creation" or "ready".
signal finished(next: String)

var session: Node            # the Session autoload (injected so tests can pass their own)
var _card: VBoxContainer
var _error: Label
var _primary: Button
var _link: Button
var _busy := false

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_card = VBoxContainer.new()
	_card.custom_minimum_size = Vector2(520, 0)
	_card.add_theme_constant_override("separation", 14)
	center.add_child(_card)

const LOGO := "res://assets/brand/hiraya__logo_cutout_v1.png"      # ART's logo (PROPOSED); shown above the game title on the account screens

func _title(text: String) -> void:
	if text == "Hiraya Wildlands" and ResourceLoader.exists(LOGO):
		var logo := TextureRect.new()
		logo.texture = load(LOGO) as Texture2D
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		logo.custom_minimum_size = Vector2(0, 90)
		_card.add_child(logo)
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", 40)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.add_child(l)

func _field(label: String, secret := false, placeholder := "") -> LineEdit:
	var l := Label.new()
	l.text = label
	_card.add_child(l)
	var e := LineEdit.new()
	e.secret = secret
	e.placeholder_text = placeholder
	e.custom_minimum_size = Vector2(0, 48)
	_card.add_child(e)
	return e

func _footer(primary_text: String, link_text: String) -> void:
	_error = Label.new()
	_error.name = "Error"
	_error.add_theme_color_override("font_color", Color(0.85, 0.2, 0.2))
	_error.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_card.add_child(_error)
	_primary = Button.new()
	_primary.name = "Primary"
	_primary.text = primary_text
	_primary.custom_minimum_size = Vector2(0, 56)
	_primary.pressed.connect(_on_primary)
	_card.add_child(_primary)
	_link = Button.new()
	_link.name = "Link"
	_link.text = link_text
	_link.flat = true
	_link.pressed.connect(_on_link)
	_card.add_child(_link)

func show_error(message: String) -> void:
	_error.text = message

func error_text() -> String:
	return _error.text

func _set_busy(b: bool) -> void:
	_busy = b
	_primary.disabled = b

func _on_primary() -> void:
	pass

func _on_link() -> void:
	pass
