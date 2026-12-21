# ENG-017: Wallet screen driven through a fake transport (UX wallet.md T-UX-WL1…WL5).
extends GdUnitTestSuite

var replies: Array = []
var calls: Array = []

func before_test() -> void:
	replies = []
	calls = []

func _fake(method: String, url: String, _h: PackedStringArray, _b: String) -> Dictionary:
	calls.append(method + " " + url)
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _screen() -> WalletScreen:
	var a: ApiClient = auto_free(ApiClient.new())
	add_child(a)
	a.base_url = "http://test/api"
	a.transport = _fake
	var s := WalletScreen.new()
	s.api = a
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

func _wallet(over := {}) -> String:
	var w := {"bc": 1250, "be": {"availableMicro": 500000, "holdMicro": 0},
		"bcActivity": [{"amount": 40, "reason": "battle_reward", "at": "x"}, {"amount": -500, "reason": "healing_potion_purchase", "at": "x"}],
		"beActivity": [{"amount": 500000, "reason": "harvest", "at": "x"}]}
	w.merge(over, true)
	return JSON.stringify({"wallet": w})

func test_number_formatting() -> void:
	assert_str(WalletScreen.bc_text(1250)).is_equal("1,250 BC")
	assert_str(WalletScreen.bc_text(0)).is_equal("0 BC")
	assert_str(WalletScreen.bc_text(1234567)).is_equal("1,234,567 BC")
	assert_str(WalletScreen.be_text(500000)).is_equal("0.5 BE")          # T-UX-WL4
	assert_str(WalletScreen.be_text(3000000)).is_equal("3 BE")
	assert_str(WalletScreen.be_text(1234567890123)).is_equal("1,234,567.890123 BE")

func test_reasons_read_as_words_never_raw_ids() -> void:
	assert_str(WalletScreen.reason_text("healing_potion_purchase")).is_equal("Healing Potion")
	assert_str(WalletScreen.reason_text("some_new_reason")).is_equal("Some New Reason")

func test_shows_both_balances_entries_and_no_php_for_be() -> void:
	replies = [{"status": 200, "text": _wallet()}]
	var s := _screen()
	await _settle()
	var t := _texts(s)
	assert_str(t).contains("1,250 BC")
	assert_str(t).contains("0.5 BE")
	assert_str(t).contains("+40 BC  Victory")
	assert_str(t).contains("−500 BC  Healing Potion")
	assert_str(t).contains("+0.5 BE  Harvest")
	assert_str(t).contains("Reference values are not payouts.")
	assert_str(t.to_lower()).not_contains("php")       # T-UX-WL5
	assert_str(t).not_contains("₱")
	assert_bool((s.find_child("Withdraw", true, false) as Button).disabled).is_true()
	assert_str(t).contains("Withdrawals open later.")
	assert_array(calls).is_equal(["GET http://test/api/wallet"])

func test_a_new_account_shows_zero_and_a_hint() -> void:
	replies = [{"status": 200, "text": _wallet({"bc": 0, "be": {"availableMicro": 0, "holdMicro": 0}, "bcActivity": [], "beActivity": []})}]
	var s := _screen()
	await _settle()
	var t := _texts(s)
	assert_str(t).contains("0 BC")
	assert_str(t).contains("0 BE")
	assert_str(t).contains("Nothing here yet")

func test_offline_shows_a_stale_note_and_a_retry_that_recovers() -> void:
	replies = [{"status": 0, "text": ""}, {"status": 200, "text": _wallet()}]
	var s := _screen()
	await _settle()
	assert_str(_texts(s)).contains("Can't reach the game")
	assert_str(_texts(s)).contains("— BC")
	(s.find_child("Retry", true, false) as Button).pressed.emit()
	await _settle()
	assert_str(_texts(s)).contains("1,250 BC")
	assert_str(_texts(s)).not_contains("Can't reach the game")

func test_after_a_successful_load_going_offline_keeps_the_last_numbers() -> void:
	replies = [{"status": 200, "text": _wallet()}, {"status": 0, "text": ""}]
	var s := _screen()
	await _settle()
	s.refresh()
	await _settle()
	assert_str(_texts(s)).contains("1,250 BC")
	assert_str(_texts(s)).contains("Showing the last known balance")
