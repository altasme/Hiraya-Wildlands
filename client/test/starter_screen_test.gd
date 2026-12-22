extends GdUnitTestSuite
# D-ENG-051: the starter pick (new-player journey step 1) through a fake transport. Texts are DES's (tamer_creation.md, taming_purchase.md).

var calls: Array = []
var replies: Array = []

func before_test() -> void:
	calls = []
	replies = []

func _fake(method: String, url: String, _headers: PackedStringArray, body: String) -> Dictionary:
	calls.append({"method": method, "url": url, "body": body})
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _session() -> Node:
	var s: Node = auto_free(load("res://src/autoload/session.gd").new())
	s.save_path = "user://test_session_%d.cfg" % Time.get_ticks_usec()
	add_child(s)
	s.api.base_url = "http://test/api"
	s.api.transport = _fake
	return s

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

func _starters_reply(price := 30000) -> Dictionary:
	var rows := []
	for id in ["beast_ph_01", "beast_ph_02", "beast_ph_03"]:
		rows.append({"speciesId": id, "rarity": "common", "element": "flora", "maxHp": 11, "apMax": 4, "priceCentavos": price})
	return {"status": 200, "text": JSON.stringify({"starters": rows})}

func _purchase_reply(status: String, code := 201) -> Dictionary:
	return {"status": code, "text": JSON.stringify({"purchase": {"id": "p1", "status": status, "priceCentavos": 30000}})}

func _screen(price := 30000) -> StarterScreen:
	var s := _session()
	replies.append(_starters_reply(price))
	var scr := StarterScreen.new()
	scr.session = s
	auto_free(scr)
	add_child(scr)
	await _settle()
	return scr

func _label(scr: Control, node_name: String) -> String:
	return (scr.find_child(node_name, true, false) as Label).text

func test_a_tamer_with_no_beast_needs_the_starter_pick() -> void:
	assert_bool(StarterScreen.needed({"ok": true, "data": {"beasts": []}})).is_true()
	assert_bool(StarterScreen.needed({"ok": true, "data": {"beasts": [{"id": "b"}]}})).is_false()
	assert_bool(StarterScreen.needed({"ok": false, "code": "network"})).is_false()      # an unreachable server never traps the player on this screen

func test_prices_are_formatted_from_integer_centavos() -> void:
	assert_str(StarterScreen.price_text(30000)).is_equal("₱300")
	assert_str(StarterScreen.price_text(35050)).is_equal("₱350.50")

func test_the_pick_screen_lists_the_three_starters_with_the_approved_banner() -> void:
	var scr := await _screen()
	assert_str(_label(scr, "Banner")).is_equal("Test build. Payments are simulated; no real money is used.")
	assert_str(calls[0].url).is_equal("http://test/api/starters")
	for id in ["beast_ph_01", "beast_ph_02", "beast_ph_03"]:
		assert_object(scr.find_child("Pick_" + id, true, false)).is_not_null()
	assert_bool((scr.find_child("Primary", true, false) as Button).disabled).is_true()      # nothing chosen yet
	scr.pick("beast_ph_02")
	assert_bool((scr.find_child("Primary", true, false) as Button).disabled).is_false()

func test_the_confirmation_says_the_starter_is_free_and_final_with_no_price() -> void:
	var scr := await _screen(12300)
	scr.pick("beast_ph_01")
	scr._on_primary()
	assert_str(_label(scr, "Question")).is_equal("Choose Beast Ph 01 as your first Beast?")
	assert_str(_label(scr, "Free")).is_equal("Your first Beast is free.")
	assert_str((scr.find_child("Primary", true, false) as Button).text).is_equal("Choose")
	for l in scr.find_children("*", "Label", true, false):
		assert_bool((l as Label).text.contains("₱")).is_false()

func test_paying_sends_the_item_and_target_but_never_a_price() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_03")
	scr._on_primary()
	replies.append(_purchase_reply("pending"))
	await scr.pay()
	var body: Dictionary = JSON.parse_string(calls[1].body)
	assert_str(calls[1].url).is_equal("http://test/api/purchases")
	assert_dict(body).is_equal({"skuId": "sku_starter_beast", "targetId": "beast_ph_03", "idemKey": StarterScreen.idem_key("beast_ph_03")})
	assert_int(scr.stage).is_equal(StarterScreen.Stage.WAITING)
	assert_str(_label(scr, "Waiting")).is_equal("Waiting for payment")

func test_tamed_is_shown_only_when_the_server_says_fulfilled() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_01")
	scr._on_primary()
	replies.append(_purchase_reply("pending"))
	await scr.pay()
	replies.append(_purchase_reply("pending", 200))
	await scr.poll_once()
	assert_int(scr.stage).is_equal(StarterScreen.Stage.WAITING)          # still pending: no optimistic "tamed"
	replies.append(_purchase_reply("fulfilled", 200))
	await scr.poll_once()
	assert_int(scr.stage).is_equal(StarterScreen.Stage.DONE)
	assert_str(_label(scr, "Done")).is_equal("Beast Ph 01 is tamed!")
	var got := []
	scr.finished.connect(func(next: String) -> void: got.append(next))
	scr._on_primary()
	assert_array(got).is_equal(["ready"])

func test_a_failed_payment_says_so_and_the_choice_can_be_retried() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_01")
	scr._on_primary()
	replies.append(_purchase_reply("pending"))
	await scr.pay()
	replies.append(_purchase_reply("failed", 200))
	await scr.poll_once()
	assert_int(scr.stage).is_equal(StarterScreen.Stage.CONFIRM)
	assert_str(scr.error_text()).is_equal("Payment didn't go through. You were not charged.")

func test_dormant_paid_path_when_purchases_are_off_the_player_may_continue_without_a_beast() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_01")
	scr._on_primary()
	replies.append({"status": 403, "text": '{"error":{"code":"payments_disabled","message":"payments are not available yet"}}'})
	await scr.pay()
	assert_str(scr.error_text()).is_equal("Purchases are not available yet.")
	var got := []
	scr.finished.connect(func(next: String) -> void: got.append(next))
	assert_bool((scr.find_child("Link", true, false) as Button).visible).is_true()
	scr._on_link()
	assert_array(got).is_equal(["ready_without_beast"])

func test_unmapped_server_codes_never_show_raw_and_the_empty_list_has_its_approved_text() -> void:
	assert_str(StarterScreen._text_for("rate_limited")).is_equal(FormationScreen.FALLBACK_TEXT)
	assert_str(StarterScreen._text_for("not_configured")).is_equal("Starter Beasts are not available yet.")
	assert_str(StarterScreen._text_for("starter_already_purchased")).is_equal("You already have a payment in progress for this Beast.")

func test_the_idempotency_key_is_a_stable_uuid_per_species() -> void:
	var uuid := RegEx.create_from_string("^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
	var k := StarterScreen.idem_key("beast_ph_01")
	assert_bool(uuid.search(k) != null).is_true()                                   # the server rejects anything else (invalid_idem_key)
	assert_str(StarterScreen.idem_key("beast_ph_01")).is_equal(k)                  # same species, same key: a restart resumes the purchase
	assert_str(StarterScreen.idem_key("beast_ph_02")).is_not_equal(k)

func test_choosing_sends_only_the_species_and_the_server_grants_the_free_starter() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_02")
	scr._on_primary()
	replies.append({"status": 201, "text": JSON.stringify({"granted": true, "beast": {"id": "b1", "speciesId": "beast_ph_02"}})})
	await scr.claim()
	assert_str(calls[calls.size() - 1].url).ends_with("/starters/claim")
	assert_str(calls[calls.size() - 1].body).is_equal('{"speciesId":"beast_ph_02"}')       # the species only: no price, no purchase
	assert_int(scr.stage).is_equal(StarterScreen.Stage.DONE)
	assert_str(_label(scr, "Done")).is_equal("Beast Ph 02 is tamed!")
	var got := []
	scr.finished.connect(func(next: String) -> void: got.append(next))
	scr._on_primary()
	assert_array(got).is_equal(["ready"])
	assert_int(calls.filter(func(c: Dictionary) -> bool: return str(c.url).ends_with("/purchases")).size()).is_equal(0)   # nothing was bought

func test_a_refused_claim_says_so_and_keeps_the_choice_screen() -> void:
	var scr := await _screen()
	scr.pick("beast_ph_01")
	scr._on_primary()
	replies.append({"status": 409, "text": '{"error":{"code":"starter_already_chosen","message":"x"}}'})
	await scr.claim()
	assert_int(scr.stage).is_equal(StarterScreen.Stage.PICK)
	assert_str(scr.error_text()).is_equal("You already have your first Beast.")
	scr._on_primary()
	replies.append({"status": 0, "text": ""})
	await scr.claim()
	assert_str(scr.error_text()).is_equal("Can't reach the game")
