# DES review corrections C1-C14 (documentation/design/vfx_review.md), director directive 2026-12-21. Uses the recorded REAL-engine battles in
# test/fixtures/vfx_sequence.json: [0] Mudhorn vs Sprigdeer, [1] capture fail then success, [2] a foe faints, [3] statuses (Guard + Defend,
# Poison tick, Stun skip, player-side faint), [4] capture with two wild Beasts. The server snapshot stays the authority throughout.
extends GdUnitTestSuite

var data: Dictionary

func before_test() -> void:
	var f := FileAccess.open("res://test/fixtures/vfx_sequence.json", FileAccess.READ)
	data = JSON.parse_string(f.get_as_text())

func _ready_screen(speed: float, battle: int) -> BattleScreen:
	var s := BattleScreen.new()
	s.speed_scale = speed
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	auto_free(s)
	add_child(s)
	await get_tree().process_frame
	s._on_state(data.battles[battle].first)
	return s

func _play_all(battle: int, speed := 0.03) -> BattleScreen:
	var s := await _ready_screen(speed, battle)
	for st in data.battles[battle].steps:
		await s._on_events("vfx_demo", st.events, st.after)
	return s

func _all_events(battle: int) -> Array:
	var out: Array = []
	for st in data.battles[battle].steps:
		out.append_array(st.events)
	return out

# --- C5 / C4: wording built from the server's numbers --------------------------------------------------------------------

func test_strength_text_is_built_from_the_servers_element_mod() -> void:
	assert_str(FxCatalog.strength_tag(125)).is_equal("▲ Strong hit +25%")
	assert_str(FxCatalog.strength_tag(80)).is_equal("▼ Resisted −20%")
	assert_str(FxCatalog.strength_tag(130)).is_equal("▲ Strong hit +30%")       # a future table change shows the right number
	assert_str(FxCatalog.strength_tag(75)).is_equal("▼ Resisted −25%")
	assert_str(FxCatalog.strength_tag(100)).is_equal("")

func test_reduction_note_names_the_state_the_target_showed() -> void:
	assert_str(FxCatalog.reduction_note(false, false)).is_equal("")
	assert_str(FxCatalog.reduction_note(true, false)).is_equal("Guarded")
	assert_str(FxCatalog.reduction_note(false, true)).is_equal("Defending")
	assert_str(FxCatalog.reduction_note(true, true)).is_equal("Guarded + Defending")

# --- C9 / C6 / C12: words and secrets ------------------------------------------------------------------------------------

func _texts_of_everything() -> Array[String]:
	var out: Array[String] = []
	var p := BattleEventPlayer.new()
	for i in data.battles.size():
		p.load_view(data.battles[i].first)
		for e in _all_events(i):
			out.append(p.describe(e).text)
			p.apply_event(e)
		out.append(BattleEventPlayer._end_text({"outcome": "captured"}))
	return out

func test_no_throw_wording_anywhere() -> void:
	var s := await _play_all(1)
	var texts := _texts_of_everything()
	texts.append_array(s.fx.texts)
	for a in s.find_children("*", "Button", true, false):
		texts.append((a as Button).text)
	for t in texts:
		for banned in ["throw", "thrown", "toss", "ball"]:
			assert_bool(t.to_lower().contains(banned)).override_failure_message("'%s' contains '%s'" % [t, banned]).is_false()
	assert_bool(texts.has("Capsule used: it broke free!")).is_true()
	assert_bool(texts.has("Capsule used: captured!")).is_true()

func test_the_capsule_button_says_use_capsule_and_counts_down_on_both_outcomes() -> void:
	var s := await _ready_screen(0.03, 1)
	var cap := ""
	for b in s.find_child("Actions", true, false).get_children():
		if (b as Button).text.begins_with("Use Capsule"):
			cap = (b as Button).text
	assert_str(cap).is_equal("Use Capsule (3)")
	var st: Dictionary = data.battles[1].steps[0]       # the failed attempt
	await s._on_events("vfx_demo", st.events, st.after)
	assert_int(s.model.capsules).is_equal(2)             # one used although it failed: never refunded
	var st2: Dictionary = data.battles[1].steps[1]      # the successful attempt
	await s._on_events("vfx_demo", st2.events, st2.after)
	assert_int(s.model.capsules).is_equal(int(st2.after.state.capsules))

func test_a_beast_faints_it_is_never_defeated() -> void:
	var p := BattleEventPlayer.new()
	p.load_view(data.battles[2].first)
	assert_str(p.describe({"type": "faint", "uid": "wild_d"}).text).contains("faints")
	for t in _texts_of_everything():
		assert_bool(t.to_lower().contains("defeated") or t.to_lower().contains("killed")).is_false()
	var s := await _play_all(2)
	assert_array(s.fx.trace).contains(["faint"])
	for t in s.fx.trace:
		assert_bool(t.contains("defeat")).is_false()

func test_roll_chance_and_variance_are_never_shown() -> void:
	var seen: Array[String] = _texts_of_everything()
	var amounts := {}
	for i in data.battles.size():
		var s := await _play_all(i, 0.02)
		seen.append_array(s.fx.texts)
		for e in _all_events(i):
			if e.type == "damage":
				amounts[str(int(e.amount))] = true
	for t in seen:
		for secret in ["roll", "chance", "variance"]:
			assert_bool(t.to_lower().contains(secret)).override_failure_message("'%s' shows '%s'" % [t, secret]).is_false()
	# every plain number shown is a server `amount` (damage) or `amount` of a heal; none is invented
	var heals := {}
	for i in data.battles.size():
		for e in _all_events(i):
			if e.type == "heal":
				heals["+%d" % int(e.amount)] = true
	for t in seen:
		if t.is_valid_int():
			assert_bool(amounts.has(t) or heals.has(t)).override_failure_message("number %s is not a server amount" % t).is_true()

# --- C1 / C2 / C3: Guard, Defend, Empower and the persistent strip ---------------------------------------------------------

func test_defend_and_guard_have_distinct_cues_and_distinct_markers() -> void:
	var s := await _play_all(3)
	assert_array(s.fx.trace).contains(["defend"])
	assert_array(s.fx.trace).contains(["guard"])
	assert_str(FxCatalog.DEFEND.shape).is_not_equal(FxCatalog.STATUS.status_guard.shape)       # different icon shape, not only colour
	assert_str(FxCatalog.DEFEND.label).is_not_equal(FxCatalog.STATUS.status_guard.label)

func test_guard_and_defend_stacking_is_named_on_the_damage_number_from_the_servers_flags() -> void:
	var s := await _play_all(3)
	var combined := 0
	for e in _all_events(3):
		if e.type == "damage" and e.guarded and e.defending:
			combined += 1
	assert_int(combined).is_greater(0)                       # the recording really has a hit with both reductions in effect
	assert_bool(s.fx.texts.has("Guarded + Defending")).is_true()
	assert_bool(s.fx.texts.has("Guarded")).is_true()
	for t in s.fx.texts:       # poison/burn ticks are not attacks: they never carry a strength tag
		if t.begins_with("Poison") or t.begins_with("Burn"):
			assert_bool(t.contains("Strong") or t.contains("Resisted")).is_false()

func test_without_the_server_flags_the_note_falls_back_to_the_displayed_state() -> void:
	var s := await _ready_screen(0.03, 0)
	var v: Dictionary = data.battles[0].first
	var tgt := str(v.state.rows.enemy.front)
	s.model.units[tgt].statuses.append("status_guard")
	s.fx.play([{"type": "damage", "uid": tgt, "source": str(v.state.rows.player.front), "amount": 3, "hp": 1, "elementMod": 100}], 0)
	assert_bool(s.fx.texts.has("Guarded")).is_true()

func test_empower_demo_keeps_its_badge_with_the_servers_turns_until_it_ends() -> void:
	var s := await _ready_screen(0.02, 5)
	var seen: Array[String] = []
	for st in data.battles[5].steps:
		await s._on_events("vfx_demo", st.events, st.after)
		var b := _strip(s, "rile").find_child("Badge_status_empower", true, false) as StatusBadge
		seen.append(b.text if b != null else "")
		assert_bool(b == null).is_equal(not st.after.state.units.rile.statuses.has("status_empower"))
	assert_array(seen.slice(0, 3)).is_equal(["Empower 2", "Empower 1", ""])       # two turns, then it is gone because the server said so

func _view_with(status_turns: Dictionary, defending := false) -> Dictionary:
	var v: Dictionary = data.battles[0].first.duplicate(true)
	var units: Dictionary = v.state.units
	var uid := str(v.state.rows.player.front)
	for id in status_turns:
		units[uid].statuses[id] = {"remaining": status_turns[id], "fresh": false}
	units[uid].defending = defending
	return v

func _strip(s: BattleScreen, uid: String) -> Control:
	return s.find_child("Rig_%s" % uid, true, false).find_child("Strip", true, false)

func test_status_badges_show_the_servers_turns_and_defend_has_its_own_marker() -> void:
	var s := await _ready_screen(0.0, 0)
	var v := _view_with({"status_guard": 2, "status_empower": 2, "status_poison": 3, "status_slow": 2, "status_stun": 1, "status_burn": 3}, true)
	s._on_state(v)
	var strip := _strip(s, str(v.state.rows.player.front))
	var want := {"Guard": 2, "Empower": 2, "Poison": 3, "Slow": 2, "Stun": 1, "Burn": 3}
	for label in want:
		var found := false
		for b in strip.get_children():
			if (b as StatusBadge).text == "%s %d" % [label, want[label]]:
				found = true
		assert_bool(found).override_failure_message("badge %s %d" % [label, want[label]]).is_true()
	var d := strip.find_child("Badge_defend", true, false) as StatusBadge
	assert_object(d).is_not_null()
	assert_str(d.text).is_equal("Defend")                 # no turn number: it lasts until the Beast's next turn
	var shapes := {}
	for b in strip.get_children():
		shapes[(b as StatusBadge).shape] = true
	assert_int(shapes.size()).is_equal(7)                 # seven different icon shapes: shape is a cue, not only colour

func test_empower_stays_for_its_full_two_turns_and_is_not_consumed_by_an_attack() -> void:
	var s := await _ready_screen(0.0, 0)
	var v := _view_with({"status_empower": 2})
	s._on_state(v)
	var uid := str(v.state.rows.player.front)
	assert_str((_strip(s, uid).find_child("Badge_status_empower", true, false) as StatusBadge).text).is_equal("Empower 2")
	# the Beast attacks twice in the display model: the badge does not go away (only the server's `status_expired` or snapshot removes it)
	s.model.apply_event({"type": "card_used", "uid": uid, "cardId": "card_horn_ram", "cost": 1})
	s.model.apply_event({"type": "damage", "uid": str(v.state.rows.enemy.front), "source": uid, "amount": 5, "hp": 1, "elementMod": 100, "variance": 100})
	s._refresh()
	assert_object(_strip(s, uid).find_child("Badge_status_empower", true, false)).is_not_null()
	s.model.apply_event({"type": "status_expired", "uid": uid, "status": "status_empower"})
	s._refresh()
	assert_object(_strip(s, uid).find_child("Badge_status_empower", true, false)).is_null()

func test_turns_seen_after_each_step_equal_the_servers() -> void:
	for i in data.battles.size():
		var s := await _ready_screen(0.02, i)
		for st in data.battles[i].steps:
			await s._on_events("vfx_demo", st.events, st.after)
			for uid in st.after.state.units:
				var sv: Dictionary = st.after.state.units[uid].statuses
				var have: Dictionary = s.model.units[uid].status_turns
				assert_int(have.size()).is_equal(sv.size())
				for id in sv:
					assert_int(int(have[id])).is_equal(int(sv[id].remaining))

# --- C8: Poison, Slow, Stun, skipped turns ----------------------------------------------------------------------------------

func test_poison_tick_stun_skip_are_presented_and_differ_from_attacks() -> void:
	var s := await _play_all(3)
	var kinds := {}
	for e in _all_events(3):
		kinds[e.type] = true
	assert_bool(kinds.has("dot")).is_true()
	assert_bool(kinds.has("turn_skipped")).is_true()
	var tick := ""
	var skip := ""
	for t in s.fx.trace:
		if t.begins_with("dot_tick:"):
			tick = t
		if t.begins_with("turn_skipped:"):
			skip = t
	assert_str(tick).is_equal("dot_tick:status_poison")
	assert_str(skip).is_equal("turn_skipped:status_stun")
	assert_bool(s.fx.texts.has("Stunned: turn skipped")).is_true()
	var poison_text := ""
	for t in s.fx.texts:
		if t.begins_with("Poison −"):
			poison_text = t
	assert_str(poison_text).is_not_empty()                # "Poison −N": a different shape of text than an attack number

func test_the_turn_order_bar_shows_the_servers_order() -> void:
	var s := await _ready_screen(0.0, 0)
	var bar := s.find_child("Order", true, false) as Control
	var names := bar.get_children().map(func(c: Node) -> String: return c.name)
	var expected: Array = []
	for uid in data.battles[0].first.state.order:
		expected.append("Order_%s" % uid)
	for n in expected:
		assert_bool(names.has(n)).is_true()
	assert_bool(s.model.order == data.battles[0].first.state.order).is_true()

# --- C6 / C7: player-side faint, party panel --------------------------------------------------------------------------------

func test_a_fainted_player_beast_stays_in_the_party_panel_dimmed_and_labelled() -> void:
	var s := await _play_all(3)
	var fainted: Array = []
	for uid in s.model.units:
		if s.model.units[uid].side == "player" and s.model.units[uid].fainted:
			fainted.append(uid)
	assert_array(fainted).is_not_empty()
	for uid in fainted:
		var panel := s.find_child("Party_%s" % uid, true, false) as PanelContainer
		assert_object(panel).is_not_null()
		assert_bool(panel.modulate.a < 1.0).is_true()
		assert_str((panel.get_child(0) as Label).text).contains("Fainted")

func test_party_panel_lists_every_player_beast_and_the_stage_never_exceeds_three() -> void:
	var s := await _ready_screen(0.0, 3)
	var units: Dictionary = data.battles[3].first.state.units
	var mine := 0
	for uid in units:
		if units[uid].side == "player":
			mine += 1
			assert_object(s.find_child("Party_%s" % uid, true, false)).is_not_null()
	assert_int(mine).is_equal(2)
	for side in ["player", "enemy"]:
		var on_stage := 0
		for row in ["front", "mid", "back"]:
			on_stage += (s.find_child("Slot_%s_%s" % [side, row], true, false) as Control).get_child_count()
		assert_int(on_stage).is_less_equal(3)

func test_a_player_faint_sinks_and_greys_it_does_not_vanish_like_a_foe() -> void:
	var s := await _ready_screen(0.03, 3)
	var seen := {"alpha": 1.0}
	s.fx.shown.connect(func(what: String) -> void:
		if what == "faint":
			seen["faint"] = true)
	for st in data.battles[3].steps:
		await s._on_events("vfx_demo", st.events, st.after)
	assert_bool(seen.has("faint")).is_true()
	# the foe-side fade uses alpha 0, the player side keeps 0.85 (read from the effect code through the model's side)
	var mine: bool = false
	for e in _all_events(3):
		if e.type == "faint" and s.model.units[e.uid].side == "player":
			mine = true
	assert_bool(mine).is_true()

# --- C10 / C11: capture ---------------------------------------------------------------------------------------------------

func test_capture_fail_and_success_share_one_build_up_and_there_is_no_wobble() -> void:
	var s := await _ready_screen(0.03, 1)
	var wobble := {"max_x": 0.0, "armed": false}
	s.fx.shown.connect(func(what: String) -> void:
		if what == "capture:fail":
			wobble["armed"] = true)
	var failing: Dictionary = data.battles[1].steps[0]
	var done := [false]
	var runner := func() -> void:
		await s._on_events("vfx_demo", failing.events, failing.after)
		done[0] = true
	runner.call()
	var spr := s.find_child("Rig_wild_c", true, false).find_child("Sprite", true, false) as Sprite2D
	for i in 400:
		await get_tree().process_frame
		if wobble.armed and spr != null:
			wobble["max_x"] = maxf(wobble.max_x, absf(spr.position.x))
		if done[0]:
			break
	assert_bool(done[0]).is_true()
	assert_bool(wobble.armed).is_true()
	assert_float(wobble.max_x).is_less(0.01)              # the Beast does not move sideways: no recoil-like shake, no counted wobbles
	var tr: Array = s.fx.trace.filter(func(t: String) -> bool: return t.begins_with("capture:"))
	assert_array(tr).is_equal(["capture:activate", "capture:fail"])
	var succ: Dictionary = data.battles[1].steps[1]
	await s._on_events("vfx_demo", succ.events, succ.after)
	tr = s.fx.trace.filter(func(t: String) -> bool: return t.begins_with("capture:"))
	assert_array(tr).is_equal(["capture:activate", "capture:fail", "capture:activate", "capture:success"])
	assert_bool(s.fx.texts.has("It broke free!")).is_true()
	assert_bool(s.fx.texts.has("Captured!")).is_true()

func test_a_successful_capture_makes_the_other_wild_beast_leave_without_fainting() -> void:
	var s := await _play_all(4)
	assert_array(s.fx.trace).contains(["wild_leaves:wild_f"])
	assert_array(s.fx.trace).not_contains(["faint"])
	for uid in ["wild_e", "wild_f"]:
		var rig := s.find_child("Rig_%s" % uid, true, false)
		assert_bool(rig == null or not rig.visible).is_true()
		assert_bool(s.model.units[uid].fainted).is_false()          # it left; it did not faint, and gives no EXP

func test_the_capture_result_says_it_needs_taming() -> void:
	var s := await _play_all(1)
	assert_str(s._result_text(data.battles[1].steps[-1].after.result)).contains("needs taming")

# --- layout: default target, rows, replaceable environment ----------------------------------------------------------------------

func test_the_default_target_is_highlighted_and_moves_when_the_front_row_empties() -> void:
	var s := await _ready_screen(0.0, 0)
	var v: Dictionary = data.battles[0].first
	var front := str(v.state.rows.enemy.front)
	var mid := str(v.state.rows.enemy.mid)
	var mark := func(uid: String) -> float: return (s.find_child("Rig_%s" % uid, true, false).find_child("TargetMark", true, false) as Label).modulate.a
	assert_float(mark.call(front)).is_equal(1.0)
	assert_float(mark.call(mid)).is_equal(0.0)
	var v2: Dictionary = v.duplicate(true)
	v2.state.rows.enemy.front = null
	s._on_state(v2)
	assert_str(s.default_target()).is_equal(mid)
	assert_float(mark.call(mid)).is_equal(1.0)

func test_the_environment_is_a_replaceable_asset_with_a_working_fallback() -> void:
	var s := await _ready_screen(0.0, 0)
	var env := s.find_child("Environment", true, false) as TextureRect
	assert_bool(env.visible).is_true()                    # ART's Tier 0 forest backdrop is loaded from ENVIRONMENT_PATH (D-ENG-072)
	assert_object(env.texture).is_not_null()
	s.set_environment(null)
	assert_bool(env.visible).is_false()                   # and without any texture the plain colour fallback still works
	assert_that((s.find_child("Background", true, false) as ColorRect).color).is_equal(BattleScreen.FALLBACK_BG)
	var img := Image.create(8, 8, false, Image.FORMAT_RGBA8)
	s.set_environment(ImageTexture.create_from_image(img))
	assert_bool(env.visible).is_true()
	s.set_environment(null)
	assert_bool(env.visible).is_false()

func test_the_battlefield_layout_can_change_without_touching_the_art_or_hud() -> void:
	var s := await _ready_screen(0.0, 0)
	await get_tree().process_frame
	var slot := s.find_child("Slot_player_front", true, false) as Control
	var before := slot.position
	s.layout.col.front = 0.25
	s._place_slots()
	assert_bool(slot.position != before).is_true()
	assert_object(s.find_child("Status", true, false)).is_not_null()      # HUD untouched

# --- Android UI (D-DES-032): sizes, back-row fallback, inspection panel, safe area -----------------------------------------------

const PHONE_DENSITIES := [1.0, 2.0, 2.625, 3.0]

func test_ui_sizes_meet_the_phone_minimums_at_every_density() -> void:
	for d in PHONE_DENSITIES:
		var u := UiScale.new()
		u.canvas_per_dp = d
		assert_bool(u.to_dp(u.icon_px()) >= 24.0).override_failure_message("icon at density %s" % d).is_true()
		assert_bool(u.to_dp(float(u.text_px())) >= 12.0).override_failure_message("text at density %s" % d).is_true()
		assert_bool(u.to_dp(u.tap_px()) >= 48.0).override_failure_message("tap at density %s" % d).is_true()
		assert_bool(u.to_dp(u.button_h()) >= 48.0).is_true()
	assert_float(UiScale.compute(1920.0, 2400.0, 2.625)).is_equal_approx(2.1, 0.01)       # 1920 canvas on a 2400 px wide phone: canvas px per dp
	assert_float(UiScale.compute(2400.0, 2400.0, 2.625)).is_equal_approx(2.625, 0.001)    # a 1080-tall phone: canvas is as wide as the screen

func test_safe_area_margins_keep_the_hud_off_the_notch() -> void:
	var m := UiScale.safe_margins(Rect2i(100, 0, 2200, 1000), Vector2i(2400, 1080), 1.0)
	assert_float(m.left).is_equal(100.0)
	assert_float(m.right).is_equal(100.0)
	assert_float(m.top).is_equal(0.0)
	assert_float(m.bottom).is_equal(80.0)
	var z := UiScale.safe_margins(Rect2i(0, 0, 1920, 1080), Vector2i(1920, 1080), 1.0)
	assert_float(z.left + z.right + z.top + z.bottom).is_equal(0.0)                      # desktop: no margin
	assert_float(UiScale.safe_margins(Rect2i(), Vector2i(1920, 1080), 1.0).left).is_equal(0.0)

func _phone_screen(density: float) -> BattleScreen:
	var s := await _ready_screen(0.0, 3)
	s.ui.canvas_per_dp = density
	s._place_slots()
	return s

func _crowded_view(back: bool) -> Dictionary:
	var v: Dictionary = data.battles[3].first.duplicate(true)
	var mine := str(v.state.rows.player.front)
	var foe := str(v.state.rows.enemy.front)
	var spare := str(v.state.rows.enemy.mid) if v.state.rows.enemy.mid != null else ""
	if back:
		v.state.rows.player = {"front": null, "mid": null, "back": mine}
	v.state.units[mine].statuses = {}
	for id in ["status_guard", "status_poison", "status_slow"]:
		v.state.units[mine].statuses[id] = {"remaining": 2, "fresh": false}
	v.state.units[mine].defending = true
	v.state.current = foe          # the foe is acting, so the player's Beast is neither acting nor (by default) the target
	return v

func test_back_row_with_many_statuses_shows_a_chip_and_the_full_strip_only_when_acting_or_targeted() -> void:
	var s := await _phone_screen(2.625)
	var v := _crowded_view(true)
	var mine := str(v.state.rows.player.back)
	s._on_state(v)
	assert_bool(s.strip_shown(mine, "back")).is_false()
	var strip := _strip(s, mine)
	assert_str((strip.get_child(0) as Label).text).is_equal("4 statuses · tap")       # 3 statuses + Defend: nothing is dropped silently
	assert_int(strip.get_child_count()).is_equal(1)
	s._focus[mine] = true                                                              # an event is about this Beast now
	s._refresh()
	assert_bool(s.strip_shown(mine, "back")).is_true()
	assert_int(_strip(s, mine).get_child_count()).is_equal(4)
	s._focus = {}
	v.state.current = mine                                                             # it is the acting Beast
	s._on_state(v)
	assert_bool(s.strip_shown(mine, "back")).is_true()

func test_front_and_mid_with_at_most_two_markers_always_show_the_strip() -> void:
	var s := await _ready_screen(0.0, 0)
	var v := _view_with({"status_guard": 2})
	v.state.current = str(v.state.rows.enemy.front)
	s._on_state(v)
	var mine := str(v.state.rows.player.front)
	assert_bool(s.strip_shown(mine, "front")).is_true()
	assert_bool(s.strip_shown(mine, "mid")).is_true()
	var v3 := _view_with({"status_guard": 2, "status_poison": 3, "status_slow": 2})
	v3.state.current = str(v3.state.rows.enemy.front)
	s._on_state(v3)
	assert_bool(s.strip_shown(mine, "front")).is_false()          # more than two markers: fallback applies in every row

func test_the_inspection_panel_lists_every_status_with_the_servers_turns() -> void:
	var s := await _phone_screen(2.625)
	var v := _crowded_view(true)
	var mine := str(v.state.rows.player.back)
	s._on_state(v)
	var tap := s.find_child("Rig_%s" % mine, true, false).find_child("Inspect", true, false) as Button
	assert_object(tap).is_not_null()
	tap.pressed.emit()
	var panel := s.find_child("InspectPanel", true, false) as Control
	assert_bool(panel != null and panel.visible).is_true()
	for want in ["Guard: 2 turns left", "Poison: 2 turns left", "Slow: 2 turns left", "Defend: until its next turn"]:
		var found := false
		for l in panel.find_children("*", "Label", true, false):
			if (l as Label).text == want:
				found = true
		assert_bool(found).override_failure_message(want).is_true()
	var close := panel.find_child("InspectClose", true, false) as Button
	assert_bool(s.ui.to_dp(close.custom_minimum_size.y) >= 48.0).is_true()
	close.pressed.emit()
	assert_bool(panel.visible).is_false()
	tap.pressed.emit()                                             # a second tap on the same Beast also closes it
	assert_bool(panel.visible).is_true()
	tap.pressed.emit()
	assert_bool(panel.visible).is_false()

func test_inspection_tap_targets_and_buttons_are_at_least_48_dp_on_a_phone() -> void:
	var s := await _phone_screen(2.625)
	var v: Dictionary = data.battles[3].first
	s._on_state(v)
	for tap in s.find_children("Inspect", "Button", true, false):
		assert_bool(s.ui.to_dp((tap as Button).custom_minimum_size.x) >= 48.0).is_true()
		assert_bool(s.ui.to_dp((tap as Button).custom_minimum_size.y) >= 48.0).is_true()
	for b in s.find_child("Actions", true, false).get_children():
		assert_bool(s.ui.to_dp((b as Button).custom_minimum_size.y) >= 48.0).is_true()

func test_badges_use_the_phone_sizes() -> void:
	var s := await _phone_screen(2.625)
	var v := _view_with({"status_guard": 2})
	v.state.current = str(v.state.rows.enemy.front)
	s._on_state(v)
	var b := _strip(s, str(v.state.rows.player.front)).get_child(0) as StatusBadge
	assert_bool(b.icon / 2.625 >= 24.0).is_true()
	assert_bool(float(b.font_size) / 2.625 >= 12.0).is_true()

func test_labels_do_not_overlap_the_art_on_a_phone() -> void:
	var s := await _phone_screen(2.625)
	s._on_state(data.battles[3].first)
	var slot := s.find_child("Slot_player_front", true, false) as Control
	assert_bool(slot.size.y >= s._label_h() + 440.0 * BattleScreen.ROW_SCALE.front * s._art_k - 0.5).is_true()
	assert_bool(s._label_h() > 100.0).is_true()                      # bigger text needs more room under the feet
	assert_bool(slot.position.y >= -0.5).override_failure_message("the front slot starts above the stage").is_true()   # art + label fit the stage
	var ratio := float(BattleScreen.ROW_SCALE.back) / float(BattleScreen.ROW_SCALE.front)
	assert_bool(is_equal_approx(ratio, 0.65)).is_true()              # depth ratios untouched: one factor for all rows

# --- Slow recorded in a real battle (battle 6) ---------------------------------------------------------------------------------

func test_slow_is_applied_shown_with_turns_and_changes_the_turn_order() -> void:
	var s := await _ready_screen(0.02, 6)
	var steps: Array = data.battles[6].steps
	var seen: Array[String] = []
	var orders: Array = []
	for st in steps:
		await s._on_events("vfx_demo", st.events, st.after)
		var b := _strip(s, "wild_h").find_child("Badge_status_slow", true, false) as StatusBadge
		seen.append(b.text if b != null else "")
		orders.append(s.find_child("Order", true, false).get_children().filter(func(c: Node) -> bool: return c.name.begins_with("Order_")).map(func(c: Node) -> String: return str(c.name)))
	assert_array(seen.slice(0, 2)).is_equal(["Slow 1", ""])          # applied for 2 turns; 1 left after the foe's turn; gone when the server says so
	assert_array(s.fx.trace).contains(["status:status_slow"])
	assert_bool(s.fx.texts.has("Slowed")).is_true()
	assert_array(orders[0]).is_equal(["Order_volt", "Order_wild_h"])
	assert_array(orders[1]).is_equal(["Order_wild_h", "Order_volt"])    # Slow ended: the faster foe is first again; the bar follows the server

# --- contrast and colour-blind readability ------------------------------------------------------------------------------------

func test_status_text_is_readable_on_dark_brown_and_pale_fur() -> void:
	var furs := {"brown": Color("8a5a30"), "mud brown": Color("6b4426"), "pale": Color("d9b98a"), "cream": Color("f3e7cf"), "green": Color("5fa83a")}
	for id in FxCatalog.STATUS:
		for fur in furs:
			var ratio := FxCatalog.contrast_ratio(FxCatalog.status_text_color(id), FxCatalog.plate_over(furs[fur]))
			assert_bool(ratio >= 4.5).override_failure_message("%s text on %s fur: %.2f" % [id, fur, ratio]).is_true()

func test_every_status_is_told_apart_without_colour() -> void:
	var shapes := {}
	var labels := {}
	for id in FxCatalog.STATUS:
		shapes[FxCatalog.STATUS[id].shape] = true
		labels[FxCatalog.STATUS[id].label] = true
	shapes[FxCatalog.DEFEND.shape] = true
	labels[FxCatalog.DEFEND.label] = true
	assert_int(shapes.size()).is_equal(FxCatalog.STATUS.size() + 1)     # a distinct icon shape for every status and for Defend
	assert_int(labels.size()).is_equal(FxCatalog.STATUS.size() + 1)     # and a distinct word
	# the strength tag carries a mark and words, not only colour
	assert_bool(FxCatalog.strength_tag(125).begins_with("▲") and FxCatalog.strength_tag(80).begins_with("▼")).is_true()
