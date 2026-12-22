# ENG-020 (KI-ENG-041/044). Formation screen and pre-battle confirmation (documentation/design/ux/formation_setup.md §2, approved copy U3, U2, U6).
# Presentation only: it shows what the server sent and sends the player's choice back; the server validates, locks and starts the battle.
#   MODE_EDIT    out of battle: arrange the party in Front / Mid / Back plus reserve, then Save (the DEFAULT formation).
#   MODE_CONFIRM before a battle: "Your formation", the enemy preview (Q-FM4/U2: nothing beyond the first battle frame), the corrected
#                formation with a neutral note (U6), buttons Fight / Edit formation / Not now. Changes made here are for this battle only.
class_name FormationScreen
extends Control

enum Mode { EDIT, CONFIRM }

signal saved(formation: Dictionary)          # MODE_EDIT: the server accepted the new default
signal closed                                # MODE_EDIT: leave the screen
signal fight(formation: Dictionary)          # MODE_CONFIRM: {front, mid, back} for this battle; empty = the formation the server proposed
signal not_now                               # MODE_CONFIRM: cancel before confirmation (the encounter stays, see `note_for_not_now`)

const TITLE := "Your formation"
const LINE := "Positions cannot change once the battle starts."
const WILD_STAYS := "The Beast will still be here."
const POSITION_NAMES := {"front": "Front", "mid": "Mid", "back": "Back"}
## Server reason codes -> player text: DES's approved wording, verbatim (documentation/design/vs1_first_session.md §5, answers R-ENG-014).
## `{A}` is a species name. The codes stay available for logs; players never see a code. Codes without an approved text are NOT in this table
## (they fall back to `FALLBACK_TEXT`, a neutral ENG placeholder, and are listed in KI-ENG-046).
const ERROR_TEXT := {
	"formation_locked": "Positions can't be changed once the battle has started.",
	"beast_not_ready": "{A} can't be placed: it is fainted or resting.",
	"duplicate_beast": "A Beast can hold only one position.",
	"unknown_beast": "That Beast can't be used right now.",
	"no_active_beast": "Place at least one Beast in a position.",
	"reserve_too_large": "Your reserve holds up to 3 Beasts.",
	"party_too_large": "A party holds up to 6 Beasts.",
	"invalid_formation": "That formation can't be used. Check the positions.",
	"version_conflict": "Your formation was changed somewhere else. It has been reloaded.",
	"encounter_expired": "This encounter has ended.",
	"not_found": "That encounter isn't available any more.",
	"network": "Can't reach the server. Try again.",
	# DES R-ENG-016 (documentation/design/reason_codes_r_eng_016.md), director-approved 2026-12-22 (D-DES-045), messages 1-3 and 5-25, verbatim.
	# #4 `not_adjacent` is HELD and deliberately NOT here: it stays log-only with the neutral fallback. #8 `cooldown` and #25 are built in error_text.
	"blocked": "You can't go that way.",
	"occupied": "Someone is standing there.",
	"out_of_bounds": "That is the edge of the map.",
	"gated": "This way is closed for now.",
	"locked": "This Tamer isn't ready to battle you yet.",
	"done": "You have already beaten this Tamer.",
	"in_battle": "Finish your current battle first.",
	"too_far": "Move closer first.",
	"no_tamer": "Create your Tamer first.",
	"no_beasts": "You need a healthy, tamed Beast first.",
	"npc_unavailable": "This Tamer can't battle right now.",
	"poi_unavailable": "There is nothing to find here right now.",
	"unknown_npc": "That Tamer isn't here.",
	"unknown_poi": "There is nothing here.",
	"unknown_region": "This area isn't available. Try again later.",
	"battle_in_progress": "Finish your current battle or encounter first.",
	"battle_not_started": "Confirm your formation to start the battle.",
	"battle_over": "This battle has ended.",
	"not_your_turn": "It's not your turn.",
	"invalid_battle": "This battle can't be started. Try again.",
	"not_supported": "That isn't available in this test build.",
	"unknown_position": "That position can't be used.",
}
const COOLDOWN_TEXT := "This Tamer will battle you again in {t}."
const COOLDOWN_NO_TIME := "This Tamer will battle you again later."          # DES: with no retryAtMs the text ends "later"
const BEAST_NOT_READY_NO_NAME := "That Beast can't be placed: it is fainted or resting."   # DES #25, when the species name is unavailable
const ENCOUNTER_EXPIRED_WILD := "The Beast has moved on."      # DES: the wild variant of encounter_expired
const FALLBACK_TEXT := "That did not work. Try again."          # PLACEHOLDER, not DES wording: used for codes DES has not mapped

## `{t}` of the cooldown line: "2 h 5 min", "40 min" (DES). Rounded up to whole minutes, at least 1 min. `retry_at_ms` is the server's epoch time; `now_ms` the clock to compare with.
static func remaining_text(retry_at_ms: int, now_ms: int) -> String:
	var m := maxi(1, ceili(float(retry_at_ms - now_ms) / 60000.0))
	var h := m / 60
	var r := m % 60
	if h > 0 and r > 0:
		return "%d h %d min" % [h, r]
	return "%d h" % h if h > 0 else "%d min" % r

## The player-facing text for a reason code. `species` names the Beast for `{A}` (beast_not_ready); `kind` is the encounter kind ("wild" gets its own
## line for encounter_expired). The technical code is logged, never returned to the player.
static func error_text(code: String, species := "", kind := "", retry_at_ms := -1, now_ms := -1) -> String:
	if code == "":
		return ""
	if code == "cooldown":
		return COOLDOWN_TEXT.replace("{t}", remaining_text(retry_at_ms, now_ms)) if retry_at_ms >= 0 and now_ms >= 0 else COOLDOWN_NO_TIME
	if code == "beast_not_ready" and species == "":
		return BEAST_NOT_READY_NO_NAME
	if code == "encounter_expired" and kind == "wild":
		return ENCOUNTER_EXPIRED_WILD
	if not ERROR_TEXT.has(code):
		print("[reason] %s has no approved player text" % code)
		return FALLBACK_TEXT
	var t: String = ERROR_TEXT[code]
	if t.contains("{A}"):
		if species == "":
			print("[reason] %s: Beast unknown, no approved text without a name" % code)
			return FALLBACK_TEXT
		t = t.replace("{A}", beast_name(species))
	return t

var mode: Mode = Mode.EDIT
var api: Node                                 # ApiClient (MODE_EDIT)
var model: FormationModel
var setup: Dictionary = {}                    # MODE_CONFIRM: the server's view.setup
var ui := UiScale.new()

var _selected := ""
var _editing := false                         # MODE_CONFIRM: "Edit formation" pressed
var _names: Dictionary = {}                  # every party Beast id -> species id (a replaced Beast is named in the U6 note)
var _start: FormationModel                    # what the server proposed (to know whether the player changed it)
var _busy := false
var _root: VBoxContainer
var _status: Label
var _body: HBoxContainer

static func beast_name(species_id: String) -> String:
	return BattleEventPlayer._pretty(species_id)

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	_start = model.duplicate_model() if model != null else null
	_rebuild()

## MODE_EDIT entry: `f` is the server's formation view (GET /formation).
static func for_editing(f: Dictionary, api_client: Node) -> FormationScreen:
	var s := FormationScreen.new()
	s.mode = Mode.EDIT
	s.api = api_client
	s.model = FormationModel.create(f.beasts, f.positions, f.reserve, int(f.version))
	for c in f.get("corrections", []):
		s.model.highlighted[str(c.position)] = true
	return s

## MODE_CONFIRM entry: `view` is the server's setup view; `party` the server's formation `beasts` (names, levels, HP).
static func for_confirmation(view: Dictionary, party: Array) -> FormationScreen:
	var s := FormationScreen.new()
	s.mode = Mode.CONFIRM
	s.setup = view.setup
	for b in party:
		s._names[str(b.id)] = str(b.speciesId)
	var f: Dictionary = s.setup.formation
	var ids: Array = []
	for p in FormationModel.POSITIONS:
		if f.positions.get(p) != null:
			ids.append(str(f.positions[p]))
	ids.append_array(f.reserve)
	var in_battle: Array = []
	for b in party:
		if ids.has(str(b.id)):
			in_battle.append(b)
	in_battle.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return ids.find(str(a.id)) < ids.find(str(b.id)))   # the server's party order
	s.model = FormationModel.create(in_battle, f.positions, f.reserve)
	for c in s.setup.get("corrections", []):
		s.model.highlighted[str(c.position)] = true
	return s

# ---- build ------------------------------------------------------------------------------------------------------------------------

func _rebuild() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	var backdrop := ColorRect.new()
	backdrop.name = "Backdrop"
	backdrop.color = Color("20262c")               # placeholder: opaque, so whatever hosts the screen stays hidden behind it
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var safe := UiScale.safe_insets(get_viewport()) if is_inside_tree() else {"left": 0.0, "top": 0.0, "right": 0.0, "bottom": 0.0}
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 24 + int(safe[side]))      # inside the notch / gesture-bar safe area
	add_child(margin)
	_root = VBoxContainer.new()
	_root.add_theme_constant_override("separation", 12)
	margin.add_child(_root)
	_label(TITLE if mode == Mode.CONFIRM else "Formation", "Title", ui.text_px() * 2)
	_label(LINE, "Line", ui.text_px())
	var note := _correction_note()
	if note != "":
		var n := _label(note, "CorrectionNote", ui.text_px())
		n.add_theme_color_override("font_color", Color(0.95, 0.8, 0.4))
	_body = HBoxContainer.new()
	_body.add_theme_constant_override("separation", 24)
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_root.add_child(_body)
	var scroll := ScrollContainer.new()               # the lists scroll (touch drag) so Fight / Save / Close stay on screen on a short phone
	scroll.name = "Scroll"
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_body.add_child(scroll)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 10)
	scroll.add_child(left)
	_build_positions(left)
	_build_reserve(left)
	if mode == Mode.EDIT or _editing:
		_build_unassigned(left)
	if mode == Mode.CONFIRM:
		_body.add_child(_build_preview())
	_status = _label("", "Status", ui.small_px())
	_build_buttons()

func _label(text: String, node_name: String, size: int, parent: Control = null) -> Label:
	var l := Label.new()
	l.name = node_name
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
	(parent if parent != null else _root).add_child(l)
	return l

func _beast_text(id: String) -> String:
	var b: Dictionary = model.beasts[id]
	var state := ""
	if int(b.hp) <= 0:
		state = " · Fainted"
	elif not bool(b.ready):
		state = " · Needs rest"
	return "%s\nLv %d · HP %d%s" % [beast_name(str(b.speciesId)), int(b.level), int(b.hp), state]

func _cell(node_name: String, head: String, id: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.name = node_name
	b.custom_minimum_size = Vector2(maxf(260.0, ui.tap_px() * 3.6), ui.button_h() * 1.6)      # three cells + the opponent card fit a 20:9 phone
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", ui.text_px())
	b.text = "%s\n%s" % [head, _beast_text(id) if id != "" else "(empty)"]
	if id != "" and not model.is_ready(id):
		b.modulate = Color(1, 1, 1, 0.55)     # fainted or resting: listed but dimmed
	if id != "" and id == _selected:
		b.modulate = Color(0.7, 1.0, 0.7)
	b.pressed.connect(on_press)
	return b

func _editable() -> bool:
	return mode == Mode.EDIT or _editing

func _build_positions(parent: Control) -> void:
	_label("Positions", "PositionsHeader", ui.text_px(), parent)
	var row := HBoxContainer.new()
	row.name = "Positions"
	row.add_theme_constant_override("separation", 12)
	parent.add_child(row)
	for p in FormationModel.POSITIONS:
		var cell := _cell("Pos_" + p, POSITION_NAMES[p], model.positions[p], _on_position.bind(p))
		cell.disabled = not _editable() and model.positions[p] == ""
		if model.highlighted.get(p, false):
			cell.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3))   # U6: the position the server changed
			cell.tooltip_text = "Adjusted"
		row.add_child(cell)

func _build_reserve(parent: Control) -> void:
	_label("Reserve (enters at the same position when a Beast faints)", "ReserveHeader", ui.small_px(), parent)
	var row := HFlowContainer.new()
	row.name = "Reserve"
	row.add_theme_constant_override("h_separation", 12)
	row.add_theme_constant_override("v_separation", 12)
	parent.add_child(row)
	for i in range(FormationModel.RESERVE_MAX):
		var id: String = model.reserve[i] if i < model.reserve.size() else ""
		if id == "" and mode == Mode.CONFIRM:
			continue
		var cell := _cell("Res_%d" % i, "Reserve %d" % (i + 1), id, _on_reserve.bind(i))
		row.add_child(cell)

func _build_unassigned(parent: Control) -> void:
	var ids := model.unassigned()
	if ids.is_empty():
		return
	_label("Not in the formation", "UnassignedHeader", ui.small_px(), parent)
	var row := HFlowContainer.new()
	row.name = "Unassigned"
	parent.add_child(row)
	for id in ids:
		row.add_child(_cell("Un_" + id, "Available", id, _on_unassigned.bind(id)))

## Q-FM4 / U2: only the first battle frame's information: the active Beasts' species and level, the number of Beasts, and the NPC's identity.
## An entry the player has not seen is a silhouette with "?". Never: reserves, stats, cards, rarity, capture chance, rewards.
func _build_preview() -> Control:
	var card := VBoxContainer.new()
	card.name = "EnemyPreview"
	card.custom_minimum_size = Vector2(ui.tap_px() * 4.5, 0)
	card.add_theme_constant_override("separation", 8)
	var npc: Variant = setup.get("npcId")
	_label("Opponent" if npc == null else beast_name(str(npc)), "PreviewTitle", ui.text_px(), card)
	var entries: Array = setup.get("enemy", [])
	if entries.is_empty():
		entries = [{"unknown": true}]
	for e in entries:
		var panel := PanelContainer.new()
		panel.name = "Foe"
		var v := VBoxContainer.new()
		panel.add_child(v)
		if bool(e.get("unknown", false)):
			var sil := ColorRect.new()
			sil.name = "Silhouette"
			sil.color = Color(0.1, 0.1, 0.12)
			sil.custom_minimum_size = Vector2(0, ui.tap_px() * 2.0)
			v.add_child(sil)
			var q := Label.new()
			q.text = "?"
			q.name = "Unknown"
			q.add_theme_font_size_override("font_size", ui.text_px() * 2)
			q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(q)
		else:
			_label(beast_name(str(e.speciesId)), "FoeName", ui.text_px(), v)
			_label("Lv %d" % int(e.level), "FoeLevel", ui.text_px(), v)
		card.add_child(panel)
	if setup.get("npcId") == null and entries.size() > 1:
		_label("%d Beasts" % entries.size(), "FoeCount", ui.small_px(), card)
	return card

func _correction_note() -> String:
	if mode != Mode.CONFIRM:
		return ""
	var cs: Array = setup.get("corrections", [])
	if cs.is_empty():
		return ""
	var parts: Array[String] = []
	for c in cs:
		var was := beast_name(str(_species_of(str(c.was))))
		var now_id: Variant = c.get("now")
		parts.append("%s is unavailable%s" % [was, (", %s took its place" % beast_name(str(_species_of(str(now_id))))) if now_id != null else ""])
	return "Your formation was adjusted: %s." % "; ".join(parts)

func _species_of(id: String) -> String:
	return str(_names.get(id, model.beasts[id].speciesId if model.beasts.has(id) else "a Beast"))

func _build_buttons() -> void:
	var row := HBoxContainer.new()
	row.name = "Buttons"
	row.add_theme_constant_override("separation", 16)
	_root.add_child(row)
	if mode == Mode.EDIT:
		_btn(row, "Close", "Close", func() -> void: closed.emit())
		_btn(row, "Save", "Save", save_default)
		return
	var stays := _btn(row, "Not now", "NotNow", func() -> void: not_now.emit())
	stays.tooltip_text = WILD_STAYS if setup.get("kind") == "wild" else ""
	_btn(row, "Edit formation" if not _editing else "Done editing", "Edit", _toggle_edit)
	_btn(row, "Fight", "Fight", _on_fight)
	if setup.get("kind") == "wild":
		var note := _label(WILD_STAYS, "StaysNote", ui.small_px())
		note.autowrap_mode = TextServer.AUTOWRAP_OFF      # next to "Not now": the Beast will still be here

func _btn(parent: Control, text: String, node_name: String, cb: Callable) -> Button:
	var b := Button.new()
	b.name = node_name
	b.text = text
	b.custom_minimum_size = Vector2(maxf(220.0, ui.tap_px() * 3.0), ui.button_h())
	b.add_theme_font_size_override("font_size", ui.text_px())
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

# ---- interaction ------------------------------------------------------------------------------------------------------------------

func _on_position(p: String) -> void:
	if not _editable():
		return
	if _selected != "":
		_report(model.assign(_selected, p))
		_selected = ""
	elif model.positions[p] != "":
		_selected = model.positions[p]
	_after_edit()

func _on_reserve(i: int) -> void:
	if not _editable():
		return
	if _selected != "":
		if model.where(_selected) != "reserve":
			_report(model.to_reserve(_selected) if model.where(_selected) in FormationModel.POSITIONS else _into_reserve(_selected))
		_selected = ""
	elif i < model.reserve.size():
		_selected = model.reserve[i]
	_after_edit()

func _into_reserve(id: String) -> String:
	if not model.is_ready(id):
		return "beast_not_ready"
	if model.reserve.size() >= FormationModel.RESERVE_MAX:
		return "reserve_too_large"
	model.reserve.append(id)
	return ""

func _on_unassigned(id: String) -> void:
	_selected = id if _selected != id else ""
	_after_edit()

## Species of the Beast the player just tried to place (for the {A} of beast_not_ready).
func _selected_species() -> String:
	return str(model.beasts[_selected].speciesId) if _selected != "" and model.beasts.has(_selected) else ""

## Species of the first placed Beast that is not ready (the server refused a formation that holds one).
func _first_unready_species() -> String:
	var ids: Array = []
	for p in FormationModel.POSITIONS:
		ids.append(model.positions[p])
	ids.append_array(model.reserve)
	for id in ids:
		if id != "" and model.beasts.has(id) and not model.is_ready(id):
			return str(model.beasts[id].speciesId)
	return ""

func _report(code: String) -> void:
	if _status != null:
		_status.text = error_text(code, _selected_species())

func _after_edit() -> void:
	if mode == Mode.CONFIRM:
		var party_order: Array = _start.order
		model.reserve.sort_custom(func(a: String, b: String) -> bool: return party_order.find(a) < party_order.find(b))   # the server keeps party order
	var msg := _status.text if _status != null else ""
	_rebuild()
	_status.text = msg

func _toggle_edit() -> void:
	_editing = not _editing
	_selected = ""
	_rebuild()

## MODE_CONFIRM: "Fight" is the player's confirmation of what is shown (corrected formation included). Only the changed formation is sent.
func _on_fight() -> void:
	if _busy:
		return
	_busy = true
	var changed := _start != null and model.differs_from(_start)
	fight.emit(model.to_confirm_formation() if changed else {})

## Re-enables the buttons after the server refused something (the flow shows the reason).
func show_error(code: String) -> void:
	_busy = false
	if _status != null:
		_status.text = error_text(code, _first_unready_species(), str(setup.get("kind", "")))

## MODE_EDIT: stores the default formation on the server. Combat never writes this (formation_setup.md §4.4).
func save_default() -> void:
	if _busy or api == null:
		return
	_busy = true
	var p := model.to_payload()
	var r: Dictionary = await api.save_formation(p.positions, p.reserve, model.version)
	_busy = false
	if r.ok:
		model.version = int(r.data.formation.version)
		_status.text = "Formation saved."
		saved.emit(r.data.formation)
	else:
		_status.text = error_text(str(r.code), _first_unready_species())
