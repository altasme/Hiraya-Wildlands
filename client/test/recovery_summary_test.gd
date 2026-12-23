extends GdUnitTestSuite
# DES recovery summary prototype: view model, mock service, screen states, keyboard and touch sizes. Mock data only: not the server, not the game.

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

func _screen(m: RecoveryMock) -> RecoverySummaryScreen:
	var s := RecoverySummaryScreen.new()
	s.source = m
	auto_free(s)
	add_child(s)
	await _settle()
	return s

func test_model_picks_one_next_action() -> void:
	assert_str(RecoverySummary.build(RecoveryMock.scenario("mixed").recovery_center().data.center).action).is_equal("recover_all")
	assert_str(RecoverySummary.build(RecoveryMock.scenario("healthy").recovery_center().data.center).action).is_equal("leave")
	assert_str(RecoverySummary.build({"beasts": []}).action).is_equal("none")
	var m := RecoveryMock.scenario("mixed")
	m.start_recovery([], true)
	var s := RecoverySummary.build(m.recovery_center().data.center)
	assert_str(s.action).is_equal("wait")
	assert_int(s.next_ready).is_equal(30)
	assert_int(s.recovering).is_equal(3)

func test_mock_runs_in_parallel_and_heals_fully_without_cost() -> void:
	var m := RecoveryMock.scenario("mixed")
	m.start_recovery([], true)
	m.advance(30)
	var by := {}
	for b in m.beasts: by[b.beastId] = b
	assert_str(by.b1.state).is_equal("healthy"); assert_int(by.b1.hp).is_equal(by.b1.maxHp)
	assert_str(by.b3.state).is_equal("recovering"); assert_int(by.b3.secondsLeft).is_equal(90)
	m.advance(90)
	assert_str(by.b3.state).is_equal("healthy")
	assert_int(m.potions).is_equal(1)     # nothing consumed
	assert_array(RecoverySummary.newly_recovered([{"beastId": "b3", "state": "recovering"}], [{"beastId": "b3", "speciesId": "beast_ph_03", "state": "healthy"}])).is_equal(["beast_ph_03"])

func test_screen_shows_headline_party_and_a_focused_primary_action() -> void:
	var s := await _screen(RecoveryMock.scenario("mixed"))
	assert_str((s.find_child("Headline", true, false) as Label).text).is_equal("3 of 4 Beasts need recovery.")
	assert_int(s.find_child("Beasts", true, false).get_child_count()).is_equal(4)
	var p := s.find_child("Primary", true, false) as Button
	assert_str(p.text).is_equal("Recover all (R)")
	assert_bool(p.has_focus()).is_true()
	assert_int(s.find_children("Recover", "Button", true, false).size()).is_equal(3)   # one per damaged/fainted Beast, none for the healthy one

func test_mouse_path_recover_all_then_wait_then_healthy_leave() -> void:
	var m := RecoveryMock.scenario("mixed")
	var s := await _screen(m)
	(s.find_child("Primary", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Recovery started.")
	assert_bool((s.find_child("Primary", true, false) as Button).disabled).is_true()
	m.advance(120)
	await s.reload()
	assert_str((s.find_child("Headline", true, false) as Label).text).is_equal("Your Beasts are all healthy.")
	var out: Array = []
	s.closed.connect(func() -> void: out.append(1))
	(s.find_child("Primary", true, false) as Button).pressed.emit()
	assert_array(out).is_equal([1])

func test_keyboard_r_starts_recovery_and_escape_closes() -> void:
	var m := RecoveryMock.scenario("defeat")
	var s := await _screen(m)
	var out: Array = []
	s.closed.connect(func() -> void: out.append(1))
	var r := InputEventKey.new(); r.keycode = KEY_R; r.pressed = true
	s._unhandled_key_input(r)
	await _settle()
	assert_int(m.calls.filter(func(c: String) -> bool: return c.begins_with("POST")).size()).is_equal(1)
	var e := InputEventKey.new(); e.keycode = KEY_ESCAPE; e.pressed = true
	s._unhandled_key_input(e)
	assert_array(out).is_equal([1])

func test_refusals_and_offline_use_the_spec_texts() -> void:
	var m := RecoveryMock.scenario("mixed"); m.in_battle = true
	var s := await _screen(m)
	await s.recover([], true)
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Finish your battle first.")
	m.offline = true
	await s.reload()
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Can't reach the game. Recovery keeps running.")

func test_touch_targets_meet_the_minimum() -> void:
	var s := await _screen(RecoveryMock.scenario("mixed"))
	for b in s.find_children("*", "Button", true, false):
		assert_float((b as Button).custom_minimum_size.y).is_greater_equal(UiScale.MIN_BUTTON_H)

func test_party_and_potion_actions_of_the_production_screen_are_kept() -> void:
	var m := RecoveryMock.scenario("mixed")
	var s := await _screen(m)
	var asked: Array = []
	s.party_requested.connect(func() -> void: asked.append(1))
	(s.find_child("Party", true, false) as Button).pressed.emit()
	assert_array(asked).is_equal([1])
	assert_int(s.find_children("Potion", "Button", true, false).size()).is_equal(2)      # the two damaged Beasts, not the fainted or healthy ones
	(s.find_children("Potion", "Button", true, false)[0] as Button).pressed.emit()
	await _settle()
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Healing Potion used: HP 31 to 52.")
	assert_int(m.potions).is_equal(0)
	assert_int(s.find_children("Potion", "Button", true, false).size()).is_equal(0)       # none left
	assert_str((s.find_child("Times", true, false) as Label).text).contains("00:30").contains("02:00")
	assert_str((s.find_child("Candy", true, false) as Label).text).is_equal("Beast Candy: purchases are not available yet.")
