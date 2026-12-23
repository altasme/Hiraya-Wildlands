extends GdUnitTestSuite

func test_loads_the_placeholder_world_and_every_texture() -> void:
	var a := WorldArt.load_default()
	assert_bool(a.ok).is_true()
	assert_object(a.size_tiles).is_equal(Vector2i(96, 70))
	assert_int(a.ground_index(0, 0)).is_greater_equal(0)
	assert_int(a.ground_index(-1, 0)).is_equal(-1)          # off the map draws nothing
	assert_int(a.ground_index(96, 0)).is_equal(-1)

func test_every_server_npc_has_art_and_the_gate_follows_the_warden() -> void:
	for id in ["npc_ph_01", "npc_ph_02", "npc_ph_03", "npc_ph_04"]:
		assert_bool(WorldArt.has_npc_art(id)).is_true()
	assert_bool(WorldArt.has_npc_art("npc_unknown")).is_false()
	assert_bool(WorldArt.gate_open([{"id": "npc_ph_04", "available": true}])).is_false()
	assert_bool(WorldArt.gate_open([{"id": "npc_ph_04", "available": false, "reason": "locked"}])).is_false()
	assert_bool(WorldArt.gate_open([{"id": "npc_ph_04", "available": false, "reason": "done"}])).is_true()
	assert_bool(WorldArt.gate_open([])).is_false()

func test_draws_a_view_without_errors() -> void:
	var a := WorldArt.load_default()
	var host := Control.new()
	host.size = Vector2(748, 396)
	add_child(host)
	var done := [false]
	host.draw.connect(func() -> void:
		a.draw(host, Vector2i(48, 51), Vector2i(17, 9), 44.0, 1234, [{"id": "npc_ph_01", "x": 28, "y": 51}, {"id": "npc_ph_04", "x": 47, "y": 26, "available": false, "reason": "done"}], true)
		done[0] = true)
	host.queue_redraw()
	await await_idle_frame()
	await await_idle_frame()
	assert_bool(done[0]).is_true()
	host.queue_free()

func test_walk_frame_is_locked_to_distance_and_every_tile_ends_on_a_contact_pose() -> void:
	var a := WorldArt.load_default()
	a.tamer_update(Vector2i(10, 10), 0.0)                       # first draw: no slide
	a.tamer_update(Vector2i(11, 10), 1000.0)                    # step east, slide starts
	a.tamer_update(Vector2i(11, 10), 1000.0 + WorldArt.STEP_MS * 0.5)
	assert_float(a.tamer_pos().x).is_equal_approx(10.5, 0.001)
	assert_str(a.tamer_pose()).contains("0.50 tiles").contains("frame 5")       # start frame 3 + 2 frames of the 4 per tile
	a.tamer_update(Vector2i(11, 10), 1000.0 + WorldArt.STEP_MS * 2.0)
	assert_str(a.tamer_pose()).contains("1.00 tiles").contains("frame 7")       # a whole tile lands on the contact pose
	a.tamer_update(Vector2i(12, 10), 2000.0)                    # chained step: the distance keeps counting (no reset between tiles)
	a.tamer_update(Vector2i(12, 10), 2000.0 + WorldArt.STEP_MS)
	assert_str(a.tamer_pose()).contains("2.00 tiles").contains("frame 3")       # two tiles = one full 8-frame cycle

func test_review_preview_walks_in_place_at_the_step_cadence() -> void:
	var a := WorldArt.load_default()
	a.tamer_preview("left", true, WorldArt.STEP_MS / 1000.0)    # one tile of walking in place
	assert_str(a.tamer_pose()).contains("left walk 1.00 tiles").contains("frame 7")
	a.tamer_preview("up", false, 0.016)
	assert_str(a.tamer_pose()).contains("up walk")              # keeps the pose until the next draw settles it into idle
