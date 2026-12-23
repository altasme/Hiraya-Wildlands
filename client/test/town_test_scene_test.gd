extends GdUnitTestSuite
# The Tamer Center review scene (D-ENG-079): autotile numbering, collision of the building body, and a frame drawn without errors.

func _scene() -> TownTest:
	var t := TownTest.new()
	t.size = Vector2(1280, 720)
	add_child(t)
	return t

func test_autotile_case_matches_the_47_case_index() -> void:
	var idx: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/town_road_autotile_index.json"))
	assert_int(idx.cases.size()).is_equal(47)
	var bits := {Vector2i(0, -1): 1, Vector2i(1, -1): 2, Vector2i(1, 0): 4, Vector2i(1, 1): 8, Vector2i(0, 1): 16, Vector2i(-1, 1): 32, Vector2i(-1, 0): 64, Vector2i(-1, -1): 128}
	var seen := {}
	for m in 256:                                                    # every neighbourhood canonicalises into one of the 47 cases
		var paved := func(x: int, y: int) -> bool:
			var d := Vector2i(x - 5, y - 5)
			return bits.has(d) and (m & int(bits[d])) != 0
		var c := TownTest.autotile_case(paved, 5, 5)
		seen[c] = true
		assert_bool(idx.index.has(str(c))).is_true()
	assert_int(seen.size()).is_equal(47)
	assert_int(TownTest.autotile_case(func(_x: int, _y: int) -> bool: return false, 5, 5)).is_equal(0)
	assert_int(TownTest.autotile_case(func(_x: int, _y: int) -> bool: return true, 5, 5)).is_equal(255)
	assert_int(TownTest.autotile_case(func(x: int, y: int) -> bool: return x == 6 and y == 4, 5, 5)).is_equal(0)   # a lone diagonal counts for nothing

func test_building_body_blocks_and_the_entrance_and_apron_are_walkable() -> void:
	var t := _scene()
	assert_bool(t.walkable(Vector2i(45, 50))).is_true()              # the DES entrance tile (layout v2)
	assert_bool(t.walkable(Vector2i(46, 53))).is_true()              # the apron
	assert_bool(t.walkable(Vector2i(46, 40))).is_true()              # the north loop behind the building
	for p in [Vector2i(46, 48), Vector2i(40, 43), Vector2i(50, 47)]:
		assert_bool(t.walkable(p)).is_false()                        # the building body (draft cover, letter C)
	assert_bool(t.walkable(Vector2i(30, 53))).is_false()             # outside the walk bounds
	assert_int(t.body.size()).is_equal(92)                           # DES's 92 blocked building tiles
	t.queue_free()

func test_apron_up_to_the_foundation_is_paved_and_the_body_is_not() -> void:
	var t := _scene()
	assert_bool(t.paved(40, 50)).is_true()
	assert_bool(t.paved(52, 55)).is_true()
	assert_bool(t.paved(46, 46)).is_false()                          # the body
	t.queue_free()

func test_draws_frames_and_walks_without_errors() -> void:
	var t := _scene()
	await await_idle_frame()
	await await_idle_frame()
	var start := t.cell
	t.cell = Vector2i(46, 51)
	await await_idle_frame()
	await await_idle_frame()
	assert_object(start).is_equal(Vector2i(46, 53))
	assert_bool(t._tex.has("base_graded") and t._tex.has("over") and t._tex.has("lamp")).is_true()
	t.queue_free()
