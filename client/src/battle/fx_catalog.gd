# Combat visual selection (VFX prototype, ART spec documentation/art/combat_vfx_spec.md). PURE: it turns a card's data and a server
# event's numbers into a *description of what to show*. It never computes damage, hit chances or outcomes; every number it
# passes along (amount, elementMod) was sent by the server.
class_name FxCatalog
extends RefCounted

const CARD_FX_PATH := "res://src/data/card_fx.json"

## Element accents from the ART style guide (§5, PROPOSED). Tint only; never the only carrier of meaning.
const ACCENTS := {
	"elem_pyro": Color("E4572E"), "elem_aqua": Color("2FA3B8"), "elem_terra": Color("9A6B3F"), "elem_volt": Color("8FC8FF"),
	"elem_aero": Color("BFE3E8"), "elem_cryo": Color("A8D8F0"), "elem_umbra": Color("4A2A5E"), "elem_lux": Color("F6DC8A"),
	"elem_arcane": Color("6A4FD0"), "elem_venom": Color("8BC34A"), "elem_flora": Color("5FA83A"), "elem_mecha": Color("8E98A3"),
}
const PHYSICAL_TINT := Color("F3E7CF")
## Effect shapes per element (ART §3). Only `burst` (Terra) and `swirl` (Flora) are designed recipes in this prototype.
const SHAPES := {
	"elem_pyro": "burst", "elem_aqua": "wave", "elem_terra": "burst", "elem_volt": "bolt", "elem_aero": "swirl", "elem_cryo": "burst",
	"elem_umbra": "wave", "elem_lux": "burst", "elem_arcane": "swirl", "elem_venom": "wave", "elem_flora": "swirl", "elem_mecha": "bolt",
}
const DESIGNED := ["elem_terra", "elem_flora"]
## Status presentation (DES review C2/C8). `shape` names the badge icon drawn by StatusBadge; the colour only helps, it is never the only
## cue (icon shape + name + turns). Turns left are the SERVER's numbers; nothing here counts them. Ids and durations come from data/statuses/.
const STATUS := {
	"status_guard": {"label": "Guard", "past": "Guarded", "shape": "shield", "color": Color("f3d98a")},
	"status_empower": {"label": "Empower", "past": "Empowered", "shape": "chevrons", "color": Color("f6a85a")},
	"status_poison": {"label": "Poison", "past": "Poisoned", "shape": "drop", "color": Color("9ad24a")},
	"status_burn": {"label": "Burn", "past": "Burning", "shape": "flame", "color": Color("e4572e")},
	"status_slow": {"label": "Slow", "past": "Slowed", "shape": "down", "color": Color("7fb4d8")},
	"status_stun": {"label": "Stun", "past": "Stunned", "shape": "star", "color": Color("f0e070")},
}
## Defend is not a status (CR-12): it is the Beast's own flag, shown with its own marker.
const DEFEND := {"label": "Defend", "shape": "brace", "color": Color("c9d6e0")}

var cards: Dictionary = {}

static func load_default() -> FxCatalog:
	var c := FxCatalog.new()
	var f := FileAccess.open(CARD_FX_PATH, FileAccess.READ)
	if f != null:
		var j: Variant = JSON.parse_string(f.get_as_text())
		if j is Dictionary:
			c.cards = j.cards
	return c

## Status text drawn over a Beast sits on a dark plate so it reads on fur of any colour (DES C14, Poison green on brown). The text colour is
## lightened; `contrast_ratio` (WCAG relative luminance) is what the tests check against brown and light fur.
const TEXT_PLATE := Color(0.10, 0.07, 0.05, 0.82)

static func status_text_color(id: String) -> Color:
	return status_color(id).lightened(0.35)

static func _lin(c: float) -> float:
	return c / 12.92 if c <= 0.03928 else pow((c + 0.055) / 1.055, 2.4)

static func luminance(c: Color) -> float:
	return 0.2126 * _lin(c.r) + 0.7152 * _lin(c.g) + 0.0722 * _lin(c.b)

static func contrast_ratio(a: Color, b: Color) -> float:
	var la := luminance(a)
	var lb := luminance(b)
	return (maxf(la, lb) + 0.05) / (minf(la, lb) + 0.05)

## `under` seen through the plate.
static func plate_over(under: Color) -> Color:
	return under.lerp(Color(TEXT_PLATE.r, TEXT_PLATE.g, TEXT_PLATE.b), TEXT_PLATE.a)

static func status_label(id: String) -> String:
	return str(STATUS.get(id, {}).get("label", BattleEventPlayer._pretty(id)))

static func status_past(id: String) -> String:
	return str(STATUS.get(id, {}).get("past", BattleEventPlayer._pretty(id)))

static func status_color(id: String) -> Color:
	return STATUS.get(id, {}).get("color", PHYSICAL_TINT)

static func accent(element: String) -> Color:
	return ACCENTS.get(element, PHYSICAL_TINT)

## What to show for a card. kind: physical | elemental | guard | heal | empower | status | none.
## `designed` is false when the element has no recipe yet (a generic tinted burst is used and reported as such).
func plan(card_id: String) -> Dictionary:
	var c: Variant = cards.get(card_id)
	if c == null:
		return {"kind": "none", "element": "none", "area": false, "known": false, "designed": false, "shape": ""}
	var element: String = c.element
	var area: bool = c.target == "all_enemies" or c.target == "all_allies"
	var kinds: Array = c.effects.map(func(e: Dictionary) -> String: return str(e.get("status", e.type)))
	var kind := "none"
	if int(c.power) > 0:          # any card that deals damage is shown as an attack (a guard card with power also hits)
		kind = "physical" if element == "none" else "elemental"
	elif kinds.has("heal"):
		kind = "heal"
	elif kinds.has("status_guard"):
		kind = "guard"
	elif kinds.has("status_empower"):
		kind = "empower"
	elif not kinds.is_empty():
		kind = "status"
	return {"kind": kind, "element": element, "area": area, "known": true,
		"designed": kind != "elemental" or DESIGNED.has(element), "shape": SHAPES.get(element, "burst")}

## Effectiveness as the server reported it (`elementMod`: 125 strong, 80 resisted, 100 neutral). Display only.
static func strength(element_mod: int) -> String:
	if element_mod > 100:
		return "strong"
	if element_mod < 100:
		return "resisted"
	return "neutral"

## Wording from documentation/design/elements.md §5 (PROPOSED): the mark AND text, never colour alone. The percentage is built from the
## server's `elementMod` (125 -> +25%, 80 -> -20%), so a future change of the table cannot leave a wrong number on screen (DES C5).
static func strength_tag(element_mod: int) -> String:
	match strength(element_mod):
		"strong": return "▲ Strong hit +%d%%" % (element_mod - 100)
		"resisted": return "▼ Resisted −%d%%" % (100 - element_mod)
	return ""

## The small note under a damage number when the target was reducing damage (DES C4). It only NAMES the state the target already showed
## (a Guard status / the Defend flag from the display model); it never computes the reduction.
static func reduction_note(guarded: bool, defending: bool) -> String:
	if guarded and defending:
		return "Guarded + Defending"
	if guarded:
		return "Guarded"
	if defending:
		return "Defending"
	return ""

## Presentation scale from the server's effectiveness: strong a little larger, resisted a little smaller (ART §3 last line).
static func scale_for(element_mod: int) -> float:
	match strength(element_mod):
		"strong": return 1.2
		"resisted": return 0.8
	return 1.0

## Screen-shake amplitude in px at 1080p (ART §2: 4-6 normal, 8-10 strong or defeat) and duration.
static func shake_for(element_mod: int, defeat: bool) -> Dictionary:
	if defeat or strength(element_mod) == "strong":
		return {"amp": 9.0, "time": 0.18, "label": "large"}
	return {"amp": 5.0, "time": 0.12, "label": "small"}
