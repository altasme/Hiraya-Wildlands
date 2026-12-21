# ENG-020: the editable formation (positions, reserve, same rules as formation_setup.md §2/§5; the server enforces them again).
extends GdUnitTestSuite

func _party() -> Array:
	var out: Array = []
	for i in 6:
		out.append({"id": "b%d" % i, "speciesId": "beast_ph_0%d" % ((i % 3) + 1), "level": 10, "hp": 40, "ready": true})
	out.append({"id": "down", "speciesId": "beast_ph_01", "level": 5, "hp": 0, "ready": false})
	return out

func _model() -> FormationModel:
	return FormationModel.create(_party(), {"front": "b0", "mid": "b1", "back": "b2"}, ["b3", "b4", "b5"], 4)

func test_loads_positions_reserve_and_version() -> void:
	var m := _model()
	assert_str(m.positions.front).is_equal("b0")
	assert_array(m.reserve).is_equal(["b3", "b4", "b5"])
	assert_int(m.version).is_equal(4)
	assert_str(m.where("b4")).is_equal("reserve")
	assert_str(m.where("down")).is_equal("")
	assert_array(m.unassigned()).is_equal(["down"])

func test_assigning_to_an_occupied_position_swaps_inside_the_formation() -> void:
	var m := _model()
	assert_str(m.assign("b0", "back")).is_equal("")
	assert_str(m.positions.front).is_equal("b2")
	assert_str(m.positions.back).is_equal("b0")
	assert_array(m.reserve).is_equal(["b3", "b4", "b5"])      # nothing else moved

func test_a_reserve_beast_takes_a_position_and_the_occupant_goes_to_the_reserve() -> void:
	var m := _model()
	assert_str(m.assign("b4", "mid")).is_equal("")
	assert_str(m.positions.mid).is_equal("b4")
	assert_array(m.reserve).is_equal(["b3", "b5", "b1"])
	assert_str(m.positions.front).is_equal("b0")              # the others stay

func test_a_fainted_or_resting_beast_can_be_listed_but_never_placed() -> void:
	var m := _model()
	assert_str(m.assign("down", "front")).is_equal("beast_not_ready")
	assert_str(m.positions.front).is_equal("b0")

func test_unknown_inputs_are_refused() -> void:
	var m := _model()
	assert_str(m.assign("b0", "side")).is_equal("unknown_position")
	assert_str(m.assign("ghost", "front")).is_equal("unknown_beast")

func test_at_least_one_active_beast_and_a_reserve_of_three() -> void:
	var m := FormationModel.create(_party(), {"front": "b0", "mid": null, "back": null}, ["b1", "b2", "b3"], 0)
	assert_str(m.to_reserve("b0")).is_equal("no_active_beast")
	assert_str(m.remove("b0")).is_equal("no_active_beast")
	var n := _model()
	assert_str(n.to_reserve("b0")).is_equal("reserve_too_large")   # reserve already holds three
	n.remove("b3")
	assert_str(n.to_reserve("b0")).is_equal("")
	assert_str(n.positions.front).is_equal("")
	assert_array(n.reserve).is_equal(["b4", "b5", "b0"])

func test_payloads_match_what_the_server_accepts() -> void:
	var m := FormationModel.create(_party(), {"front": "b0", "mid": null, "back": "b2"}, ["b3"], 2)
	assert_dict(m.to_payload()).is_equal({"positions": {"front": "b0", "mid": null, "back": "b2"}, "reserve": ["b3"]})
	assert_dict(m.to_confirm_formation()).is_equal({"front": "b0", "back": "b2"})

func test_differs_from_and_duplicate_are_independent() -> void:
	var m := _model()
	var copy := m.duplicate_model()
	assert_bool(m.differs_from(copy)).is_false()
	m.assign("b0", "mid")
	assert_bool(m.differs_from(copy)).is_true()
	assert_str(copy.positions.front).is_equal("b0")           # the copy is untouched
