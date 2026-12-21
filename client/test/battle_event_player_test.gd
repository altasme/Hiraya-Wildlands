# ENG-011a: BattleEventPlayer against a battle recorded from the real server engine (client/test/fixtures/battle_sequence.json,
# regenerate with `node tools/battle_fixture.ts`) plus hand-written events for kinds the recording lacks.
extends GdUnitTestSuite

func _fixture() -> Dictionary:
	var f := FileAccess.open("res://test/fixtures/battle_sequence.json", FileAccess.READ)
	assert_object(f).is_not_null()
	return JSON.parse_string(f.get_as_text())

func test_replaying_every_recorded_step_reaches_the_servers_snapshot() -> void:
	var fx := _fixture()
	var p := BattleEventPlayer.new()
	p.load_view(fx.first)
	assert_bool(p.matches(fx.first)).is_true()
	var count := 0
	for step in fx.steps:
		assert_bool(p.matches(step.before)).is_true()
		for e in step.events:
			p.apply_event(e)
		assert_bool(p.matches(step.after)).is_true()
		p.sync(step.after)
		count += 1
	assert_int(count).is_greater(10)
	assert_str(str(p.result.outcome)).is_equal("defeat")

func test_every_recorded_event_has_a_description() -> void:
	var fx := _fixture()
	var p := BattleEventPlayer.new()
	p.load_view(fx.first)
	var texts := 0
	for step in fx.steps:
		for e in step.events:
			var d := p.describe(e)
			assert_float(d.hold).is_greater_equal(0.0)
			if d.text != "":
				texts += 1
			p.apply_event(e)
		p.sync(step.after)
	assert_int(texts).is_greater(50)

func _tiny_view() -> Dictionary:
	var u := func(side: String, hp: int) -> Dictionary:
		return {"side": side, "speciesId": "beast_ph_01", "level": 5, "hp": hp, "maxHp": 40, "ap": 4, "maxAp": 6, "element": "elem_flora", "statuses": {}, "fainted": false, "defending": false}
	return {"state": {
		"units": {"p0": u.call("player", 40), "p1": u.call("player", 40), "e0": u.call("enemy", 40)},
		"rows": {"player": {"front": "p0", "mid": null, "back": null}, "enemy": {"front": "e0", "mid": null, "back": null}},
		"current": "p0", "round": 1, "order": ["p0", "e0"], "result": null, "seq": 0}}

func test_handwritten_events_move_the_model() -> void:
	var p := BattleEventPlayer.new()
	p.load_view(_tiny_view())
	p.apply_event({"type": "turn_start", "uid": "e0"})
	assert_str(p.current).is_equal("e0")
	p.apply_event({"type": "defend", "uid": "p0"})
	assert_bool(p.units.p0.defending).is_true()
	p.apply_event({"type": "turn_start", "uid": "p0"})
	assert_bool(p.units.p0.defending).is_false()
	p.apply_event({"type": "dot", "uid": "e0", "status": "status_burn", "damage": 3, "hp": 37})
	assert_int(p.units.e0.hp).is_equal(37)
	p.apply_event({"type": "status_applied", "uid": "e0", "status": "status_burn", "remaining": 3})
	p.apply_event({"type": "status_applied", "uid": "e0", "status": "status_burn", "remaining": 3})
	assert_array(p.units.e0.statuses).is_equal(["status_burn"])
	p.apply_event({"type": "status_expired", "uid": "e0", "status": "status_burn"})
	assert_array(p.units.e0.statuses).is_empty()
	p.apply_event({"type": "card_used", "uid": "p0", "cardId": "card_x", "cost": 3})
	assert_int(p.units.p0.ap).is_equal(1)
	p.apply_event({"type": "reposition", "uid": "p0", "from": "front", "to": "mid", "swappedWith": null})
	assert_str(p.rows.player.mid).is_equal("p0")
	assert_str(p.rows.player.front).is_equal("")
	p.apply_event({"type": "switch", "out": "p0", "in": "p1", "row": "mid"})
	assert_str(p.rows.player.mid).is_equal("p1")
	p.apply_event({"type": "faint", "uid": "e0"})
	assert_bool(p.units.e0.fainted).is_true()
	assert_str(p.rows.enemy.front).is_equal("")
	p.apply_event({"type": "battle_end", "result": {"outcome": "victory", "rewards": null, "captured": null}})
	assert_str(str(p.result.outcome)).is_equal("victory")
	assert_str(p.current).is_equal("")

func test_describe_reads_naturally_and_hides_bookkeeping_events() -> void:
	var p := BattleEventPlayer.new()
	p.load_view(_tiny_view())
	assert_str(p.describe({"type": "card_used", "uid": "p0", "cardId": "card_leaf_dart", "cost": 1}).text).is_equal("beast_ph_01 (yours) uses Leaf Dart")
	assert_str(p.describe({"type": "damage", "uid": "e0", "source": "p0", "amount": 12, "hp": 28, "elementMod": 100, "variance": 100}).text).contains("12 damage")
	assert_str(p.describe({"type": "turn_start", "uid": "p0"}).text).is_equal("")
	assert_str(p.describe({"type": "battle_end", "result": {"outcome": "captured"}}).text).is_equal("Captured!")
