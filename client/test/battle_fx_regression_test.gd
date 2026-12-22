# Regression tests for the combat presentation (director review 2026-12-21, item 4): effect timing, event ordering, interrupted
# animations, repeated events, queued batches and final server-state reconciliation. All use the recorded REAL-engine battles in
# test/fixtures/vfx_sequence.json. The server snapshot (`after` view) is the authority in every case.
extends GdUnitTestSuite

var data: Dictionary

func before_test() -> void:
	var f := FileAccess.open("res://test/fixtures/vfx_sequence.json", FileAccess.READ)
	data = JSON.parse_string(f.get_as_text())

func _screen(speed: float) -> BattleScreen:
	var s := BattleScreen.new()
	s.speed_scale = speed
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	auto_free(s)
	add_child(s)
	return s

func _ready_screen(speed: float, battle: int) -> BattleScreen:
	var s := _screen(speed)
	await get_tree().process_frame
	s._on_state(data.battles[battle].first)
	return s

## Everything the server decides must match the snapshot: HP, AP, fainted, statuses, rows, current Beast, round.
func _assert_matches_server(s: BattleScreen, view: Dictionary) -> void:
	assert_bool(s.model.matches(view)).is_true()
	for uid in view.state.units:
		var sv: Dictionary = view.state.units[uid]
		var u: Dictionary = s.model.units[uid]
		assert_int(u.hp).is_equal(int(sv.hp))
		assert_bool(u.fainted).is_equal(bool(sv.fainted))
		var want: Array = sv.statuses.keys()
		want.sort()
		var have: Array = u.statuses.duplicate()
		have.sort()
		assert_array(have).is_equal(want)

func _assert_at_rest(s: BattleScreen) -> void:
	assert_int(s.fx.live_nodes).is_equal(0)
	assert_int(s._fx_layer.get_child_count()).is_equal(0)
	assert_vector(s._shake_root.position).is_equal(Vector2.ZERO)
	for spr in s.find_children("Sprite", "Sprite2D", true, false):
		assert_bool((spr as Sprite2D).position.length() < 0.01).is_true()      # tween float noise only
		assert_bool((spr as Sprite2D).modulate.is_equal_approx(Color.WHITE) or (spr as Sprite2D).modulate.is_equal_approx(Color(0.45, 0.45, 0.5))).is_true()

# --- timing ---------------------------------------------------------------------------------------

func test_effect_durations_follow_the_spec_and_scale_with_speed() -> void:
	# ART spec: physical attack 0.30 out + 0.25 back = 0.55 s; impact hold 0.28 s. Measured at 1/4 speed.
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(1.0, 0)
	s.fx.speed = 0.25
	var ev: Array = b.steps[0].events
	for _i in 8:
		await get_tree().process_frame            # let the frame-time spike of building the screen pass: a tween that starts on a 500 ms frame jumps to its end and measures about 0 (D-ENG-073, KI-ENG-066)
	var t0 := Time.get_ticks_msec()
	await s.fx.play(ev, 0)                      # card_used: Basic Attack
	var attack_ms := Time.get_ticks_msec() - t0
	assert_bool(attack_ms >= 0.55 * 250 * 0.5).is_true()
	assert_bool(attack_ms <= 0.55 * 250 * 2.5 + 350).is_true()
	t0 = Time.get_ticks_msec()
	await s.fx.play(ev, 1)                      # damage
	var hit_ms := Time.get_ticks_msec() - t0
	assert_bool(hit_ms >= 0.28 * 250 * 0.5).is_true()
	assert_bool(hit_ms <= 0.28 * 250 * 2.5 + 350).is_true()
	await get_tree().create_timer(0.5).timeout
	_assert_at_rest(s)

func test_instant_speed_skips_all_drawing_but_keeps_the_trace() -> void:
	var s := await _ready_screen(1.0, 0)
	s.fx.speed = 0.0
	var ev: Array = data.battles[0].steps[0].events
	for i in ev.size():
		await s.fx.play(ev, i)
	assert_int(s.fx.total_spawned).is_equal(0)
	assert_array(s.fx.trace).contains(["physical_attack", "physical_impact"])

# --- event ordering -----------------------------------------------------------------------------

func test_presentation_runs_before_the_display_model_changes() -> void:
	var b: Dictionary = data.battles[2]            # basic attack that makes the foe faint
	var s := await _ready_screen(0.05, 2)
	var seen := {}
	s.fx.shown.connect(func(what: String) -> void:
		if what.begins_with("damage_number") and not seen.has("dmg"):
			seen["dmg"] = int(s.model.units["wild_d"].hp)
		if what == "faint":
			seen["fainted_at_faint"] = bool(s.model.units["wild_d"].fainted)
			seen["still_fielded"] = s.model.rows.enemy.front == "wild_d")
	await s._on_events("vfx_demo", b.steps[0].events, b.steps[0].after)
	assert_int(seen["dmg"]).is_equal(int(b.first.state.units.wild_d.hp))      # old HP while the number flies
	assert_bool(seen["fainted_at_faint"]).is_false()                         # faint animation plays while it is still there
	assert_bool(seen["still_fielded"]).is_true()
	_assert_matches_server(s, b.steps[0].after)

func test_effects_follow_event_order_within_a_card() -> void:
	var s := await _ready_screen(0.05, 0)
	var st: Dictionary = data.battles[0].steps[0]
	await s._on_events("vfx_demo", st.events, st.after)
	var t := s.fx.trace
	assert_int(t.find("physical_attack")).is_less(t.find("physical_impact"))
	assert_int(t.find("physical_impact")).is_less(t.find("hit_flash"))
	assert_int(t.find("hit_flash")).is_less(t.find("damage_number:4:100"))

# --- interrupted animations -----------------------------------------------------------------------

func test_a_snapshot_arriving_mid_animation_stops_it_and_wins() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.6, 0)
	var st: Dictionary = b.steps[0]
	s._on_events("vfx_demo", st.events, st.after)           # not awaited: it is playing now
	await get_tree().create_timer(0.15).timeout
	assert_bool(s._busy).is_true()
	s._on_state(st.after)                                   # e.g. resume after a reconnect
	assert_bool(s._busy).is_false()
	_assert_at_rest(s)
	_assert_matches_server(s, st.after)
	await get_tree().create_timer(1.2).timeout               # the interrupted batch must not touch anything afterwards
	_assert_at_rest(s)
	_assert_matches_server(s, st.after)
	assert_bool(s._playing).is_false()

func test_the_screen_keeps_working_after_an_interruption() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.5, 0)
	s._on_events("vfx_demo", b.steps[0].events, b.steps[0].after)
	await get_tree().create_timer(0.1).timeout
	s._on_state(b.steps[0].after)
	await get_tree().create_timer(0.8).timeout
	await s._on_events("vfx_demo", b.steps[1].events, b.steps[1].after)
	_assert_matches_server(s, b.steps[1].after)
	await get_tree().create_timer(0.3).timeout
	_assert_at_rest(s)

# --- repeated and queued events ------------------------------------------------------------------------

func test_a_repeated_batch_is_ignored() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.05, 0)
	await s._on_events("vfx_demo", b.steps[0].events, b.steps[0].after)
	var once := s.fx.trace.duplicate()
	var log_before := s._log.text
	await s._on_events("vfx_demo", b.steps[0].events, b.steps[0].after)      # the same batch again (resend)
	assert_array(s.fx.trace).is_equal(once)
	assert_str(s._log.text).is_equal(log_before)
	_assert_matches_server(s, b.steps[0].after)

func test_a_stale_older_batch_is_ignored() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.05, 0)
	await s._on_events("vfx_demo", b.steps[1].events, b.steps[1].after)
	var n := s.fx.trace.size()
	await s._on_events("vfx_demo", b.steps[0].events, b.steps[0].after)      # older than what is shown
	assert_int(s.fx.trace.size()).is_equal(n)
	_assert_matches_server(s, b.steps[1].after)

func test_a_duplicate_arriving_while_the_first_still_plays_is_played_once() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.3, 0)
	var st: Dictionary = b.steps[0]
	s._on_events("vfx_demo", st.events, st.after)
	s._on_events("vfx_demo", st.events, st.after)
	await get_tree().create_timer(0.1).timeout
	while s._playing:
		await get_tree().process_frame
	var hits := s.fx.trace.filter(func(x: String) -> bool: return x == "physical_attack")
	assert_int(hits.size()).is_equal(1)
	_assert_matches_server(s, st.after)

func test_batches_arriving_back_to_back_play_in_order() -> void:
	var b: Dictionary = data.battles[0]
	var reference := await _ready_screen(0.05, 0)
	for st in b.steps:
		await reference._on_events("vfx_demo", st.events, st.after)
	var s := await _ready_screen(0.05, 0)
	for st in b.steps:
		s._on_events("vfx_demo", st.events, st.after)            # all at once, none awaited
	while s._playing:
		await get_tree().process_frame
	assert_array(s.fx.trace).is_equal(reference.fx.trace)
	_assert_matches_server(s, b.steps[-1].after)
	await get_tree().create_timer(0.4).timeout
	_assert_at_rest(s)

# --- reconciliation ------------------------------------------------------------------------------------

func test_every_recorded_step_ends_on_the_server_snapshot() -> void:
	for bi in data.battles.size():
		var b: Dictionary = data.battles[bi]
		var s := await _ready_screen(0.03, bi)
		for st in b.steps:
			await s._on_events("vfx_demo", st.events, st.after)
			_assert_matches_server(s, st.after)
		await get_tree().create_timer(0.4).timeout
		_assert_at_rest(s)

func test_the_server_snapshot_wins_when_it_disagrees_with_the_events() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.03, 0)
	var after: Dictionary = b.steps[0].after.duplicate(true)
	after.state.units.mud.hp = int(after.state.units.mud.hp) - 5      # pretend the server says something else
	await s._on_events("vfx_demo", b.steps[0].events, after)
	assert_int(s.model.units["mud"].hp).is_equal(int(after.state.units.mud.hp))

func test_a_resumed_finished_capture_battle_shows_no_caught_beast() -> void:
	var b: Dictionary = data.battles[1]
	var s := await _ready_screen(0.03, 1)
	var last: Dictionary = b.steps[-1].after
	s._on_state(last)
	assert_bool(s.find_child("Rig_wild_c", true, false) == null or not s.find_child("Rig_wild_c", true, false).visible).is_true()

func test_status_changes_shown_equal_the_servers() -> void:
	var b: Dictionary = data.battles[0]
	var s := await _ready_screen(0.03, 0)
	for st in b.steps:
		await s._on_events("vfx_demo", st.events, st.after)
	var strip := s.find_child("Rig_mud", true, false).find_child("Strip", true, false) as Control
	var sv: Dictionary = b.steps[-1].after.state.units.mud.statuses
	assert_int(strip.get_child_count() - (1 if s.model.units["mud"].defending else 0)).is_equal(sv.size())
	for status in sv:
		var badge := strip.find_child("Badge_%s" % status, true, false) as StatusBadge
		assert_object(badge).is_not_null()
		assert_str(badge.text).is_equal("%s %d" % [FxCatalog.status_label(str(status)), int(sv[status].remaining)])      # the server's turns
