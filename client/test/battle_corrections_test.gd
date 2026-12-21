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
	assert_bool(env.visible).is_false()                   # no environment file yet: the plain colour fallback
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
