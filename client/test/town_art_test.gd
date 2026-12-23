extends GdUnitTestSuite
# ART (H-ART-0202): the painted Town v2 layers. Rendering itself is checked by captures; these cases pin the wiring and the prop rules.

func test_world_art_alone_draws_as_before() -> void:
	var a := WorldArt.load_default()
	assert_bool(a.paint_ground).is_true()
	assert_bool(a.prop_filter.is_valid()).is_false()
	assert_bool(a.extra_sorted.is_valid()).is_false()
	assert_array(a.skip_landmarks).is_empty()

func test_attach_puts_layers_around_the_map_and_sets_the_hooks() -> void:
	var a := WorldArt.load_default()
	var root := Control.new()
	var map := Control.new()
	root.add_child(map)
	add_child(root)
	var t := TownArt.attach(a, root, map, func() -> Dictionary: return {})
	assert_object(t).is_not_null()
	assert_int(root.get_node("TownUnder").get_index()).is_less(map.get_index())
	assert_int(root.get_node("TownOver").get_index()).is_greater(map.get_index())
	assert_bool(a.paint_ground).is_false()
	assert_array(a.skip_landmarks).contains(["tamer_center"])
	assert_bool(a.prop_filter.is_valid()).is_true()
	assert_int(t.sorted_items(Vector2.ZERO, 1.0).size()).is_equal(6)       # building base, sign, fringe, three lamps
	root.queue_free()

func test_attach_returns_null_and_changes_nothing_without_art() -> void:
	var root := Control.new()
	var map := Control.new()
	root.add_child(map)
	assert_object(TownArt.attach(null, root, map, Callable())).is_null()
	assert_int(root.get_child_count()).is_equal(1)
	root.free()

func test_props_never_stand_on_paving_or_the_building() -> void:
	var a := WorldArt.load_default()
	var root := Control.new()
	var map := Control.new()
	root.add_child(map)
	add_child(root)
	var t := TownArt.attach(a, root, map, func() -> Dictionary: return {})
	assert_str(t.letter(45, 53)).is_equal(".")
	assert_bool(t.prop_visible({"id": "prop_tree_a", "x": 45 * 64 + 32, "y": 53 * 64 + 40})).is_false()      # plaza paving
	assert_str(t.letter(40, 45)).is_equal("C")
	assert_bool(t.prop_visible({"id": "prop_tree_a", "x": 40 * 64 + 32, "y": 45 * 64 + 40})).is_false()      # building body
	assert_bool(t.prop_visible({"id": "prop_tree_a", "x": 5 * 64 + 32, "y": 5 * 64 + 40})).is_true()         # outside the painted region: untouched
	root.queue_free()

func test_west_lane_crown_clearing_keeps_low_props_and_hides_tall_crowns_over_the_lane() -> void:
	var a := WorldArt.load_default()
	var root := Control.new()
	var map := Control.new()
	root.add_child(map)
	add_child(root)
	var t := TownArt.attach(a, root, map, func() -> Dictionary: return {})
	assert_str(t.letter(18, 46)).is_equal("=")
	var south_of_lane := {"id": "prop_tree_a", "x": 18 * 64 + 32, "y": 48 * 64 + 40}
	assert_bool(t.prop_visible(south_of_lane)).is_false()                                                    # a crown would cover the lane
	assert_bool(t.prop_visible({"id": "prop_rock_a", "x": 18 * 64 + 32, "y": 48 * 64 + 40})).is_true()        # a low rock may sit beside it
	root.queue_free()
