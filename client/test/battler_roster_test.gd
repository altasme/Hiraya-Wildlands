extends GdUnitTestSuite
# Director 2026-12-22 (priority 1/2): all eight approved battlers load in the real BattleScreen; the Batch 1 candidates load only through the review variant and
# have the same silhouette-height class so the unchanged row-scale rule applies. The game itself never sets the candidate variant.

func _screen(variant := "approved") -> BattleScreen:
	var s := BattleScreen.new()
	s.art_variant = variant
	auto_free(s)
	return s

func test_all_eight_approved_battlers_load() -> void:
	var s := _screen()
	for i in range(1, 9):
		var tex := s._battler("beast_ph_%02d" % i)
		assert_object(tex).override_failure_message("beast_ph_%02d" % i).is_not_null()
		assert_bool(tex.get_height() >= 376 and tex.get_height() <= 496).is_true()

func test_the_default_variant_is_approved_and_unknown_species_stay_boxes() -> void:
	var s := _screen()
	assert_str(s.art_variant).is_equal("approved")
	assert_object(s._battler("beast_ph_09")).is_null()
	assert_object(s._battler("")).is_null()

func test_candidates_load_only_in_the_review_variant_and_keep_the_height_class() -> void:
	var a := _screen()
	var c := _screen("candidate")
	for i in range(1, 9):
		var id := "beast_ph_%02d" % i
		var ta := a._battler(id)
		var tc := c._battler(id)
		assert_object(tc).override_failure_message(id).is_not_null()
		assert_int(tc.get_height()).override_failure_message(id).is_equal(ta.get_height())      # same class height: the unchanged row scale applies
		assert_bool(tc != ta).is_true()                                                             # a different file, so the approved one was not replaced
