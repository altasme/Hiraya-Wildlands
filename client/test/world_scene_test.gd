# ENG-021 (KI-ENG-040): the minimum world scene hosting the encounter flow, driven by the server's message shapes through a fake realtime client.
extends GdUnitTestSuite

class FakeRt extends RealtimeClient:
	var sent: Array = []
	func open() -> void: pass
	func is_ready() -> bool: return true
	func world_resume(ref := "") -> void: sent.append(["world_resume"])
	func resume(ref := "") -> void: sent.append(["resume"])
	func move_step(x: int, y: int, ref := "") -> void: sent.append(["move_step", x, y])
	func npc_interact(id: String, ref := "") -> void: sent.append(["npc_interact", id])
	func poi_interact(id: String, ref := "") -> void: sent.append(["poi_interact", id])
	func open_battle(id: String, ref := "") -> void: sent.append(["open", id])
	func confirm_battle(id: String, f := {}, ref := "") -> void: sent.append(["confirm", id, f])
	func cancel_battle(id: String, ref := "") -> void: sent.append(["cancel", id])

var replies: Array = []

func _fake(_m: String, _u: String, _h: PackedStringArray, _b: String) -> Dictionary:
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _party() -> Array:
	return [
		{"id": "b0", "speciesId": "beast_ph_01", "level": 10, "hp": 40, "ready": true},
		{"id": "b1", "speciesId": "beast_ph_02", "level": 9, "hp": 35, "ready": true},
		{"id": "b2", "speciesId": "beast_ph_03", "level": 8, "hp": 30, "ready": true},
	]

func _formation_reply() -> Dictionary:
	return {"status": 200, "text": JSON.stringify({"formation": {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": [], "version": 1, "saved": true, "corrections": [], "beasts": _party(), "locked": false}})}

func _world() -> Array:
	replies = []
	var api: ApiClient = auto_free(ApiClient.new())
	add_child(api)
	api.transport = _fake
	var rt := FakeRt.new()
	auto_free(rt)
	var w := WorldScene.new()
	w.api = api
	w.rt = rt
	auto_free(w)
	add_child(w)
	rt.world_state.emit({"regionId": "region_ph_01", "x": 12, "y": 30, "serverTimeMs": 0,
		"npcs": [{"id": "npc_ph_01", "x": 14, "y": 30, "facing": "west", "available": true}],
		"pois": [{"id": "poi_ph_01", "x": 13, "y": 31, "available": true}]})
	return [w, rt]

func _view(kind: String, phase: String, npc: Variant = null) -> Dictionary:
	return {"id": "e1", "kind": kind, "status": "setup", "phase": phase, "setup": {"encounterId": "e1", "kind": kind, "habitat": "hab_dense_forest" if npc == null else null,
		"npcId": npc, "enemy": [{"uid": "wild_1", "speciesId": "beast_ph_04", "level": 3}], "formation": {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": []}, "corrections": []}}

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

func test_world_state_places_the_tamer_and_lists_what_is_near() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	assert_that(w.pos).is_equal(Vector2i(12, 30))
	assert_object(w.find_child("Npc_npc_ph_01", true, false)).is_not_null()
	assert_object(w.find_child("Poi_poi_ph_01", true, false)).is_not_null()
	assert_str((w.find_child("Status", true, false) as Label).text).is_equal("At (12, 30).")

func test_a_step_is_a_request_the_server_answers() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	w.step("right")
	assert_array(rt.sent[-1]).is_equal(["move_step", 13, 30])
	w.step("right")                                          # one request at a time
	assert_int(rt.sent.filter(func(m: Array) -> bool: return m[0] == "move_step").size()).is_equal(1)
	rt.move_ok.emit(13, 30)
	assert_that(w.pos).is_equal(Vector2i(13, 30))
	w.step("up")
	rt.move_reject.emit("blocked", 13, 30)
	assert_that(w.pos).is_equal(Vector2i(13, 30))
	assert_str((w.find_child("Status", true, false) as Label).text).is_equal("You can't go that way.")   # DES R-ENG-016 #1, verbatim; the code is logged, not shown

func test_wild_encounter_pending_open_cancel_resume_same_encounter_then_confirm() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	# the step started a wild encounter: it arrives Pending and the flow opens it
	w.step("right")
	rt.encounter_started.emit({"type": "encounter_start", "source": "habitat", "x": 13, "y": 30, "battleId": "e1", "view": _view("wild", "pending")})
	assert_that(w.pos).is_equal(Vector2i(13, 30))                # the step that started it was committed: the Tamer stands on the new tile
	assert_array(rt.sent[-1]).is_equal(["open", "e1"])
	replies.append(_formation_reply())
	rt.battle_opened.emit(_view("wild", "setup"))
	await _settle()
	assert_object(w.flow.screen).is_not_null()
	var steps_before := rt.sent.filter(func(m: Array) -> bool: return m[0] == "move_step").size()
	w.step("left")                                           # the confirmation holds the Tamer in place
	assert_int(rt.sent.filter(func(m: Array) -> bool: return m[0] == "move_step").size()).is_equal(steps_before)
	# Not now: cancel; the server answers persisted = true
	w.flow.screen.not_now.emit()
	assert_array(rt.sent[-1]).is_equal(["cancel", "e1"])
	rt.battle_cancelled.emit("e1", true)
	assert_bool((w.find_child("ResumeEncounter", true, false) as Button).visible).is_true()
	assert_str((w.find_child("Status", true, false) as Label).text).contains("waiting")
	# resume: ask the server for the live encounter; it is the same one, Pending
	(w.find_child("ResumeEncounter", true, false) as Button).pressed.emit()
	assert_array(rt.sent[-1]).is_equal(["resume"])
	rt.battle_state.emit(_view("wild", "pending"))
	assert_array(rt.sent[-1]).is_equal(["open", "e1"])
	replies.append(_formation_reply())
	rt.battle_opened.emit(_view("wild", "setup"))
	await _settle()
	assert_str(w.flow.battle_id).is_equal("e1")              # the same encounter id
	w.flow.screen.fight.emit({})
	assert_array(rt.sent[-1]).is_equal(["confirm", "e1", {}])

func test_npc_and_poi_setups_cancel_without_a_waiting_encounter() -> void:
	for kind in ["npc", "poi"]:
		var a := _world()
		var w: WorldScene = a[0]
		var rt: FakeRt = a[1]
		if kind == "npc":
			w.interact_npc("npc_ph_01")
			assert_array(rt.sent[-1]).is_equal(["npc_interact", "npc_ph_01"])
		else:
			w.interact_poi("poi_ph_01")
			assert_array(rt.sent[-1]).is_equal(["poi_interact", "poi_ph_01"])
		replies.append(_formation_reply())
		rt.encounter_started.emit({"type": "encounter_start", "source": kind, "battleId": "e1", "view": _view("npc" if kind == "npc" else "wild", "setup", "npc_ph_01" if kind == "npc" else null)})
		await _settle()
		assert_object(w.flow.screen).is_not_null()
		w.flow.screen.not_now.emit()
		rt.battle_cancelled.emit("e1", false)
		assert_bool((w.find_child("ResumeEncounter", true, false) as Button).visible).is_false()
		assert_str((w.find_child("Status", true, false) as Label).text).is_equal("Cancelled.")
		assert_object(w.find_child("Npc_npc_ph_01" if kind == "npc" else "Poi_poi_ph_01", true, false)).is_not_null()   # still available

func test_an_expired_encounter_is_reported_and_clears_the_waiting_state() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	rt.encounter_started.emit({"type": "encounter_start", "source": "habitat", "battleId": "e1", "view": _view("wild", "pending")})
	replies.append(_formation_reply())
	rt.battle_opened.emit(_view("wild", "setup"))
	await _settle()
	rt.server_error.emit("encounter_expired", "over", "confirm")
	assert_bool((w.find_child("ResumeEncounter", true, false) as Button).visible).is_false()
	assert_str((w.find_child("Status", true, false) as Label).text).is_equal("The Beast has moved on.")

func test_the_battle_screen_ignores_a_setup_view() -> void:
	var s := BattleScreen.new()
	auto_free(s)
	add_child(s)
	s._on_state(_view("wild", "setup"))
	assert_str(s._battle_id).is_equal("")

func test_movement_refusals_do_not_show_raw_server_codes() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	rt.move_reject.emit("blocked", 12, 30)
	var t := (w.find_child("Status", true, false) as Label).text
	assert_str(t).is_equal("You can't go that way.")                 # DES R-ENG-016 #1
	assert_bool(t.contains("blocked")).is_false()
	rt.server_error.emit("too_far", "x", "npc")
	t = (w.find_child("Status", true, false) as Label).text
	assert_str(t).is_equal("Move closer first.")                     # DES #10
	assert_bool(t.contains("too_far")).is_false()
	rt.move_reject.emit("not_adjacent", 12, 30)                      # HELD (DR-3 #4): never shown, neutral fallback, code only in the log
	t = (w.find_child("Status", true, false) as Label).text
	assert_str(t).is_equal(FormationScreen.FALLBACK_TEXT)
	assert_bool(t.contains("not_adjacent") or t.contains("one step")).is_false()

func test_an_unavailable_tamer_shows_DES_prompt_with_the_server_time() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	rt.world_state.emit({"regionId": "region_ph_01", "x": 12, "y": 30, "serverTimeMs": 1_000_000, "npcs": [
		{"id": "npc_ph_01", "x": 14, "y": 30, "facing": "west", "available": false, "reason": "cooldown", "retryAtMs": 1_000_000 + 125 * 60000},
		{"id": "npc_ph_02", "x": 13, "y": 29, "facing": "west", "available": false, "reason": "locked"},
		{"id": "npc_ph_03", "x": 11, "y": 29, "facing": "west", "available": false, "reason": "cooldown"}], "pois": [
		{"id": "poi_ph_01", "x": 13, "y": 31, "available": false, "reason": "used"}]})
	await _settle()
	assert_bool((w.find_child("Npc_npc_ph_01", true, false) as Button).text.ends_with("This Tamer will battle you again in 2 h 5 min.")).is_true()
	assert_bool((w.find_child("Npc_npc_ph_02", true, false) as Button).text.ends_with("This Tamer isn't ready to battle you yet.")).is_true()
	assert_bool((w.find_child("Npc_npc_ph_03", true, false) as Button).text.ends_with("This Tamer will battle you again later.")).is_true()
	assert_bool((w.find_child("Poi_poi_ph_01", true, false) as Button).text.ends_with("There is nothing to find here right now.")).is_true()

# --- held input (D-ENG-072): holding a direction walks continuously, one request per step gap, never faster than the server allows ---------------------------

func _key(code: Key, down: bool) -> void:
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.physical_keycode = code
	ev.pressed = down
	Input.parse_input_event(ev)
	Input.flush_buffered_events()

func _steps(rt: FakeRt) -> Array:
	return rt.sent.filter(func(m: Array) -> bool: return m[0] == "move_step")

func test_a_held_key_keeps_stepping_and_stops_on_release() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	var rt: FakeRt = a[1]
	_key(KEY_RIGHT, true)
	await _settle()
	assert_int(_steps(rt).size()).is_equal(1)                                   # the press itself steps at once
	assert_that(_steps(rt)[0]).is_equal(["move_step", 13, 30])
	await _settle()
	assert_int(_steps(rt).size()).is_equal(1)                                   # nothing more until the server answers
	rt.move_ok.emit(13, 30)
	await get_tree().create_timer(0.1).timeout
	assert_int(_steps(rt).size()).is_equal(1)                                   # and not before the step gap (the server allows 4 steps a second)
	await get_tree().create_timer(0.3).timeout
	assert_int(_steps(rt).size()).is_equal(2)                                   # still held: the next step left by itself
	assert_that(_steps(rt)[1]).is_equal(["move_step", 14, 30])
	_key(KEY_RIGHT, false)
	rt.move_ok.emit(14, 30)
	await get_tree().create_timer(0.4).timeout
	assert_int(_steps(rt).size()).is_equal(2)                                   # released: no more steps
	assert_str(w.held_dir()).is_equal("")

func test_the_last_pressed_direction_wins_and_the_one_underneath_resumes() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	_key(KEY_RIGHT, true)
	_key(KEY_UP, true)
	await _settle()
	assert_str(w.held_dir()).is_equal("up")
	_key(KEY_UP, false)
	assert_str(w.held_dir()).is_equal("right")
	_key(KEY_RIGHT, false)
	assert_str(w.held_dir()).is_equal("")

func test_a_tap_moves_one_tile() -> void:
	var a := _world()
	var rt: FakeRt = a[1]
	_key(KEY_LEFT, true)
	_key(KEY_LEFT, false)
	await _settle()
	rt.move_ok.emit(11, 30)
	await get_tree().create_timer(0.4).timeout
	assert_int(_steps(rt).size()).is_equal(1)

func test_the_notice_is_shown_over_the_world_and_closes_with_ok() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	w.show_notice("Your starter Beast is ready. Starter kit: 3 Essence Capsules and 1 Healing Potion.")
	await _settle()
	assert_str((w.find_child("NoticeText", true, false) as Label).text).contains("3 Essence Capsules")
	(w.find_child("NoticeOk", true, false) as Button).pressed.emit()
	await _settle()
	assert_object(w.find_child("Notice", true, false)).is_null()

func test_the_starter_notice_sits_at_the_bottom_centre_clear_of_the_tamer_and_the_painted_sign() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	w.show_notice("Your starter Beast is ready. Starter kit: 5 Essence Capsules and 1 Healing Potion.")
	await _settle()
	var panel := w.find_child("Notice", true, false) as PanelContainer
	assert_float(panel.anchor_top).is_equal(1.0)                              # anchored to the bottom edge, not the top where the Tamer Center sign is drawn
	assert_float(panel.anchor_left).is_equal(0.5)                             # centred horizontally, away from the right-hand buttons and the left-hand status line
	assert_float(panel.offset_bottom).is_less(0.0)                            # lifted off the very bottom, above the status line

func test_the_placeholder_tag_is_hidden_for_players() -> void:
	var a := _world()
	var w: WorldScene = a[0]
	await _settle()
	assert_bool((w.find_child("PlaceholderTag", true, false) as Label).visible).is_false()
