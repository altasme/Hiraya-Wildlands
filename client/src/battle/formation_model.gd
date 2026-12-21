# ENG-020 (KI-ENG-041). The editable formation the screen works on: three positions (front, mid, back, one Beast each) plus up to three reserve
# Beasts, taken from the server's formation view. It only arranges what the server already sent; every rule is enforced again by the server
# (documentation/design/ux/formation_setup.md §2, §5). No position gives a bonus. Nothing here is saved or sent until the screen asks.
class_name FormationModel
extends RefCounted

const POSITIONS := ["front", "mid", "back"]
const RESERVE_MAX := 3

var beasts: Dictionary = {}              # id -> {id, speciesId, level, hp, ready}
var order: Array[String] = []            # party order, as the server listed it
var positions: Dictionary = {"front": "", "mid": "", "back": ""}   # position -> beast id or ""
var reserve: Array[String] = []
var version := 0
var highlighted: Dictionary = {}         # position -> true: changed by the server (U6)

## `party` = the server's `beasts` list; `pos` = {front, mid, back} (null or id); `res` = reserve ids.
static func create(party: Array, pos: Dictionary, res: Array, ver := 0) -> FormationModel:
	var m := FormationModel.new()
	for b in party:
		var id := str(b.id)
		m.beasts[id] = b
		m.order.append(id)
	for p in POSITIONS:
		var v: Variant = pos.get(p)
		m.positions[p] = str(v) if v != null and m.beasts.has(str(v)) else ""
	for r in res:
		if m.beasts.has(str(r)) and m.reserve.size() < RESERVE_MAX and not m.reserve.has(str(r)) and not m.positions.values().has(str(r)):
			m.reserve.append(str(r))
	m.version = ver
	return m

func is_ready(id: String) -> bool:
	return beasts.has(id) and bool(beasts[id].get("ready", false))

## "front" | "mid" | "back" | "reserve" | "" (not in the formation)
func where(id: String) -> String:
	for p in POSITIONS:
		if positions[p] == id:
			return p
	return "reserve" if reserve.has(id) else ""

func active_count() -> int:
	var n := 0
	for p in POSITIONS:
		if positions[p] != "":
			n += 1
	return n

func unassigned() -> Array[String]:
	var out: Array[String] = []
	for id in order:
		if where(id) == "":
			out.append(id)
	return out

## Puts a Beast in a position. A Beast already in another position swaps with the occupant; one from the reserve or the unassigned list sends
## the occupant to the reserve (or the unassigned list if the reserve is full). Returns "" on success or a reason code.
func assign(id: String, position: String) -> String:
	if not POSITIONS.has(position):
		return "unknown_position"
	if not beasts.has(id):
		return "unknown_beast"
	if not is_ready(id):
		return "beast_not_ready"                 # a fainted or resting Beast can be listed but never placed
	var from := where(id)
	if from == position:
		return ""
	var occupant: String = positions[position]
	if from in POSITIONS:
		positions[from] = occupant               # swap inside the formation
	elif from == "reserve":
		reserve.erase(id)
		if occupant != "":
			reserve.append(occupant)
	elif occupant != "" and reserve.size() < RESERVE_MAX:
		reserve.append(occupant)
	positions[position] = id
	return ""

## Takes a Beast out of its position into the reserve (if there is room); the formation must keep at least one active Beast.
func to_reserve(id: String) -> String:
	var from := where(id)
	if not (from in POSITIONS):
		return ""
	if active_count() <= 1:
		return "no_active_beast"
	if reserve.size() >= RESERVE_MAX:
		return "reserve_too_large"
	positions[from] = ""
	reserve.append(id)
	return ""

func remove(id: String) -> String:
	var from := where(id)
	if from in POSITIONS:
		if active_count() <= 1:
			return "no_active_beast"
		positions[from] = ""
	reserve.erase(id)
	return ""

## What the server accepts: {positions: {front, mid, back} (id or null), reserve: [...]}. Only battle-ready Beasts are ever included.
func to_payload() -> Dictionary:
	var pos := {}
	for p in POSITIONS:
		pos[p] = null if positions[p] == "" else positions[p]
	return {"positions": pos, "reserve": reserve.duplicate()}

## The `formation` of a battle_confirm message: {front, mid, back} with the occupied positions only.
func to_confirm_formation() -> Dictionary:
	var out := {}
	for p in POSITIONS:
		if positions[p] != "":
			out[p] = positions[p]
	return out

func differs_from(other: FormationModel) -> bool:
	return positions != other.positions or reserve != other.reserve

func duplicate_model() -> FormationModel:
	var m := FormationModel.new()
	m.beasts = beasts
	m.order = order.duplicate()
	m.positions = positions.duplicate()
	m.reserve = reserve.duplicate()
	m.version = version
	m.highlighted = highlighted.duplicate()
	return m
