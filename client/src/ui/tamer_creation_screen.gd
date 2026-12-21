# ENG-006b. Tamer creation: name + the five GDD 3.2 appearance choices.
# PLACEHOLDER OPTIONS: the real option ids are DES/ART content that does not exist yet (R-ENG-005, KI-ENG-011).
# When it does, replace OPTIONS with data loaded from the content files; nothing else here changes.
class_name TamerCreationScreen
extends FormScreen

const OPTIONS := {
	"body_type": ["body_ph_01", "body_ph_02", "body_ph_03"],
	"skin_tone": ["skin_ph_01", "skin_ph_02", "skin_ph_03"],
	"hair_style": ["hair_ph_01", "hair_ph_02", "hair_ph_03"],
	"hair_color": ["color_ph_01", "color_ph_02", "color_ph_03"],
	"outfit": ["outfit_ph_01", "outfit_ph_02", "outfit_ph_03"],
}
const LABELS := {"body_type": "Body type", "skin_tone": "Skin tone", "hair_style": "Hair style", "hair_color": "Hair colour", "outfit": "Starting outfit"}

var name_edit: LineEdit
var pickers: Dictionary = {}   # field -> OptionButton

func _ready() -> void:
	super._ready()
	_title("Create your Tamer")
	name_edit = _field("Tamer name (3-16 letters, numbers, _)")
	for key: String in OPTIONS:
		var l := Label.new()
		l.text = LABELS[key]
		_card.add_child(l)
		var ob := OptionButton.new()
		for id: String in OPTIONS[key]:
			ob.add_item(id)
		ob.custom_minimum_size = Vector2(0, 44)
		_card.add_child(ob)
		pickers[key] = ob
	_footer("Start adventure", "Sign out")

func appearance() -> Dictionary:
	var out := {}
	for key: String in pickers:
		var ob: OptionButton = pickers[key]
		out[key] = ob.get_item_text(ob.selected)
	return out

func _on_primary() -> void:
	if _busy:
		return
	var problem := AccountHints.name_problem(name_edit.text)
	if problem != "":
		show_error(problem)
		return
	_set_busy(true)
	show_error("")
	var r: Dictionary = await session.api.create_tamer(name_edit.text.strip_edges(), appearance())
	_set_busy(false)
	if not r.ok:
		show_error(_friendly(r))
		return
	session.tamer = r.data.tamer
	finished.emit("ready")

func _on_link() -> void:
	await session.sign_out()
	finished.emit("login")

static func _friendly(r: Dictionary) -> String:
	match r.code:
		"name_taken": return "That name is taken. Try another."
		"name_not_allowed": return "That name is not allowed."
		"tamer_exists": return "This account already has a Tamer."
	return str(r.message)
