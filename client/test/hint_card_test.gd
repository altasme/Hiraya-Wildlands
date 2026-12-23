extends GdUnitTestSuite
# HintCard (DES ui.hint.*): approved text only, shown once, dismissible, never blocks input.

func test_only_the_approved_warden_hint_has_text() -> void:
	assert_array(HintCard.TEXT.keys()).is_equal(["ui.hint.h10"])
	assert_str(HintCard.TEXT[HintCard.H10]).is_equal("Beasts around Level 7 do best. Mix different Beast types and try another order if you lose.")

func test_shown_once_per_key() -> void:
	var seen := {}
	assert_bool(HintCard.should_show(HintCard.H10, seen)).is_true()
	var c := HintCard.make(HintCard.H10, seen)
	auto_free(c)
	assert_bool(HintCard.should_show(HintCard.H10, seen)).is_false()

func test_unapproved_or_unknown_keys_never_show() -> void:
	assert_bool(HintCard.should_show("ui.hint.round30", {})).is_false()
	assert_bool(HintCard.should_show("nope", {})).is_false()

func test_the_card_never_blocks_input_and_dismiss_closes_it() -> void:
	var seen := {}
	var c := HintCard.make(HintCard.H10, seen)
	add_child(c)
	var got: Array[String] = []
	c.dismissed.connect(func(k: String) -> void: got.append(k))
	assert_int(c.mouse_filter).is_equal(Control.MOUSE_FILTER_IGNORE)
	assert_int((c.find_child("Card", true, false) as Control).mouse_filter).is_equal(Control.MOUSE_FILTER_IGNORE)
	assert_int((c.find_child("Text", true, false) as Label).max_lines_visible).is_equal(2)
	(c.find_child("Dismiss", true, false) as Button).pressed.emit()
	assert_array(got).is_equal([HintCard.H10])
	await get_tree().process_frame
	assert_bool(is_instance_valid(c) and not c.is_queued_for_deletion()).is_false()
