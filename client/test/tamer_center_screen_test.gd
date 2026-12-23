extends GdUnitTestSuite
# Tamer Center screen (DES tamer_center_demo_spec.md TC-8): states, buttons and texts from a fake transport; nothing is computed by the screen.

var replies: Array = []
var calls: Array = []

func before_test() -> void:
	replies = []
	calls = []

func _fake(m: String, u: String, _h: PackedStringArray, b: String) -> Dictionary:
	calls.append("%s %s %s" % [m, u, b])
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _api() -> Node:
	var s: Node = auto_free(load("res://src/autoload/session.gd").new())
	s.save_path = "user://test_session_%d.cfg" % Time.get_ticks_usec()
	add_child(s)
	s.api.base_url = "http://test/api"
	s.api.transport = _fake
	return s.api

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

func _center(beasts: Array, potions := 1) -> Dictionary:
	return {"status": 200, "text": JSON.stringify({"center": {"beasts": beasts, "items": [{"itemId": "item_healing_potion", "name": "Healing Potion", "qty": potions, "healPercent": 50, "priceBc": 500}], "bc": 0, "times": {"damagedSeconds": 30, "faintedSeconds": 120}}})}

func _b(id: String, state: String, hp: int, left = null) -> Dictionary:
	return {"beastId": id, "speciesId": "beast_ph_01", "level": 5, "hp": hp, "maxHp": 40, "state": state, "secondsLeft": left}

func _screen(first: Dictionary) -> TamerCenterScreen:
	replies.append(first)
	var s := TamerCenterScreen.new()
	s.api = _api()
	auto_free(s)
	add_child(s)
	await _settle()
	return s

func test_text_helpers() -> void:
	assert_str(TamerCenterScreen.state_text(_b("a", "healthy", 40))).is_equal("Healthy")
	assert_str(TamerCenterScreen.state_text(_b("a", "fainted", 0))).is_equal("Fainted")
	assert_str(TamerCenterScreen.state_text(_b("a", "recovering", 10, 75))).is_equal("Recovering 01:15")
	assert_str(TamerCenterScreen.clock_text(5)).is_equal("00:05")
	assert_bool(TamerCenterScreen.needs_recovery(_b("a", "damaged", 10))).is_true()
	assert_bool(TamerCenterScreen.needs_recovery(_b("a", "recovering", 10, 5))).is_false()

func test_all_healthy_says_so_and_disables_recover_all() -> void:
	var s := await _screen(_center([_b("a", "healthy", 40)]))
	assert_str((s.find_child("AllHealthy", true, false) as Label).text).is_equal("Your Beasts are all healthy.")
	assert_bool((s.find_child("RecoverAll", true, false) as Button).disabled).is_true()
	assert_object(s.find_child("Recover", true, false)).is_null()

func test_damaged_and_fainted_rows_offer_recover_and_recover_all_posts_all_true() -> void:
	var s := await _screen(_center([_b("a", "damaged", 10), _b("b", "fainted", 0), _b("c", "recovering", 5, 20)]))
	assert_bool((s.find_child("RecoverAll", true, false) as Button).disabled).is_false()
	assert_str((s.find_child("Row_b", true, false).find_child("Info", true, false) as Label).text).contains("Fainted")
	assert_str((s.find_child("Row_c", true, false).find_child("Info", true, false) as Label).text).contains("Recovering 00:20")
	assert_object(s.find_child("Row_c", true, false).find_child("Recover", true, false)).is_null()
	replies.append({"status": 200, "text": JSON.stringify({"started": ["a", "b"], "skipped": []})})
	replies.append(_center([_b("a", "recovering", 10, 30), _b("b", "recovering", 0, 120), _b("c", "recovering", 5, 20)]))
	(s.find_child("RecoverAll", true, false) as Button).pressed.emit()
	await _settle()
	assert_str(calls[1]).contains("POST").contains("/recovery/start").contains("\"all\":true")
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Recovery started.")
	assert_str((s.find_child("Row_a", true, false).find_child("Info", true, false) as Label).text).contains("Recovering 00:30")

func test_a_refusal_during_battle_shows_the_spec_line() -> void:
	var s := await _screen(_center([_b("a", "damaged", 10)]))
	replies.append({"status": 409, "text": JSON.stringify({"error": {"code": "in_battle", "message": "finish the battle first"}})})
	replies.append(_center([_b("a", "damaged", 10)]))
	(s.find_child("RecoverAll", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Finish your battle first.")

func test_potion_button_only_when_a_potion_is_owned_and_calls_use_item() -> void:
	var none := await _screen(_center([_b("a", "damaged", 10)], 0))
	assert_object(none.find_child("Potion", true, false)).is_null()
	var s := await _screen(_center([_b("a", "damaged", 10)], 1))
	replies.append({"status": 200, "text": JSON.stringify({"used": {"beastId": "a", "itemId": "item_healing_potion", "hpBefore": 10, "hpAfter": 30, "maxHp": 40, "qtyLeft": 0}})})
	replies.append(_center([_b("a", "damaged", 30)], 0))
	(s.find_child("Potion", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((s.find_child("Toast", true, false) as Label).text).is_equal("Healing Potion used: HP 10 to 30.")
	assert_str(calls[calls.size() - 2]).contains("/use").contains("item_healing_potion")

func test_close_and_party_signals_and_candy_is_disabled_text() -> void:
	var s := await _screen(_center([_b("a", "healthy", 40)]))
	var got := []
	s.closed.connect(func() -> void: got.append("closed"))
	s.party_requested.connect(func() -> void: got.append("party"))
	(s.find_child("Party", true, false) as Button).pressed.emit()
	(s.find_child("Close", true, false) as Button).pressed.emit()
	assert_array(got).is_equal(["party", "closed"])
	assert_str((s.find_child("Candy", true, false) as Label).text).is_equal("Beast Candy: purchases are not available yet.")

func test_offline_first_load_shows_the_offline_line() -> void:
	var s := await _screen({"status": 0, "text": ""})
	assert_str((s.find_child("Loading", true, false) as Label).text).is_equal("Can't reach the game. Recovery keeps running.")

func test_the_countdown_follows_the_wall_clock_not_the_frame_rate() -> void:
	var s := await _screen(_center([_b("c", "recovering", 5, 20)]))
	var row_text := func() -> String: return (s.find_child("Row_c", true, false).find_child("Info", true, false) as Label).text
	s._acc_ms = 0
	s._last_ms = Time.get_ticks_msec() - 3500        # one slow frame after 3.5 s: three seconds are counted, half a second is carried over
	s._process(3.5)
	assert_str(row_text.call()).contains("Recovering 00:17")
	s._last_ms = Time.get_ticks_msec() - 700         # 0.7 s later (0.5 + 0.7 = 1.2 s): one more second
	s._process(0.7)
	assert_str(row_text.call()).contains("Recovering 00:16")
