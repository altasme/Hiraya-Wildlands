# ENG-016: the press-and-hold timer and the harvest confirmation screen, driven through a fake transport.
extends GdUnitTestSuite

var calls: Array = []
var replies: Array = []

func before_test() -> void:
	calls = []
	replies = []

func _fake(method: String, url: String, _headers: PackedStringArray, body: String) -> Dictionary:
	calls.append({"method": method, "url": url, "body": body})
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _api() -> ApiClient:
	var a: ApiClient = auto_free(ApiClient.new())
	add_child(a)
	a.base_url = "http://test/api"
	a.transport = _fake
	return a

func _preview(over := {}) -> Dictionary:
	var p := {"beastId": "b1", "speciesId": "beast_ph_05", "rarity": "rare", "level": 12, "eligible": true, "reason": null,
		"tier": 10, "beMicro": 2000000, "phpReferenceCentavos": 60000, "next": {"tier": 30, "levelsRemaining": 18, "beMicro": 4000000}, "permanent": true}
	p.merge(over, true)
	return p

func _screen(preview: Dictionary) -> HarvestScreen:
	var s := HarvestScreen.new()
	s.api = _api()
	s.preview = preview
	s.beast_name = "PH_Sparkeel"
	auto_free(s)
	add_child(s)
	return s

func _texts(s: Node) -> String:
	var out := ""
	for n in s.find_children("*", "Label", true, false):
		out += (n as Label).text + "\n"
	return out

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

# ---- HoldTracker -----------------------------------------------------------------------------------------------------------------

func test_hold_confirms_only_after_1500_ms() -> void:
	var t := HoldTracker.new()
	t.press(1000)
	assert_bool(t.update(2000)).is_false()
	assert_float(t.progress(2000)).is_equal_approx(0.6667, 0.001)
	assert_bool(t.update(2499)).is_false()
	assert_bool(t.update(2500)).is_true()
	assert_bool(t.update(2600)).is_false()     # fires once
	assert_float(t.progress(9999)).is_equal(1.0)

func test_release_cancels_and_resets_the_ring() -> void:
	var t := HoldTracker.new()
	t.press(0)
	t.release()
	assert_bool(t.update(5000)).is_false()
	assert_float(t.progress(5000)).is_equal(0.0)
	t.press(6000)
	assert_bool(t.update(7000)).is_false()      # a new hold starts from zero
	assert_bool(t.update(7500)).is_true()

func test_reset_allows_a_new_hold_after_a_failed_send() -> void:
	var t := HoldTracker.new()
	t.press(0)
	assert_bool(t.update(1500)).is_true()
	t.reset()
	t.press(2000)
	assert_bool(t.update(3500)).is_true()

# ---- formatting ---------------------------------------------------------------------------------------------------------------------

func test_amount_formatting_uses_integers() -> void:
	assert_str(HarvestScreen.be_text(1000000)).is_equal("1 BE")
	assert_str(HarvestScreen.be_text(12000000)).is_equal("12 BE")
	assert_str(HarvestScreen.be_text(2500000)).is_equal("2.5 BE")
	assert_str(HarvestScreen.be_text(1)).is_equal("0.000001 BE")
	assert_str(HarvestScreen.php_text(60000)).is_equal("₱600")
	assert_str(HarvestScreen.php_text(31250)).is_equal("₱312.50")

func test_idempotency_keys_are_uuid_v4() -> void:
	var rx := RegEx.create_from_string("^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
	var a := HarvestScreen.new_uuid()
	assert_object(rx.search(a)).is_not_null()
	assert_str(a).is_not_equal(HarvestScreen.new_uuid())

# ---- screen -------------------------------------------------------------------------------------------------------------------------

func test_summary_shows_every_required_fact_and_cancel_has_focus() -> void:
	var s := _screen(_preview())
	await _settle()
	var t := _texts(s)
	assert_str(t).contains("Harvest PH_Sparkeel?")
	assert_str(t).contains("Rare · Level 12")
	assert_str(t).contains("You receive: 2 BE")
	assert_str(t).contains("reference value ₱600 – not a payout")
	assert_str(t).contains("Next tier at Level 30: 4 BE (18 levels to go)")
	assert_str(t).contains("PERMANENT")
	assert_str(t).contains("cannot be recovered")
	assert_bool(s.find_child("Cancel", true, false).has_focus()).is_true()
	assert_int(calls.size()).is_equal(0)

func test_no_next_tier_line_at_level_30() -> void:
	var s := _screen(_preview({"level": 30, "tier": 30, "next": null}))
	await _settle()
	assert_str(_texts(s)).not_contains("Next tier")

func test_release_before_1500_ms_sends_nothing() -> void:
	var s := _screen(_preview())
	await _settle()
	s.press_hold(0)
	s.tick(1000)
	s.release_hold()
	s.tick(5000)
	await _settle()
	assert_int(calls.size()).is_equal(0)

func test_a_full_hold_sends_one_confirmed_request_and_shows_the_result() -> void:
	replies = [{"status": 200, "text": '{"harvest":{"harvestId":"h1","beastId":"b1","tier":10,"beMicro":2000000,"balanceBeAvailableMicro":3000000},"replayed":false}'}]
	var s := _screen(_preview())
	var got := []
	s.finished.connect(func(h: bool) -> void: got.append(h))
	await _settle()
	s.press_hold(0)
	s.tick(1499)
	assert_int(calls.size()).is_equal(0)
	s.tick(1500)
	await _settle()
	assert_int(calls.size()).is_equal(1)
	assert_str(calls[0].method).is_equal("POST")
	assert_str(calls[0].url).is_equal("http://test/api/beasts/b1/harvest")
	var body: Dictionary = JSON.parse_string(calls[0].body)
	assert_int(int(body.expectedBeMicro)).is_equal(2000000)
	assert_bool(body.confirm).is_true()
	assert_str(body.idemKey).has_length(36)
	var t := _texts(s)
	assert_str(t).contains("PH_Sparkeel was harvested")
	assert_str(t).contains("You received 2 BE")
	assert_str(t).contains("New BE balance: 3 BE")
	(s.find_child("Continue", true, false) as Button).pressed.emit()
	assert_array(got).is_equal([true])
	s.tick(9000)   # holding is over: nothing more is sent
	await _settle()
	assert_int(calls.size()).is_equal(1)

func test_a_network_failure_keeps_the_beast_and_a_retry_reuses_the_same_key() -> void:
	replies = [{"status": 0, "text": ""}, {"status": 200, "text": '{"harvest":{"harvestId":"h1","beastId":"b1","tier":10,"beMicro":2000000,"balanceBeAvailableMicro":2000000},"replayed":true}'}]
	var s := _screen(_preview())
	await _settle()
	s.press_hold(0)
	s.tick(1500)
	await _settle()
	assert_str(_texts(s)).contains("We couldn't confirm. Your Beast is safe")
	assert_bool((s.find_child("Hold", true, false) as Button).disabled).is_false()
	s.release_hold()
	s.press_hold(10000)
	s.tick(11500)
	await _settle()
	assert_int(calls.size()).is_equal(2)
	assert_str(JSON.parse_string(calls[1].body).idemKey).is_equal(JSON.parse_string(calls[0].body).idemKey)
	assert_str(_texts(s)).contains("was harvested")

func test_server_refusals_lock_the_button_with_the_right_text() -> void:
	replies = [{"status": 409, "text": '{"error":{"code":"in_battle","message":"x"}}'}]
	var s := _screen(_preview())
	await _settle()
	s.press_hold(0)
	s.tick(1500)
	await _settle()
	assert_str(_texts(s)).contains("This Beast is busy right now.")
	assert_bool((s.find_child("Hold", true, false) as Button).disabled).is_true()
	replies = [{"status": 404, "text": '{"error":{"code":"not_found","message":"x"}}'}]
	var s2 := _screen(_preview())
	await _settle()
	s2.press_hold(0)
	s2.tick(1500)
	await _settle()
	assert_str(_texts(s2)).contains("This Beast can't be harvested any more.")

func test_an_ineligible_beast_shows_why_and_has_no_hold_button() -> void:
	var s := _screen(_preview({"eligible": false, "reason": "too_low", "tier": null, "beMicro": null}))
	await _settle()
	assert_str(_texts(s)).contains("Harvest unlocks at Level 10.")
	assert_object(s.find_child("Hold", true, false)).is_null()
	s.press_hold(0)
	s.tick(2000)
	await _settle()
	assert_int(calls.size()).is_equal(0)
