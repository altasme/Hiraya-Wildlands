# Objective line (DES prototype_strings_v1.json ui.objective.*, PROPOSED). One line of guidance chosen only from what the server already told the client:
# GET /beasts (ownership, state, level) and the world snapshot (an NPC the server calls "done" is defeated). The client invents no rule: it never decides
# that a Warden is beatable or what a level is worth, it only picks the next of DES's lines.
class_name Objective
extends RefCounted

const SCOUT := "npc_ph_01"
const WARDEN := "npc_ph_04"
const HOLLOW := "poi_ph_02"
const TEAM := 3                      # a party is three Beasts (GDD)
const WARDEN_HINT_LEVEL := 7         # "Beasts around Level 7 do best" is DES's own text (ui.objective.warden)

const TEXT := {
	"start": "Head to the forest north-west of town. Wild Beasts live there.",
	"win_battles": "Win battles in the forest to grow stronger.",
	"capture": "Weaken a wild Beast, then use an Essence Capsule to capture it.",
	"tame": "Tame your captured Beast to bring it into your party.",
	"scout": "The Trail Scout watches the road on the west side of town. Show you can handle a real Tamer.",
	"warden": "Challenge the Gate Warden on the cave road, north of town. Beasts around Level 7 do best.",
	"gate_open": "The gate is open. Explore the cave and find Glimmer Hollow.",
	"done": "You found Glimmer Hollow. That is the end of this region for now.",
}

static func _reason(list: Array, id: String) -> String:
	for o: Dictionary in list:
		if str(o.get("id", "")) == id:
			return "" if bool(o.get("available", false)) else str(o.get("reason", "unavailable"))
	return ""

## The key of DES's line to show. `beasts` = GET /beasts "beasts"; `npcs` and `pois` = the world snapshot lists.
static func key(beasts: Array, npcs: Array, pois: Array) -> String:
	if _reason(pois, HOLLOW) == "done":
		return "done"
	if _reason(npcs, WARDEN) == "done":
		return "gate_open"
	var levels: Array[int] = []
	for b: Dictionary in beasts:
		if str(b.get("state", "")) == "captured":
			return "tame"
		if str(b.get("state", "")) == "tamed":
			levels.append(int(b.get("level", 1)))
	if beasts.size() < TEAM:
		return "start" if beasts.size() <= 1 and (levels.is_empty() or levels.max() < 2) else "capture"
	levels.sort()
	levels.reverse()
	if levels.size() < TEAM or levels[TEAM - 1] < WARDEN_HINT_LEVEL:
		return "win_battles"
	var scout := _reason(npcs, SCOUT)
	if scout != "done" and scout != "cooldown":
		return "scout"
	return "warden"

static func text(beasts: Array, npcs: Array, pois: Array) -> String:
	return str(TEXT[key(beasts, npcs, pois)])
