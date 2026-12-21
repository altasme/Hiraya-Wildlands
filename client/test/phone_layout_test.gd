# ENG-022 (phone layout pass): on a 20:9 phone viewport (1640x720 window = 2460x1080 canvas, `expand` stretch) the screens must fill the viewport,
# keep their controls inside it and keep the inspection panel off the action band. Density 2.44 emulates the phone's canvas-per-dp (EMULATION, not a device).
extends GdUnitTestSuite

const PHONE := Vector2(2460, 1080)

func before_test() -> void:
	OS.set_environment("HIRAYA_UI_DENSITY", "2.44")

func after_test() -> void:
	OS.unset_environment("HIRAYA_UI_DENSITY")

func _host(size: Vector2) -> Control:
	var h := Control.new()
	h.size = size
	h.position = Vector2.ZERO
	auto_free(h)
	add_child(h)
	return h

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

func _inside(c: Control, host: Control) -> bool:
	var r := c.get_global_rect()
	var h := host.get_global_rect()
	return r.position.x >= h.position.x - 1.0 and r.position.y >= h.position.y - 1.0 and r.end.x <= h.end.x + 1.0 and r.end.y <= h.end.y + 1.0

func _party() -> Array:
	return [
		{"id": "b0", "speciesId": "beast_ph_01", "level": 10, "hp": 9999, "ready": true},
		{"id": "b1", "speciesId": "beast_ph_02", "level": 10, "hp": 9999, "ready": true},
		{"id": "b2", "speciesId": "beast_ph_03", "level": 10, "hp": 9999, "ready": true},
		{"id": "b3", "speciesId": "beast_ph_01", "level": 7, "hp": 25, "ready": true},
		{"id": "b4", "speciesId": "beast_ph_02", "level": 6, "hp": 20, "ready": true},
		{"id": "b5", "speciesId": "beast_ph_03", "level": 5, "hp": 15, "ready": true},
	]

func _view() -> Dictionary:
	var setup := {"encounterId": "e1", "kind": "wild", "habitat": "hab_dense_forest", "npcId": null,
		"enemy": [{"uid": "w1", "speciesId": "beast_ph_04", "level": 3}],
		"formation": {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3", "b4", "b5"]}, "corrections": []}
	return {"id": "e1", "kind": "wild", "status": "setup", "phase": "setup", "setup": setup}

func test_confirmation_controls_stay_inside_a_phone_viewport() -> void:
	var host := _host(PHONE)
	var s := FormationScreen.for_confirmation(_view(), _party())
	host.add_child(s)
	await _settle()
	assert_vector(s.size).is_equal(PHONE)
	for n in ["Pos_front", "Pos_mid", "Pos_back", "NotNow", "Edit", "Fight", "EnemyPreview"]:
		var c := s.find_child(n, true, false) as Control
		assert_bool(c != null and _inside(c, host)).override_failure_message("%s is outside the viewport" % n).is_true()
	var fight := s.find_child("Fight", true, false) as Control
	assert_float(fight.size.y).is_greater_equal(48.0 * 2.44 - 1.0)        # tap target >= 48 dp
	var prev := s.find_child("EnemyPreview", true, false) as Control
	var back := s.find_child("Pos_back", true, false) as Control
	assert_float(back.get_global_rect().end.x).is_less_equal(prev.get_global_rect().position.x)   # the Opponent card does not sit on the cells

func test_battle_screen_fills_the_phone_viewport_and_keeps_the_action_band_free() -> void:
	var host := _host(PHONE)
	var f := FileAccess.open("res://test/fixtures/battle_sequence.json", FileAccess.READ)
	var fx: Dictionary = JSON.parse_string(f.get_as_text())
	var s := BattleScreen.new()
	s.speed_scale = 0.0
	host.add_child(s)
	await _settle()
	s._on_state(fx.first)
	await _settle()
	assert_vector(s.size).is_equal(PHONE)                                   # was (0, 0): a script-created Control hosted by another Control
	var hud := s.find_child("Hud", true, false) as Control
	assert_vector(hud.size).is_equal(PHONE)
	for n in ["Actions", "Stage", "Info"]:
		assert_bool(_inside(s.find_child(n, true, false) as Control, host)).override_failure_message("%s outside" % n).is_true()
	var stage := s.find_child("Stage", true, false) as Control
	assert_float(stage.size.y).is_greater(450.0)                           # the compact HUD leaves the battlefield most of the height
	for b in (s.find_child("Actions", true, false) as Control).get_children():
		assert_float((b as Control).size.y).is_greater_equal(48.0 * 2.44 - 1.0)
	# inspection: an overlay at the right that does not overlap the action buttons
	var uid := ""
	for k in s.model.units:
		if s.model.units[k].side == "enemy":
			uid = k
	s._inspect(uid)
	await _settle()
	var panel := s.find_child("InspectPanel", true, false) as Control
	assert_bool(panel.visible and _inside(panel, host)).is_true()
	for b in (s.find_child("Actions", true, false) as Control).get_children():
		assert_bool(panel.get_global_rect().intersects((b as Control).get_global_rect())).override_failure_message("inspection panel covers an action").is_false()

func test_world_scene_fits_and_has_touch_sized_steps() -> void:
	var host := _host(PHONE)
	var w := WorldScene.new()
	host.add_child(w)
	await _settle()
	assert_vector(w.size).is_equal(PHONE)
	assert_int(w.tile).is_greater_equal(40)
	for d in ["up", "down", "left", "right"]:
		var b := w.find_child("Step_" + d, true, false) as Button
		assert_bool(_inside(b, host)).override_failure_message("step %s at %s in %s" % [d, b.get_global_rect(), host.get_global_rect()]).is_true()
		assert_float(b.size.y).is_greater_equal(48.0 * 2.44 - 1.0)
	assert_bool(_inside(w.find_child("Map", true, false) as Control, host)).is_true()

func test_formation_editor_keeps_its_buttons_on_a_short_phone_screen() -> void:
	var host := _host(PHONE)
	var s := FormationScreen.for_editing({"positions": {"front": "b0", "mid": "b1", "back": ""}, "reserve": [], "version": 1, "beasts": _party(), "corrections": []}, null)
	host.add_child(s)
	await _settle()
	for n in ["Close", "Save"]:
		assert_bool(_inside(s.find_child(n, true, false) as Control, host)).override_failure_message("%s pushed off the screen" % n).is_true()
	assert_object(s.find_child("Scroll", true, false)).is_not_null()
