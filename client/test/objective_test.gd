extends GdUnitTestSuite
# Objective line (DES ui.objective.*): the key follows only server data; the text is DES's.

func _b(state: String, level: int, id := "x") -> Dictionary:
	return {"id": id, "state": state, "level": level}

func _npcs(scout := "", warden := "locked") -> Array:
	return [{"id": "npc_ph_01", "available": scout == "", "reason": scout}, {"id": "npc_ph_04", "available": warden == "", "reason": warden}]

func test_a_new_player_is_sent_to_the_forest() -> void:
	assert_str(Objective.key([_b("tamed", 1)], _npcs(), [])).is_equal("start")

func test_after_the_first_battles_the_player_is_asked_to_capture() -> void:
	assert_str(Objective.key([_b("tamed", 3)], _npcs(), [])).is_equal("capture")
	assert_str(Objective.key([_b("tamed", 3), _b("tamed", 2)], _npcs(), [])).is_equal("capture")

func test_a_captured_beast_must_be_tamed_first() -> void:
	assert_str(Objective.key([_b("tamed", 5), _b("captured", 2)], _npcs(), [])).is_equal("tame")

func test_three_beasts_below_the_hint_level_keep_winning_battles() -> void:
	assert_str(Objective.key([_b("tamed", 7), _b("tamed", 7), _b("tamed", 6)], _npcs(), [])).is_equal("win_battles")

func test_a_level_seven_team_goes_to_the_scout_then_the_warden() -> void:
	var team := [_b("tamed", 7), _b("tamed", 8), _b("tamed", 7)]
	assert_str(Objective.key(team, _npcs(), [])).is_equal("scout")
	assert_str(Objective.key(team, _npcs("done"), [])).is_equal("warden")
	assert_str(Objective.key(team, _npcs("cooldown"), [])).is_equal("warden")

func test_defeating_the_warden_opens_the_gate_line_and_the_hollow_ends_it() -> void:
	var team := [_b("tamed", 7), _b("tamed", 8), _b("tamed", 7)]
	assert_str(Objective.key(team, _npcs("done", "done"), [])).is_equal("gate_open")
	assert_str(Objective.key(team, _npcs("done", "done"), [{"id": "poi_ph_02", "available": false, "reason": "done"}])).is_equal("done")

func test_texts_are_des_strings() -> void:
	assert_str(Objective.TEXT["warden"]).is_equal("Challenge the Gate Warden on the cave road, north of town. Beasts around Level 7 do best.")
	assert_str(Objective.text([_b("tamed", 1)], _npcs(), [])).is_equal("Head to the forest north-west of town. Wild Beasts live there.")
