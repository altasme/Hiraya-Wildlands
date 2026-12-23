# DES prototype: in-memory stand-in for the server's GET /recovery and POST /recovery/start (same method names and reply shape as ApiClient).
# FIXTURE ONLY. The durations (30 s damaged, 120 s fainted) are the PROPOSED D-28 values, passed in as data; the screen never hard-codes them.
# Time is advanced by hand (advance) so tests are deterministic. No economy: recovery is free, no items are used, nothing is bought.
class_name RecoveryMock
extends RefCounted

var beasts: Array[Dictionary] = []
var times := {"damagedSeconds": 30, "faintedSeconds": 120}
var potions := 1
var in_battle := false
var offline := false
var calls: Array[String] = []

static func scenario(name: String) -> RecoveryMock:
	var m := RecoveryMock.new()
	match name:
		"mixed":     # two damaged + one fainted + one healthy (spec TC-3)
			m._add("b1", "beast_ph_01", 7, 31, 52, "damaged")
			m._add("b2", "beast_ph_02", 6, 12, 58, "damaged")
			m._add("b3", "beast_ph_03", 7, 0, 44, "fainted")
			m._add("b4", "beast_ph_05", 5, 40, 40, "healthy")
		"healthy":
			m._add("b1", "beast_ph_01", 7, 52, 52, "healthy")
			m._add("b2", "beast_ph_02", 6, 58, 58, "healthy")
		"defeat":    # after a lost battle: everyone fainted
			m._add("b1", "beast_ph_01", 5, 0, 40, "fainted")
			m._add("b2", "beast_ph_02", 5, 0, 46, "fainted")
			m._add("b3", "beast_ph_03", 5, 0, 38, "fainted")
		"empty":
			pass
	return m

func _add(id: String, sp: String, lv: int, hp: int, mx: int, st: String) -> void:
	beasts.append({"beastId": id, "speciesId": sp, "level": lv, "hp": hp, "maxHp": mx, "state": st, "secondsLeft": null, "_from": st})

func _view() -> Dictionary:
	var out: Array = []
	for b in beasts:
		var c := b.duplicate()
		c.erase("_from")
		out.append(c)
	return {"beasts": out, "items": [{"itemId": "item_healing_potion", "name": "Healing Potion", "qty": potions}], "bc": 0, "times": times.duplicate()}

## Mirrors POST /items/use for the Healing Potion. FIXTURE: heals heal_percent of max HP (ENG's test fixture value 50), consumes one potion; real values are the server's.
var heal_percent := 50
func use_item(beast_id: String, item_id: String) -> Dictionary:
	calls.append("POST /items/use %s %s" % [beast_id, item_id])
	if offline:
		return {"ok": false, "code": "network"}
	if in_battle:
		return {"ok": false, "code": "in_battle"}
	for b in beasts:
		if b.beastId == beast_id and item_id == "item_healing_potion" and potions > 0 and b.state == "damaged":
			var before: int = b.hp
			b.hp = mini(int(b.maxHp), before + int(b.maxHp) * heal_percent / 100)
			if b.hp >= b.maxHp:
				b.state = "healthy"
			potions -= 1
			return {"ok": true, "data": {"used": {"hpBefore": before, "hpAfter": b.hp}}}
	return {"ok": false, "code": "invalid"}

func advance(seconds: int) -> void:
	for b in beasts:
		if b.state == "recovering":
			b.secondsLeft = int(b.secondsLeft) - seconds
			if int(b.secondsLeft) <= 0:
				b.state = "healthy"
				b.hp = b.maxHp
				b.secondsLeft = null

func recovery_center() -> Dictionary:
	calls.append("GET /recovery")
	if offline:
		return {"ok": false, "code": "network"}
	return {"ok": true, "data": {"center": _view()}}

func start_recovery(ids: Array, all := false) -> Dictionary:
	calls.append("POST /recovery/start all=%s ids=%s" % [all, ids])
	if offline:
		return {"ok": false, "code": "network"}
	if in_battle:
		return {"ok": false, "code": "in_battle"}
	var started: Array = []
	for b in beasts:
		if (all or ids.has(b.beastId)) and b.state in ["damaged", "fainted"]:
			b._from = b.state
			b.secondsLeft = int(times.damagedSeconds) if b.state == "damaged" else int(times.faintedSeconds)
			b.state = "recovering"
			started.append(b.beastId)
	return {"ok": true, "data": {"started": started}}
