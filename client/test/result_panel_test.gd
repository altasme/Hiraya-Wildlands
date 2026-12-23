extends GdUnitTestSuite
# Post-battle panel (DES ui.result.*): lines come from the server result and the before/after Beast lists.

func _b(id: String, species: String, level: int, cards := ["card_leaf_dart"]) -> Dictionary:
	return {"id": id, "speciesId": species, "level": level, "unlockedCards": cards}

func test_a_wild_victory_names_the_beast_and_the_exp() -> void:
	var res := {"outcome": "victory", "rewards": {"totalExp": 30, "expEach": 30, "recipients": ["a"]}, "captured": null}
	var lines := ResultPanel.build(res, "wild", "", [_b("a", "beast_ph_01", 2)], [_b("a", "beast_ph_01", 2)])
	assert_array(lines).is_equal(["Victory! Sprigdeer gained 30 EXP."])

func test_a_level_up_and_a_new_card_are_reported_from_the_difference() -> void:
	var res := {"outcome": "victory", "rewards": {"totalExp": 30, "expEach": 30, "recipients": ["a"]}, "captured": null}
	var lines := ResultPanel.build(res, "wild", "", [_b("a", "beast_ph_01", 4)], [_b("a", "beast_ph_01", 5, ["card_leaf_dart", "card_sprout_guard"])])
	assert_array(lines).contains(["Sprigdeer reached Level 5.", "Sprigdeer learned Sprout Guard."])

func test_a_capture_says_it_needs_taming() -> void:
	var res := {"outcome": "captured", "rewards": null, "captured": {"uid": "wild_1", "speciesId": "beast_ph_02", "level": 3, "hp": 20}}
	var lines := ResultPanel.build(res, "wild", "", [], [])
	assert_array(lines).is_equal(["Captured Mudhorn!", "Mudhorn must be tamed before it can join a battle."])

func test_fled_and_defeat_lines() -> void:
	assert_array(ResultPanel.build({"outcome": "fled", "rewards": null, "captured": null}, "wild", "", [], [])).is_equal(["You got away safely. No EXP earned."])
	var lost := ResultPanel.build({"outcome": "defeat", "rewards": null, "captured": null}, "wild", "", [], [])
	assert_str(lost[0]).is_equal("All your Beasts have fainted.")
	var npc := ResultPanel.build({"outcome": "defeat", "rewards": null, "captured": null}, "npc", "npc_ph_04", [], [])
	assert_str(npc[0]).ends_with("wins this time. Train and try again.")

func test_beating_the_warden_says_the_gate_is_open() -> void:
	var res := {"outcome": "victory", "rewards": {"totalExp": 90, "expEach": 30, "recipients": ["a"]}, "captured": null}
	var lines := ResultPanel.build(res, "npc", "npc_ph_04", [_b("a", "beast_ph_01", 7)], [_b("a", "beast_ph_01", 7)])
	assert_str(lines[0]).starts_with("You defeated ")
	assert_array(lines).contains(["The Cave Gate is open."])

func test_the_panel_shows_its_lines_and_the_next_objective_and_continue_closes_it() -> void:
	var p := ResultPanel.new()
	p.lines = ["Captured Mudhorn!"]
	p.next_line = "Tame your captured Beast to bring it into your party."
	auto_free(p)
	add_child(p)
	await get_tree().process_frame
	assert_str((p.find_child("Line0", true, false) as Label).text).is_equal("Captured Mudhorn!")
	assert_str((p.find_child("Next", true, false) as Label).text).is_equal("Next: Tame your captured Beast to bring it into your party.")
	var got := []
	p.continued.connect(func() -> void: got.append(1))
	(p.find_child("Continue", true, false) as Button).pressed.emit()
	assert_array(got).has_size(1)

func test_a_wild_draw_says_stalemate_and_shows_no_exp_or_reward() -> void:
	var lines := ResultPanel.build({"outcome": "draw", "rewards": null, "captured": null}, "wild", "", [], [], "Stinkbloom")
	assert_array(lines).contains(["The fight was a stalemate. Stinkbloom slipped away."])
	assert_bool(" ".join(lines).contains("EXP")).is_false()
