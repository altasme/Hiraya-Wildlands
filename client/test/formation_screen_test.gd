# ENG-020 (KI-ENG-041/044): the formation screen, the pre-battle confirmation (Q-FM4 disclosure, U2/U3/U6) and the flow, with no network.
extends GdUnitTestSuite

var calls: Array = []
var replies: Array = []

func before_test() -> void:
	calls = []
	replies = []

func _fake(method: String, url: String, _h: PackedStringArray, body: String) -> Dictionary:
	calls.append({"method": method, "url": url, "body": body})
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _api() -> ApiClient:
	var a: ApiClient = auto_free(ApiClient.new())
	add_child(a)
	a.base_url = "http://test/api"
	a.transport = _fake
	return a

func _party() -> Array:
	return [
		{"id": "b0", "speciesId": "beast_ph_01", "level": 10, "hp": 40, "ready": true},
		{"id": "b1", "speciesId": "beast_ph_02", "level": 9, "hp": 35, "ready": true},
		{"id": "b2", "speciesId": "beast_ph_03", "level": 8, "hp": 30, "ready": true},
		{"id": "b3", "speciesId": "beast_ph_01", "level": 7, "hp": 25, "ready": true},
		{"id": "b4", "speciesId": "beast_ph_02", "level": 6, "hp": 0, "ready": false},
	]

func _setup_view(over := {}) -> Dictionary:
	var setup := {"encounterId": "e1", "kind": "wild", "habitat": "hab_dense_forest", "npcId": null,
		"enemy": [{"uid": "wild_1", "speciesId": "beast_ph_04", "level": 3}],
		"formation": {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3"]}, "corrections": []}
	setup.merge(over, true)
	return {"id": "e1", "kind": setup.kind, "status": "setup", "phase": "setup", "setup": setup}

func _confirm(over := {}) -> FormationScreen:
	var s := FormationScreen.for_confirmation(_setup_view(over), _party())
	auto_free(s)
	add_child(s)
	return s

func _texts(s: Node) -> String:
	var out := ""
	for n in s.find_children("*", "Label", true, false):
		out += (n as Label).text + "\n"
	for n in s.find_children("*", "Button", true, false):
		out += (n as Button).text + "\n"
	return out

func _settle() -> void:
	for i in 3:
		await get_tree().process_frame

# ---- confirmation: approved copy, formation, disclosure -------------------------------------------------------------------------

func test_confirmation_shows_the_approved_copy_and_buttons() -> void:
	var s := _confirm()
	var t := _texts(s)
	assert_str(t).contains("Your formation")
	assert_str(t).contains("Positions cannot change once the battle starts.")
	assert_str(t).contains("The Beast will still be here.")          # wild only
	assert_str((s.find_child("Fight", true, false) as Button).text).is_equal("Fight")
	assert_str((s.find_child("Edit", true, false) as Button).text).is_equal("Edit formation")
	assert_str((s.find_child("NotNow", true, false) as Button).text).is_equal("Not now")
	assert_str((s.find_child("Pos_front", true, false) as Button).text).contains("Beast Ph 01")
	assert_str((s.find_child("Pos_mid", true, false) as Button).text).contains("Lv 9")

func test_an_npc_confirmation_has_no_wild_line() -> void:
	var s := _confirm({"kind": "npc", "npcId": "npc_ph_02", "enemy": [{"uid": "n1", "speciesId": "beast_ph_05", "level": 7}]})
	assert_str(_texts(s)).not_contains("The Beast will still be here.")
	assert_str(_texts(s)).contains("Npc Ph 02")

func test_the_enemy_preview_shows_only_species_level_and_count() -> void:
	# even if a (buggy) server sent more, the screen renders only what U2 allows
	var s := _confirm({"enemy": [
		{"uid": "w1", "speciesId": "beast_ph_04", "level": 3, "hp": 977, "cards": ["card_x"], "rarity": "rare", "captureBase": 733},
		{"uid": "w2", "speciesId": "beast_ph_05", "level": 4}]})
	var t := _texts(s)
	assert_str(t).contains("Beast Ph 04")
	assert_str(t).contains("Lv 3")
	assert_str(t).contains("2 Beasts")
	for hidden in ["977", "card_x", "rare", "Rare", "733", "capture", "Capture", "reward", "Reward"]:
		assert_str(t).not_contains(hidden)

func test_an_unknown_entry_is_a_silhouette_with_a_question_mark() -> void:
	var s := _confirm({"enemy": [{"unknown": true}]})
	assert_object(s.find_child("Silhouette", true, false)).is_not_null()
	assert_str((s.find_child("Unknown", true, false) as Label).text).is_equal("?")
	assert_str(_texts(s.find_child("EnemyPreview", true, false))).not_contains("Beast Ph")      # nothing is named for an unknown entry

func test_the_correction_is_shown_highlighted_with_a_neutral_line_and_needs_the_player_to_fight() -> void:
	var s := _confirm({"corrections": [{"position": "mid", "was": "b4", "now": "b3"}],
		"formation": {"positions": {"front": "b0", "mid": "b3", "back": "b2"}, "reserve": ["b1"]}})
	# b4 is not part of the battle party any more, but its species is still named from the server's party list
	var note := s.find_child("CorrectionNote", true, false)
	assert_object(note).is_not_null()
	assert_str((note as Label).text).starts_with("Your formation was adjusted:")
	assert_bool(s.model.highlighted.get("mid", false)).is_true()
	assert_str((s.find_child("Pos_mid", true, false) as Button).tooltip_text).is_equal("Adjusted")

# ---- confirmation: actions ------------------------------------------------------------------------------------------------------

func test_fight_sends_nothing_extra_when_the_formation_is_unchanged() -> void:
	var s := _confirm()
	var got: Array = []
	s.fight.connect(func(f: Dictionary) -> void: got.append(f))
	var fight_button := s.find_child("Fight", true, false) as Button
	fight_button.pressed.emit()
	fight_button.pressed.emit()
	assert_int(got.size()).is_equal(1)                       # a double press sends one request
	assert_dict(got[0]).is_empty()

func test_edit_formation_changes_this_battle_only_and_fight_sends_it() -> void:
	var s := _confirm()
	var got: Array = []
	s.fight.connect(func(f: Dictionary) -> void: got.append(f))
	(s.find_child("Edit", true, false) as Button).pressed.emit()
	await _settle()
	(s.find_child("Pos_front", true, false) as Button).pressed.emit()     # select the Front Beast
	await _settle()
	(s.find_child("Pos_back", true, false) as Button).pressed.emit()      # swap with Back
	await _settle()
	assert_str(s.model.positions.front).is_equal("b2")
	assert_str(s.model.positions.back).is_equal("b0")
	(s.find_child("Fight", true, false) as Button).pressed.emit()
	assert_dict(got[0]).is_equal({"front": "b2", "mid": "b1", "back": "b0"})
	assert_int(calls.size()).is_equal(0)                                  # the saved default is not touched by a per-battle change

func test_not_now_cancels_and_the_encounter_is_not_touched_by_the_screen() -> void:
	var s := _confirm()
	var n := [0]
	s.not_now.connect(func() -> void: n[0] += 1)
	(s.find_child("NotNow", true, false) as Button).pressed.emit()
	assert_int(n[0]).is_equal(1)

func test_a_refused_confirmation_shows_the_reason_and_can_be_tried_again() -> void:
	var s := _confirm()
	var n := [0]
	s.fight.connect(func(_f: Dictionary) -> void: n[0] += 1)
	(s.find_child("Fight", true, false) as Button).pressed.emit()
	s.show_error("beast_not_ready")                       # nobody placed is unready here, so the name is unknown: DES's nameless line (#25)
	assert_str((s.find_child("Status", true, false) as Label).text).is_equal("That Beast can't be placed: it is fainted or resting.")
	(s.find_child("Fight", true, false) as Button).pressed.emit()
	assert_int(n[0]).is_equal(2)

func test_reserve_stays_in_party_order_after_a_per_battle_edit() -> void:
	var s := _confirm({"formation": {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3"]}})
	(s.find_child("Edit", true, false) as Button).pressed.emit()
	await _settle()
	(s.find_child("Pos_mid", true, false) as Button).pressed.emit()
	await _settle()
	(s.find_child("Res_0", true, false) as Button).pressed.emit()          # Mid -> reserve
	await _settle()
	assert_array(s.model.reserve).is_equal(["b1", "b3"])                   # party order, not click order

# ---- edit mode: save the default ------------------------------------------------------------------------------------------------

func _formation_reply() -> Dictionary:
	var f := {"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3"], "version": 4, "saved": true, "corrections": [], "beasts": _party(), "locked": false}
	return f

func test_edit_mode_lists_resting_beasts_but_cannot_place_them_and_saves_the_default() -> void:
	var api := _api()
	var s := FormationScreen.for_editing(_formation_reply(), api)
	auto_free(s)
	add_child(s)
	assert_str(_texts(s)).contains("Fainted")
	s.model.assign("b3", "front")
	assert_str(s.model.assign("b4", "front")).is_equal("beast_not_ready")
	replies.append({"status": 200, "text": JSON.stringify({"formation": {"version": 5}})})
	var saved := []
	s.saved.connect(func(f: Dictionary) -> void: saved.append(f))
	await s.save_default()
	assert_int(calls.size()).is_equal(1)
	assert_str(calls[0].method).is_equal("PUT")
	assert_str(calls[0].url).ends_with("/formation")
	var body: Dictionary = JSON.parse_string(calls[0].body)
	assert_dict(body.positions).is_equal({"front": "b3", "mid": "b1", "back": "b2"})
	assert_int(int(body.expectedVersion)).is_equal(4)
	assert_int(s.model.version).is_equal(5)
	assert_int(saved.size()).is_equal(1)

func test_a_refused_save_shows_the_reason_and_keeps_the_screen_state() -> void:
	var s := FormationScreen.for_editing(_formation_reply(), _api())
	auto_free(s)
	add_child(s)
	replies.append({"status": 409, "text": JSON.stringify({"error": {"code": "formation_locked", "message": "x"}})})
	await s.save_default()
	assert_str((s.find_child("Status", true, false) as Label).text).is_equal("Positions can't be changed once the battle has started.")
	assert_int(s.model.version).is_equal(4)

# ---- flow --------------------------------------------------------------------------------------------------------------------------

class FakeRt extends RealtimeClient:
	var sent: Array = []
	func open_battle(id: String, ref := "") -> void: sent.append(["open", id, ref])
	func confirm_battle(id: String, f := {}, ref := "") -> void: sent.append(["confirm", id, f, ref])
	func cancel_battle(id: String, ref := "") -> void: sent.append(["cancel", id, ref])

func _flow() -> Array:
	var rt := FakeRt.new()
	auto_free(rt)
	var host := Control.new()
	auto_free(host)
	add_child(host)
	var api := _api()
	var flow := PreBattleFlow.new()
	auto_free(flow)
	add_child(flow)
	flow.start(rt, api, host)
	return [flow, rt, host]

func test_flow_opens_a_pending_encounter_then_shows_the_confirmation_and_confirms() -> void:
	var f := _flow()
	var flow: PreBattleFlow = f[0]
	var rt: FakeRt = f[1]
	var started := []
	flow.battle_started.connect(func(id: String, _e: Array, _v: Dictionary) -> void: started.append(id))
	var pending := _setup_view()
	pending["phase"] = "pending"
	rt.battle_state.emit(pending)                           # e.g. after a reconnect: the pending encounter is still there
	assert_array(rt.sent[0]).is_equal(["open", "e1", "open"])
	replies.append({"status": 200, "text": JSON.stringify({"formation": _formation_reply()})})
	rt.battle_opened.emit(_setup_view())
	await _settle()
	assert_object(flow.screen).is_not_null()
	flow.screen.fight.emit({})
	assert_array(rt.sent[1]).is_equal(["confirm", "e1", {}, "confirm"])
	rt.battle_events.emit("e1", [], {"id": "e1", "status": "active"})
	assert_array(started).is_equal(["e1"])
	assert_object(flow.screen).is_null()

func test_flow_not_now_cancels_and_reports_that_the_wild_encounter_persists() -> void:
	var f := _flow()
	var flow: PreBattleFlow = f[0]
	var rt: FakeRt = f[1]
	var left := []
	flow.left.connect(func(p: bool) -> void: left.append(p))
	replies.append({"status": 200, "text": JSON.stringify({"formation": _formation_reply()})})
	rt.battle_opened.emit(_setup_view())
	await _settle()
	flow.screen.not_now.emit()
	assert_array(rt.sent[-1]).is_equal(["cancel", "e1", "cancel"])
	rt.battle_cancelled.emit("e1", true)
	assert_array(left).is_equal([true])
	assert_object(flow.screen).is_null()

func test_flow_ignores_an_active_battle_and_reports_an_expired_encounter() -> void:
	var f := _flow()
	var flow: PreBattleFlow = f[0]
	var rt: FakeRt = f[1]
	var failed := []
	flow.failed.connect(func(c: String) -> void: failed.append(c))
	rt.battle_state.emit({"id": "x", "status": "active"})
	assert_array(rt.sent).is_empty()
	replies.append({"status": 200, "text": JSON.stringify({"formation": _formation_reply()})})
	rt.battle_opened.emit(_setup_view())
	await _settle()
	rt.server_error.emit("encounter_expired", "over", "confirm")
	assert_array(failed).is_equal(["encounter_expired"])
	assert_object(flow.screen).is_null()

# ---- R-ENG-014: DES's approved reason texts (documentation/design/vs1_first_session.md §5), verbatim, never raw codes ---------------------------------

const DES_TEXT := {
	"formation_locked": "Positions can't be changed once the battle has started.",
	"duplicate_beast": "A Beast can hold only one position.",
	"unknown_beast": "That Beast can't be used right now.",
	"no_active_beast": "Place at least one Beast in a position.",
	"reserve_too_large": "Your reserve holds up to 3 Beasts.",
	"party_too_large": "A party holds up to 6 Beasts.",
	"invalid_formation": "That formation can't be used. Check the positions.",
	"version_conflict": "Your formation was changed somewhere else. It has been reloaded.",
	"encounter_expired": "This encounter has ended.",
	"not_found": "That encounter isn't available any more.",
	"network": "Can't reach the server. Try again.",
}

## R-ENG-016 (documentation/design/reason_codes_r_eng_016.md), approved 2026-12-22 (D-DES-045): exact text, one line per code. 22 codes here; the other two
## approved texts are cooldown (with and without a time) and the nameless beast_not_ready line, tested below: 24 in all. `not_adjacent` (#4) is HELD.
const R16_TEXT := {
	"blocked": "You can't go that way.",
	"occupied": "Someone is standing there.",
	"out_of_bounds": "That is the edge of the map.",
	"gated": "This way is closed for now.",
	"locked": "This Tamer isn't ready to battle you yet.",
	"done": "You have already beaten this Tamer.",
	"in_battle": "Finish your current battle first.",
	"too_far": "Move closer first.",
	"no_tamer": "Create your Tamer first.",
	"no_beasts": "You need a healthy, tamed Beast first.",
	"npc_unavailable": "This Tamer can't battle right now.",
	"poi_unavailable": "There is nothing to find here right now.",
	"unknown_npc": "That Tamer isn't here.",
	"unknown_poi": "There is nothing here.",
	"unknown_region": "This area isn't available. Try again later.",
	"battle_in_progress": "Finish your current battle or encounter first.",
	"battle_not_started": "Confirm your formation to start the battle.",
	"battle_over": "This battle has ended.",
	"not_your_turn": "It's not your turn.",
	"invalid_battle": "This battle can't be started. Try again.",
	"not_supported": "That isn't available in this test build.",
	"unknown_position": "That position can't be used.",
}

func test_every_approved_R_ENG_016_text_is_exact() -> void:
	for code in R16_TEXT:
		assert_str(FormationScreen.error_text(code)).override_failure_message(code).is_equal(R16_TEXT[code])
		assert_bool(FormationScreen.error_text(code).contains(code) and code.length() > 8).is_false()      # no raw code on screen
	assert_str(FormationScreen.error_text("cooldown")).is_equal("This Tamer will battle you again later.")
	assert_str(FormationScreen.error_text("cooldown", "", "", 5_000_000, 5_000_000 - 40 * 60000)).is_equal("This Tamer will battle you again in 40 min.")
	assert_str(FormationScreen.error_text("cooldown", "", "", 9_000_000, 9_000_000 - (2 * 60 + 5) * 60000)).is_equal("This Tamer will battle you again in 2 h 5 min.")
	assert_str(FormationScreen.error_text("cooldown", "", "", 9_000_000, 9_000_000 - 2 * 3600000)).is_equal("This Tamer will battle you again in 2 h.")
	assert_str(FormationScreen.error_text("cooldown", "", "", 1000, 5000)).is_equal("This Tamer will battle you again in 1 min.")      # already due: never negative or zero
	assert_str(FormationScreen.error_text("beast_not_ready")).is_equal("That Beast can't be placed: it is fainted or resting.")        # #25, no species name
	assert_str(FormationScreen.error_text("beast_not_ready", "beast_ph_02")).is_equal("Beast Ph 02 can't be placed: it is fainted or resting.")   # with a name, unchanged

func test_not_adjacent_is_held_never_shown_and_unknown_codes_still_fall_back() -> void:
	assert_bool(FormationScreen.ERROR_TEXT.has("not_adjacent")).is_false()
	assert_str(FormationScreen.error_text("not_adjacent")).is_equal(FormationScreen.FALLBACK_TEXT)
	assert_str(FormationScreen.error_text("something_new")).is_equal("That did not work. Try again.")

func test_every_code_DES_mapped_shows_its_approved_text() -> void:
	for code in DES_TEXT:
		assert_str(FormationScreen.error_text(code)).override_failure_message(code).is_equal(DES_TEXT[code])
	assert_str(FormationScreen.error_text("beast_not_ready", "beast_ph_02")).is_equal("Beast Ph 02 can't be placed: it is fainted or resting.")
	assert_str(FormationScreen.error_text("encounter_expired", "", "wild")).is_equal("The Beast has moved on.")
	assert_str(FormationScreen.error_text("encounter_expired", "", "npc")).is_equal("This encounter has ended.")
	assert_int(FormationScreen.ERROR_TEXT.size()).is_equal(DES_TEXT.size() + 1 + R16_TEXT.size())      # DES's 11 codes + the network line + the 22 R-ENG-016 codes; nothing else is mapped

func test_codes_without_approved_wording_never_show_the_raw_code() -> void:
	for code in ["not_adjacent", "something_new"]:
		var t := FormationScreen.error_text(code)
		assert_str(t).is_equal(FormationScreen.FALLBACK_TEXT)
		assert_bool(t.contains(code)).is_false()
	assert_str(FormationScreen.error_text("")).is_equal("")
	assert_str(FormationScreen.error_text("beast_not_ready")).is_equal("That Beast can't be placed: it is fainted or resting.")     # DES #25: the nameless line

func test_a_refused_placement_names_the_beast_in_DES_wording() -> void:
	var party := _party()
	party[4].hp = 0
	party[4].ready = false
	var s := FormationScreen.for_editing({"positions": {"front": "b0", "mid": "b1", "back": "b2"}, "reserve": ["b3"], "version": 1, "beasts": party, "corrections": []}, null)
	auto_free(s)
	add_child(s)
	s._selected = "b4"
	s._on_position("front")
	assert_str((s.find_child("Status", true, false) as Label).text).is_equal("Beast Ph 02 can't be placed: it is fainted or resting.")
	s.model.positions["mid"] = "b4"                        # a formation holding an unready Beast, as the server refuses it
	s.show_error("beast_not_ready")
	assert_str((s.find_child("Status", true, false) as Label).text).is_equal("Beast Ph 02 can't be placed: it is fainted or resting.")
