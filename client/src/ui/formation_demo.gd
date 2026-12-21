# ENG-020. Review aid: renders the formation screen and the pre-battle confirmation from fixed example data (no server) and, when
# HIRAYA_SHOT_DIR is set, saves one PNG per state and quits. Example data only: names are placeholders, figures are not game values.
extends Control

const PARTY := [
	{"id": "b0", "speciesId": "beast_ph_01", "level": 12, "hp": 46, "ready": true},
	{"id": "b1", "speciesId": "beast_ph_02", "level": 11, "hp": 41, "ready": true},
	{"id": "b2", "speciesId": "beast_ph_03", "level": 9, "hp": 33, "ready": true},
	{"id": "b3", "speciesId": "beast_ph_01", "level": 8, "hp": 29, "ready": true},
	{"id": "b4", "speciesId": "beast_ph_02", "level": 6, "hp": 0, "ready": false},
]

## Device build: show one state at a time and step through them with a button (no autoplay, no quit).
@export var device_mode := false
var _state_i := 0
const STATES := ["edit", "confirm_wild", "confirm_wild_edit", "confirm_adjusted", "confirm_npc", "confirm_unknown"]

func _ready() -> void:
	if device_mode:
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_show(STATES[0])
		return
	var dir := OS.get_environment("HIRAYA_SHOT_DIR")
	var states := ["edit", "confirm_wild", "confirm_wild_edit", "confirm_adjusted", "confirm_npc", "confirm_unknown"]
	for s in states:
		_show(s)
		for i in 4:
			await get_tree().process_frame
		if dir != "":
			get_viewport().get_texture().get_image().save_png("%s/formation_%s.png" % [dir, s])
	if dir != "":
		get_tree().quit()

func _show(state: String) -> void:
	for c in get_children():
		c.queue_free()
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var f := {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3"]}
	var wild := {"encounterId": "e1", "kind": "wild", "habitat": "hab_dense_forest", "npcId": null, "corrections": [],
		"enemy": [{"uid": "wild_1", "speciesId": "beast_ph_04", "level": 3}], "formation": f}
	var screen: FormationScreen
	match state:
		"edit":
			screen = FormationScreen.for_editing({"positions": f.positions, "reserve": f.reserve, "version": 3, "beasts": PARTY, "corrections": []}, null)
		"confirm_wild":
			screen = FormationScreen.for_confirmation({"id": "e1", "setup": wild}, PARTY)
		"confirm_wild_edit":
			screen = FormationScreen.for_confirmation({"id": "e1", "setup": wild}, PARTY)
			screen._editing = true
			screen._selected = "b0"
		"confirm_adjusted":
			var adj := wild.duplicate(true)
			adj.formation = {"positions": {"front": "b0", "mid": "b3", "back": "b2"}, "reserve": ["b1"]}
			adj.corrections = [{"position": "mid", "was": "b4", "now": "b3"}]
			screen = FormationScreen.for_confirmation({"id": "e1", "setup": adj}, PARTY)
		"confirm_npc":
			var npc := wild.duplicate(true)
			npc.kind = "npc"
			npc.npcId = "npc_ph_02"
			npc.enemy = [{"uid": "n1", "speciesId": "beast_ph_05", "level": 7}, {"uid": "n2", "speciesId": "beast_ph_01", "level": 6}]
			screen = FormationScreen.for_confirmation({"id": "e2", "setup": npc}, PARTY)
		_:
			var unk := wild.duplicate(true)
			unk.enemy = [{"unknown": true}]
			screen = FormationScreen.for_confirmation({"id": "e3", "setup": unk}, PARTY)
	add_child(screen)
	if device_mode:
		_add_next_button()

## Device build: a small button (bottom right, above the screens' own buttons' row) that shows the next state.
func _add_next_button() -> void:
	var ui := UiScale.from_viewport(get_viewport())
	var safe := UiScale.safe_insets(get_viewport())
	var b := Button.new()
	b.name = "NextState"
	b.text = "Next state (%d/%d)" % [_state_i + 1, STATES.size()]
	b.custom_minimum_size = Vector2(ui.tap_px() * 4.0, ui.button_h())
	b.add_theme_font_size_override("font_size", ui.text_px())
	b.pressed.connect(func() -> void:
		_state_i = (_state_i + 1) % STATES.size()
		_show(STATES[_state_i]))
	add_child(b)
	b.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	b.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	b.grow_vertical = Control.GROW_DIRECTION_BEGIN
	b.offset_right = -(24.0 + safe.right)
	b.offset_bottom = -(24.0 + safe.bottom)
	b.offset_left = b.offset_right
	b.offset_top = b.offset_bottom
