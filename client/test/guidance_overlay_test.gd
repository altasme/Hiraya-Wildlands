extends GdUnitTestSuite
# GuidanceOverlay and WelcomeBanner (DES D-DES-105): approval boundary, once-only hint, banner per defeat, non-blocking.

func test_warden_confirm_gives_the_approved_hint_once_and_only_for_the_warden() -> void:
	var seen := {}
	assert_str(GuidanceOverlay.decide("warden_confirm", {"npc_id": "npc_ph_01"}, seen, false).kind).is_equal("none")
	var d := GuidanceOverlay.decide("warden_confirm", {"npc_id": "npc_ph_04"}, seen, false)
	assert_str(d.kind).is_equal("hint")
	assert_bool(d.proposed).is_false()
	seen[HintCard.H10] = true
	assert_str(GuidanceOverlay.decide("warden_confirm", {"npc_id": "npc_ph_04"}, seen, false).kind).is_equal("none")

func test_the_proposed_banner_needs_the_switch_and_a_need_for_recovery() -> void:
	assert_str(GuidanceOverlay.decide("defeat_return", {"needs_recovery": true}, {}, false).kind).is_equal("none")
	assert_str(GuidanceOverlay.decide("defeat_return", {"needs_recovery": false}, {}, true).kind).is_equal("none")
	var d := GuidanceOverlay.decide("defeat_return", {"needs_recovery": true}, {}, true)
	assert_str(d.kind).is_equal("banner")
	assert_bool(d.proposed).is_true()

func test_unknown_events_do_nothing() -> void:
	assert_str(GuidanceOverlay.decide("anything", {}, {}, true).kind).is_equal("none")

func test_overlay_shows_the_hint_once_and_never_stacks_banners() -> void:
	var ov := GuidanceOverlay.new()
	ov.allow_proposed = true
	auto_free(ov)
	add_child(ov)
	ov.notify("warden_confirm", {"npc_id": "npc_ph_04"})
	ov.notify("warden_confirm", {"npc_id": "npc_ph_04"})
	assert_int(ov.find_children("*", "HintCard", true, false).size()).is_equal(1)
	ov.notify("defeat_return", {"needs_recovery": true})
	await get_tree().process_frame
	ov.notify("defeat_return", {"needs_recovery": true})
	await get_tree().process_frame
	await get_tree().process_frame
	var live := ov.find_children("*", "WelcomeBanner", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())
	assert_int(live.size()).is_equal(1)

func test_banner_text_is_two_lines_input_transparent_and_dismissible() -> void:
	var b := WelcomeBanner.new()
	b.seconds = 0.0
	add_child(b)
	await get_tree().process_frame
	assert_str((b.find_child("Title", true, false) as Label).text).is_equal("Welcome back.")
	assert_str((b.find_child("Hint", true, false) as Label).text).is_equal("Your Beasts need recovery. Open the Tamer Center to heal them.")
	assert_int(b.mouse_filter).is_equal(Control.MOUSE_FILTER_IGNORE)
	assert_int((b.find_child("Card", true, false) as Control).mouse_filter).is_equal(Control.MOUSE_FILTER_IGNORE)
	var got: Array = []
	b.dismissed.connect(func() -> void: got.append(1))
	(b.find_child("Dismiss", true, false) as Button).pressed.emit()
	assert_array(got).is_equal([1])

func test_banner_texts_equal_the_strings_file() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://../documentation/design/text/prototype_strings_v1.json"))
	var by := {}
	for s: Dictionary in data.strings:
		by[s.key] = s
	assert_str(by["ui.tc.welcome_back"].text).is_equal(WelcomeBanner.T_TITLE)
	assert_str(by["ui.tc.welcome_back_hint"].text).is_equal(WelcomeBanner.T_HINT)
	assert_str(by["ui.tc.welcome_back_hint"].status).is_equal("PROPOSED")
	assert_str(by[HintCard.H10].text).is_equal(HintCard.TEXT[HintCard.H10])
	assert_str(by[HintCard.H10].status).is_equal("APPROVED")
