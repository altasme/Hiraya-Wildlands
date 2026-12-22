# VFX prototype: the recorded real-engine battles (test/fixtures/vfx_sequence.json, Mudhorn vs Sprigdeer) are played through the
# real BattleScreen with the approved battler art. Checks that the right effects are chosen from card data and server events, that the
# numbers shown are the server's, and that the screen ends where the server says it does.
extends GdUnitTestSuite

var data: Dictionary

func before_test() -> void:
	var f := FileAccess.open("res://test/fixtures/vfx_sequence.json", FileAccess.READ)
	data = JSON.parse_string(f.get_as_text())

func _screen() -> BattleScreen:
	var s := BattleScreen.new()
	s.speed_scale = 0.02
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	auto_free(s)
	add_child(s)
	return s

func _events(b: Dictionary) -> Array:
	var all: Array = []
	for st in b.steps:
		all.append_array(st.events)
	return all

func _play(b: Dictionary) -> BattleScreen:
	var s := _screen()
	await get_tree().process_frame
	s.fx.shake_enabled = true
	await s.show_recorded(b.first, b.steps)
	await get_tree().create_timer(0.4).timeout
	return s

func test_both_approved_battlers_are_on_screen_instead_of_boxes() -> void:
	var s := _screen()
	await get_tree().process_frame
	s._on_state(data.battles[0].first)
	var sprites := s.find_children("Sprite", "Sprite2D", true, false)
	assert_int(sprites.size()).is_equal(3)               # Mudhorn + two Sprigdeer
	assert_int(s.find_children("Body", "ColorRect", true, false).size()).is_equal(0)
	for sp in sprites:
		assert_object((sp as Sprite2D).texture).is_not_null()
	# the player's Beast faces right, the foes face left (flipped); the server's rows decide who stands where
	var mud := s.find_child("Rig_mud", true, false)
	assert_bool((mud.find_child("Sprite", true, false) as Sprite2D).flip_h).is_false()
	assert_bool((s.find_child("Rig_wild_a", true, false).find_child("Sprite", true, false) as Sprite2D).flip_h).is_true()

func test_a_species_without_art_keeps_a_coloured_box() -> void:        # was beast_ph_06 while only 01 and 02 had art; all eight do now (2026-12-22), so a species with no art file is used
	var s := _screen()
	await get_tree().process_frame
	var first: Dictionary = data.battles[0].first.duplicate(true)
	first.state.units.wild_a.speciesId = "beast_ph_09"
	s._on_state(first)
	assert_int(s.find_children("Body", "ColorRect", true, false).size()).is_equal(1)

func test_the_attack_battle_picks_effects_from_card_data_and_events() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _play(b)
	var t := s.fx.trace
	assert_array(t).contains(["physical_attack", "physical_impact", "hit_flash", "shake:small"])
	assert_array(t).contains(["elemental_attack:elem_flora", "elemental_impact:elem_flora"])     # Leaf Dart (Flora swirl)
	assert_array(t).contains(["shake:large"])                                                   # a 125 hit
	assert_array(t).contains(["ring:ground", "dust"])                                                  # Ground Stomp (Terra, all enemies): ART ground ring
	assert_array(t).contains(["guard"])
	assert_array(t).contains(["heal"])
	assert_bool(t.any(func(x: String) -> bool: return x.begins_with("elemental_impact:elem_terra:area"))).is_true()

func test_damage_numbers_are_exactly_the_servers() -> void:
	for b in data.battles:
		var s := await _play(b)
		var from_events: Array[String] = []
		for e in _events(b):
			if e.type == "damage":
				from_events.append("damage_number:%d:%d" % [int(e.amount), int(e.elementMod)])
		var shown := s.fx.trace.filter(func(x: String) -> bool: return x.begins_with("damage_number:"))
		assert_array(shown).is_equal(from_events)

func test_the_screen_ends_on_the_servers_snapshot_and_effects_are_cleaned_up() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _play(b)
	var last: Dictionary = b.steps[-1].after
	assert_bool(s.model.matches(last)).is_true()
	assert_int(s.fx.live_nodes).is_equal(0)
	assert_int(s._fx_layer.get_child_count()).is_equal(0)
	assert_vector(s._shake_root.position).is_equal(Vector2.ZERO)
	assert_bool(s.fx.peak_nodes > 0).is_true()
	assert_bool(s.fx.peak_nodes <= 30).is_true()          # ART's budget: at most 40 particles per effect, 120 per screen

func test_capture_fail_then_success_and_the_caught_beast_leaves_the_field() -> void:
	var b: Dictionary = data.battles[1]
	var s := await _play(b)
	assert_array(s.fx.trace).contains(["capture:fail", "capture:success"])
	assert_int(s.fx.trace.find("capture:fail")).is_less(s.fx.trace.find("capture:success"))
	assert_bool(s.find_child("Rig_wild_c", true, false).visible).is_false()
	# the screen drew no capture device: only motes and a ring (no node named after a capsule or ball)
	assert_object(s.find_child("*apsule*", true, false)).is_null()

func test_faint_plays_before_the_beast_leaves_the_field() -> void:
	var b: Dictionary = data.battles[2]
	var s := await _play(b)
	assert_array(s.fx.trace).contains(["faint"])
	assert_bool(s.find_child("Rig_wild_d", true, false).visible).is_false()
	assert_bool(s.model.units["wild_d"].fainted).is_true()

func test_screen_shake_can_be_switched_off() -> void:
	var s := _screen()
	await get_tree().process_frame
	s.fx.shake_enabled = false
	s.fx.speed = 0.02
	s.fx._shake({"amp": 9.0, "time": 0.18, "label": "large"})
	await get_tree().create_timer(0.1).timeout
	assert_vector(s._shake_root.position).is_equal(Vector2.ZERO)
