# ENG-011a. Turns the server's battle events into steps a screen can show one by one.
# Presentation only: it never decides anything. `load_view` copies the authoritative snapshot; `apply_event` moves the
# display model forward one event (HP drops, AP, rows, faints...) so the screen can animate between the old and the new
# snapshot; `sync` snaps back to the authoritative snapshot when the events are done (the server is always right).
class_name BattleEventPlayer
extends RefCounted

const SIDES := ["player", "enemy"]
const ROWS := ["front", "mid", "back"]

var units: Dictionary = {}     # uid -> {side, species, element, level, hp, max_hp, ap, max_ap, statuses: Array[String], status_turns: {id: remaining}, fainted, defending}
var rows: Dictionary = {}      # side -> {front, mid, back} -> uid or ""
var current: String = ""
var round_no: int = 0
var order: Array = []
var result: Variant = null     # BattleResult dictionary once ended
var seq: int = 0
var capsules: int = 0          # Essence Capsules left, as the server counts them (one is used on every attempt, success or not)

func load_view(view: Dictionary) -> void:
	var st: Dictionary = view.state
	units = {}
	for uid in st.units:
		var u: Dictionary = st.units[uid]
		units[uid] = {
			"side": u.side, "species": u.speciesId, "element": str(u.element), "level": int(u.level), "hp": int(u.hp), "max_hp": int(u.maxHp),
			"ap": int(u.ap), "max_ap": int(u.maxAp), "statuses": u.statuses.keys(), "status_turns": _turns(u.statuses),
			"fainted": bool(u.fainted), "defending": bool(u.defending),
		}
	rows = {}
	for side in SIDES:
		rows[side] = {}
		for r in ROWS:
			var v = st.rows[side][r]
			rows[side][r] = "" if v == null else str(v)
	current = "" if st.current == null else str(st.current)
	round_no = int(st.round)
	order = st.order.duplicate()
	result = st.result
	seq = int(st.seq)
	capsules = int(st.get("capsules", 0))

## Remaining turns exactly as the server reports them (snapshot: `statuses.<id>.remaining`). The client never counts turns down itself.
static func _turns(statuses: Dictionary) -> Dictionary:
	var out := {}
	for id in statuses:
		out[id] = int(statuses[id].get("remaining", 0))
	return out

## The authoritative snapshot wins: call after the last event of a message.
func sync(view: Dictionary) -> void:
	load_view(view)

func name_of(uid: String) -> String:
	var u: Variant = units.get(uid)
	if u == null:
		return uid
	return "%s (%s)" % [DisplayNames.of(str(u.species)), "yours" if u.side == "player" else "foe"]

## Moves the display model forward by one event.
func apply_event(e: Dictionary) -> void:
	match e.type:
		"round_start":
			round_no = int(e.round)
			order = e.order.duplicate()
		"replacement":
			rows[e.side][e.row] = str(e.uid)
		"turn_start":
			current = str(e.uid)
			if units.has(current):
				units[current].defending = false
		"ap_regen":
			units[e.uid].ap = int(e.ap)
		"dot", "damage":
			units[e.uid].hp = int(e.hp)
		"heal":
			units[e.uid].hp = int(e.hp)
		"card_used":
			units[e.uid].ap = maxi(0, units[e.uid].ap - int(e.cost))
		"status_applied":
			if not units[e.uid].statuses.has(e.status):
				units[e.uid].statuses.append(e.status)
			units[e.uid].status_turns[e.status] = int(e.get("remaining", 0))     # the server's number at the moment it was applied
		"status_expired":
			units[e.uid].statuses.erase(e.status)
			units[e.uid].status_turns.erase(e.status)
		"defend":
			units[e.uid].defending = true
		"switch":
			rows[units[e["out"]].side][e.row] = str(e["in"])
		"reposition":
			var side: String = units[e.uid].side
			rows[side][e.to] = str(e.uid)
			rows[side][e["from"]] = "" if e.swappedWith == null else str(e.swappedWith)
		"faint":
			units[e.uid].hp = 0
			units[e.uid].fainted = true
			units[e.uid].statuses = []
			units[e.uid].status_turns = {}
			for side in SIDES:
				for r in ROWS:
					if rows[side][r] == e.uid:
						rows[side][r] = ""
		"capture_attempt":
			capsules = maxi(0, capsules - 1)      # consumed either way (CR-16.2); the snapshot at the end of the batch has the server's count
		"battle_end":
			result = e.result
			current = ""
		_:
			pass   # turn_skipped, flee_attempt change nothing by themselves

## A short line for the battle log and how long (seconds) the screen should hold on it. Text only; art comes later.
func describe(e: Dictionary) -> Dictionary:
	var t := ""
	var hold := 0.35
	match e.type:
		"round_start": t = "Round %d" % int(e.round); hold = 0.5
		"replacement": t = "%s steps in" % name_of(str(e.uid))
		"turn_start": t = ""; hold = 0.0
		"ap_regen": t = ""; hold = 0.0
		"dot": t = "%s takes %d from %s" % [name_of(str(e.uid)), int(e.damage), _pretty(str(e.status))]
		"turn_skipped": t = "%s is %s: turn skipped" % [name_of(str(e.uid)), FxCatalog.status_past(str(e.status)).to_lower()]
		"card_used": t = "%s uses %s" % [name_of(str(e.uid)), _pretty(str(e.cardId))]
		"damage": t = "%s takes %d damage" % [name_of(str(e.uid)), int(e.amount)]; hold = 0.6
		"heal": t = "%s recovers %d" % [name_of(str(e.uid)), int(e.amount)]
		"status_applied": t = "%s gets %s" % [name_of(str(e.uid)), _pretty(str(e.status))]
		"status_expired": t = "%s wears off on %s" % [_pretty(str(e.status)), name_of(str(e.uid))]
		"defend": t = "%s defends until its next turn" % name_of(str(e.uid))
		"switch": t = "%s is swapped for %s" % [name_of(str(e["out"])), name_of(str(e["in"]))]
		"reposition": t = "%s moves to the %s row" % [name_of(str(e.uid)), str(e.to)]
		"faint": t = "%s faints" % name_of(str(e.uid)); hold = 0.8
		"capture_attempt": t = "Capsule used: %s" % ("captured!" if e.success else "it broke free!"); hold = 0.8
		"flee_attempt": t = "You got away" if e.success else "You could not get away"
		"battle_end": t = _end_text(e.result); hold = 0.8
		_: pass
	return {"text": t, "hold": hold}

static func _pretty(id: String) -> String:
	return DisplayNames.of(id)                       # the data's player-facing name (D-ENG-073); ids are never shown

static func _end_text(r: Dictionary) -> String:
	match r.outcome:
		"victory": return "Victory!"
		"defeat": return "Defeat..."
		"fled": return "You fled."
		"draw": return "Stalemate."
		"captured": return "Captured!"
	return "Battle over"

## Does the display model match the snapshot on everything the server decides? Used by tests.
func matches(view: Dictionary) -> bool:
	var other := BattleEventPlayer.new()
	other.load_view(view)
	for uid in units:
		var a: Dictionary = units[uid]
		var b: Dictionary = other.units[uid]
		if a.hp != b.hp or a.fainted != b.fainted or a.ap != b.ap:
			return false
	return rows == other.rows and current == other.current and round_no == other.round_no
