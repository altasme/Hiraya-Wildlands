extends GdUnitTestSuite
# Collection list and Beast details: states, text mapping and what the screen shows, through a fake transport. Data shapes are GET /beasts (server test
# "GET /beasts carries the presentation data and the readiness state").

var replies: Array = []

func before_test() -> void:
	replies = []

func _fake(_m: String, _u: String, _h: PackedStringArray, _b: String) -> Dictionary:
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

func _beast(id: String, over := {}) -> Dictionary:
	var b := {"id": id, "speciesId": "beast_ph_01", "name": "PH_Sprigdeer", "element": "elem_flora", "rarity": "common", "state": "tamed", "level": 4,
		"exp": 30, "expToNext": 120, "hp": 20, "maxHp": 20, "atk": 12, "def": 10, "spd": 11, "apMax": 6, "nickname": null, "recovering": false, "ready": true,
		"equippedCards": ["card_leaf_dart"], "unlockedCards": ["card_leaf_dart"], "tamingPriceCentavos": null, "obtainedVia": "starter"}
	b.merge(over, true)
	return b

func _screen(beasts: Array) -> CollectionScreen:
	replies.append({"status": 200, "text": JSON.stringify({"beasts": beasts})})
	var scr := CollectionScreen.new()
	scr.api = _api()
	auto_free(scr)
	add_child(scr)
	await _settle()
	return scr

func test_status_words_follow_the_server_state() -> void:
	assert_str(CollectionScreen.status_text(_beast("a", {"state": "captured", "ready": false}))).is_equal("Captured – can't battle yet")
	assert_str(CollectionScreen.status_text(_beast("a", {"hp": 0, "ready": false}))).is_equal("Fainted")
	assert_str(CollectionScreen.status_text(_beast("a", {"hp": 3, "recovering": true, "ready": false}))).is_equal("Recovering")
	assert_str(CollectionScreen.status_text(_beast("a", {"hp": 3}))).is_equal("Damaged")
	assert_str(CollectionScreen.status_text(_beast("a"))).is_equal("Healthy")
	assert_str(CollectionScreen.ready_text(_beast("a"))).is_equal("Ready for battle")
	assert_str(CollectionScreen.ready_text(_beast("a", {"ready": false}))).is_equal("Not ready for battle")

func test_text_helpers_do_not_invent_values() -> void:
	assert_str(CollectionScreen.element_text("elem_flora")).is_equal("Flora")
	assert_str(CollectionScreen.rarity_text("rare")).is_equal("Rare")
	assert_str(CollectionScreen.exp_text(_beast("a"))).is_equal("EXP 30 / 120")
	assert_str(CollectionScreen.exp_text(_beast("a", {"expToNext": null}))).is_equal("EXP 30 (max level)")
	assert_str(CollectionScreen.price_text(_beast("a", {"tamingPriceCentavos": 60000}))).is_equal("Taming price: ₱600")
	assert_str(CollectionScreen.price_text(_beast("a"))).is_equal("")
	assert_str(CollectionScreen.display_name(_beast("a", {"nickname": "Bunso"}))).is_equal("Bunso")
	assert_str(CollectionScreen.display_name(_beast("a"))).is_equal("Sprigdeer")

func test_a_new_account_sees_the_empty_state() -> void:
	var scr := await _screen([])
	assert_int(scr.stage).is_equal(CollectionScreen.Stage.EMPTY)
	assert_str((scr.find_child("Empty", true, false) as Label).text).is_equal("You have no Beasts yet.")
	assert_object(scr.find_child("List", true, false)).is_null()

func test_the_list_shows_every_owned_beast_with_level_rarity_and_state() -> void:
	var scr := await _screen([_beast("a"), _beast("b", {"state": "captured", "ready": false, "level": 2, "rarity": "rare", "tamingPriceCentavos": 60000}), _beast("c", {"hp": 0, "ready": false})])
	assert_int(scr.stage).is_equal(CollectionScreen.Stage.LIST)
	var list := scr.find_child("List", true, false) as VBoxContainer
	assert_int(list.get_child_count()).is_equal(3)
	var t: String = (list.get_child(1) as Button).text
	assert_bool(t.contains("L2") and t.contains("Rare") and t.contains("Captured – can't battle yet")).is_true()
	assert_bool((list.get_child(2) as Button).text.contains("Fainted")).is_true()

func test_selecting_a_beast_shows_its_details_and_no_action_buttons() -> void:
	var scr := await _screen([_beast("a", {"nickname": "Bunso"}), _beast("b", {"state": "captured", "ready": false, "tamingPriceCentavos": 30000})])
	assert_str((scr.find_child("Hint", true, false) as Label).text).is_equal("Choose a Beast to see its details.")
	scr.select("a")
	await _settle()
	assert_str((scr.find_child("Name", true, false) as Label).text).is_equal("Bunso")
	assert_str((scr.find_child("Species", true, false) as Label).text).is_equal("Species: PH_Sprigdeer")
	assert_str((scr.find_child("Identity", true, false) as Label).text).is_equal("Flora · Common · Level 4")
	assert_str((scr.find_child("Hp", true, false) as Label).text).is_equal("HP 20 / 20   AP max 6")
	assert_str((scr.find_child("Stats", true, false) as Label).text).is_equal("Attack 12   Defense 10   Speed 11")
	assert_str((scr.find_child("Ready", true, false) as Label).text).is_equal("Ready for battle")
	scr.select("b")
	await _settle()
	assert_str((scr.find_child("Status", true, false) as Label).text).is_equal("Captured – can't battle yet")
	assert_str((scr.find_child("Price", true, false) as Label).text).is_equal("Taming price: ₱300")
	var details := scr.find_child("Details", true, false)
	for c in details.get_children():
		assert_bool(c is Button).is_false()           # a captured Beast offers no action here unless the server's demo switch is on (tests below)

func test_offline_shows_the_error_with_retry_and_retry_recovers() -> void:
	var scr := CollectionScreen.new()
	scr.api = _api()
	auto_free(scr)
	add_child(scr)
	await _settle()
	assert_int(scr.stage).is_equal(CollectionScreen.Stage.ERROR)
	assert_str((scr.find_child("Error", true, false) as Label).text).is_equal("Can't reach the game. Check your connection.")
	replies.append({"status": 200, "text": JSON.stringify({"beasts": [_beast("a")]})})
	(scr.find_child("Retry", true, false) as Button).pressed.emit()
	await _settle()
	assert_int(scr.stage).is_equal(CollectionScreen.Stage.LIST)

func test_a_server_error_uses_the_generic_line_not_the_code() -> void:
	replies.append({"status": 500, "text": JSON.stringify({"error": {"code": "internal", "message": "x"}})})
	var scr := CollectionScreen.new()
	scr.api = _api()
	auto_free(scr)
	add_child(scr)
	await _settle()
	assert_str((scr.find_child("Error", true, false) as Label).text).is_equal("Something went wrong. Try again.")

func test_back_closes_the_screen() -> void:
	var scr := await _screen([])
	var fired := [false]
	scr.closed.connect(func() -> void: fired[0] = true)
	(scr.find_child("Back", true, false) as Button).pressed.emit()
	assert_bool(fired[0]).is_true()

func test_the_starter_is_marked_as_never_harvestable_and_other_beasts_are_not() -> void:
	var scr := await _screen([_beast("a"), _beast("b", {"obtainedVia": "capture"})])
	scr.select("a")
	await _settle()
	assert_str((scr.find_child("StarterLock", true, false) as Label).text).is_equal("Starter Beast: it can never be harvested.")
	scr.select("b")
	await _settle()
	assert_object(scr.find_child("StarterLock", true, false)).is_null()

func test_species_art_exists_for_all_eight_and_is_null_for_unknown() -> void:
	for i in range(1, 9):
		var id := "beast_ph_0%d" % i
		assert_object(CollectionScreen.species_art(id)).is_not_null()
		assert_object(CollectionScreen.species_art(id, true)).is_not_null()
	assert_object(CollectionScreen.species_art("beast_nope")).is_null()

func _screen_demo(beasts: Array, demo: bool) -> CollectionScreen:
	replies.append({"status": 200, "text": JSON.stringify({"beasts": beasts, "demoTaming": demo})})
	var scr := CollectionScreen.new()
	scr.api = _api()
	auto_free(scr)
	add_child(scr)
	await _settle()
	return scr

func test_demo_tame_button_appears_only_when_the_server_switch_is_on_and_the_beast_is_captured() -> void:
	var captured := _beast("c", {"state": "captured", "ready": false, "obtainedVia": "capture"})
	var tamed := _beast("t")
	var off := await _screen_demo([captured, tamed], false)
	off.select("c")
	await _settle()
	assert_object(off.find_child("DemoTame", true, false)).is_null()          # switch off: no button, whatever the Beast
	var on := await _screen_demo([captured, tamed], true)
	on.select("c")
	await _settle()
	assert_str((on.find_child("DemoTame", true, false) as Button).text).is_equal("Tame (demo)")
	on.select("t")
	await _settle()
	assert_object(on.find_child("DemoTame", true, false)).is_null()           # a Beast that is already tamed has nothing to tame

func test_pressing_demo_tame_calls_the_server_and_shows_the_server_result() -> void:
	var captured := _beast("c", {"state": "captured", "ready": false, "obtainedVia": "capture"})
	var scr := await _screen_demo([captured], true)
	scr.select("c")
	await _settle()
	replies.append({"status": 200, "text": JSON.stringify({"beast": _beast("c", {"obtainedVia": "capture_demo"})})})
	replies.append({"status": 200, "text": JSON.stringify({"beasts": [_beast("c", {"obtainedVia": "capture_demo"})], "demoTaming": true})})
	(scr.find_child("DemoTame", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((scr.find_child("Status", true, false) as Label).text).is_not_equal("Captured – can't battle yet")
	assert_object(scr.find_child("DemoTame", true, false)).is_null()

func test_a_refused_demo_tame_says_so_and_changes_nothing() -> void:
	var captured := _beast("c", {"state": "captured", "ready": false, "obtainedVia": "capture"})
	var scr := await _screen_demo([captured], true)
	scr.select("c")
	await _settle()
	replies.append({"status": 403, "text": JSON.stringify({"error": {"code": "demo_taming_disabled", "message": "off"}})})
	replies.append({"status": 200, "text": JSON.stringify({"beasts": [captured], "demoTaming": false})})
	(scr.find_child("DemoTame", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((scr.find_child("Notice", true, false) as Label).text).is_equal("Demo taming is not available.")
	assert_str((scr.find_child("Status", true, false) as Label).text).is_equal("Captured – can't battle yet")
	assert_object(scr.find_child("DemoTame", true, false)).is_null()

func test_a_tamed_beast_can_be_added_to_the_party_and_the_server_answer_decides_the_line() -> void:
	var scr := await _screen([_beast("a"), _beast("b", {"state": "captured", "ready": false, "obtainedVia": "capture"})])
	scr.select("b")
	await _settle()
	assert_object(scr.find_child("AddToParty", true, false)).is_null()        # only a tamed Beast can join
	scr.select("a")
	await _settle()
	replies.append({"status": 200, "text": JSON.stringify({"added": true, "formation": {}})})
	(scr.find_child("AddToParty", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((scr.find_child("Notice", true, false) as Label).text).is_equal("Added to your party.")
	replies.append({"status": 200, "text": JSON.stringify({"added": false, "formation": {}})})
	(scr.find_child("AddToParty", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((scr.find_child("Notice", true, false) as Label).text).is_equal("Already in your party.")
	replies.append({"status": 409, "text": JSON.stringify({"error": {"code": "party_too_large", "message": "full"}})})
	(scr.find_child("AddToParty", true, false) as Button).pressed.emit()
	await _settle()
	assert_str((scr.find_child("Notice", true, false) as Label).text).is_equal("Your party is full.")
