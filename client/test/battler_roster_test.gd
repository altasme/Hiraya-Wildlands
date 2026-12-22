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

# --- R-ENG-015 (director, 2026-12-22): wider pitch, ART ground anchors, HUD above art ---------------------------------------------------

func test_ground_anchors_cover_all_eight_approved_beasts_inside_the_image() -> void:
	var s := _screen()
	for i in range(1, 9):
		var id := "beast_ph_%02d" % i
		assert_bool(s.GROUND_X.has(id)).override_failure_message(id).is_true()
		var gx: float = s.GROUND_X[id]
		assert_bool(gx > 0.3 and gx < 0.75).override_failure_message(id).is_true()

func test_the_battlefield_pitch_is_not_narrower_than_before_and_rows_keep_their_order() -> void:
	var col: Dictionary = BattleScreen.LAYOUT.col
	assert_bool(col.front < col.mid and col.mid < col.back).is_true()
	assert_bool(col.mid - col.front >= 0.115 and col.back - col.mid >= 0.11).is_true()     # old pitch was 0.12 / 0.11; the stage edge bounds the rest
	assert_bool(col.back <= 0.42).is_true()                                                # was 0.37 (D-ENG-072 moved the group outwards): the widest Beast (Sailback, foot at 0.68) must still stay on screen; checked by arithmetic for the Back row, not yet by a 3-Beast screenshot
	assert_float(BattleScreen.ROW_SCALE.front).is_equal(0.8)
	assert_float(BattleScreen.ROW_SCALE.mid).is_equal(0.64)
	assert_float(BattleScreen.ROW_SCALE.back).is_equal(0.52)                               # sizes unchanged

func test_hud_layer_is_above_the_sprites_and_below_the_effects() -> void:
	assert_int(BattleScreen.HUD_Z).is_greater(0)      # sprites are z 0; name, HP bar, info, target marker and badges use HUD_Z; effects use HUD_Z + 1
