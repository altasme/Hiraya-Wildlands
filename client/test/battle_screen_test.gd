# ENG-011b: BattleScreen driven by a recorded real battle (test/fixtures/battle_sequence.json) through a fake socket.
extends GdUnitTestSuite

const FakeSocketScript := preload("res://test/realtime_client_test.gd")

var fx: Dictionary

func before_test() -> void:
	var f := FileAccess.open("res://test/fixtures/battle_sequence.json", FileAccess.READ)
	fx = JSON.parse_string(f.get_as_text())

func _screen() -> Array:
	var sock := FakeSocketScript.FakeSocket.new()
	var rt := RealtimeClient.new()
	rt.socket_factory = func() -> Object: return sock
	rt.token_provider = func() -> String: return "T"
	auto_free(rt)
	rt.open()
	sock.ready_state = WebSocketPeer.STATE_OPEN
	rt._process(0.0)
	rt.handle_text('{"type":"auth_ok"}')
	var s := BattleScreen.new()
	s.speed_scale = 0.0
	auto_free(s)
	add_child(s)
	s.start(rt)
	return [s, rt, sock]

func _frame(type: String, extra: Dictionary) -> String:
	var m := {"type": type}
	m.merge(extra)
	return JSON.stringify(m)

func _buttons(s: BattleScreen) -> Array:
	return s.get_node("Actions") if false else s.find_child("Actions", true, false).get_children()

func test_asks_the_server_for_the_battle_and_draws_both_sides() -> void:
	var a := _screen()
	var s: BattleScreen = a[0]
	assert_str(a[2].sent[-1].type).is_equal("battle_resume")
	a[1].handle_text(_frame("battle_state", {"view": fx.first}))
	var rigs := 0
	for side in ["player", "enemy"]:
		for row in ["front", "mid", "back"]:
			var slot := s.find_child("Slot_%s_%s" % [side, row], true, false)
			rigs += slot.get_child_count()
	assert_int(rigs).is_equal(4)        # 2 fielded Beasts per side in the recording
	var bars := s.find_children("HpBar", "ProgressBar", true, false)
	assert_int(bars.size()).is_equal(4)

func test_shows_one_button_per_legal_action_and_sends_the_choice() -> void:
	var a := _screen()
	var s: BattleScreen = a[0]
	a[1].handle_text(_frame("battle_state", {"view": fx.first}))
	var legal: Array = fx.first.legal
	var buttons := _buttons(s)
	assert_int(buttons.size()).is_equal(legal.size())
	var defend_index := -1
	for i in legal.size():
		if legal[i].type == "defend":
			defend_index = i
	assert_int(defend_index).is_greater_equal(0)
	(buttons[defend_index] as Button).pressed.emit()
	var sent: Dictionary = a[2].sent[-1]
	assert_str(sent.type).is_equal("battle_command")
	assert_str(sent.command.type).is_equal("defend")
	assert_str(sent.command.uid).is_equal(str(fx.first.state.current))
	assert_int(int(sent.command.seq)).is_equal(int(fx.first.seq))
	assert_int(_buttons(s).size()).is_equal(0)          # buttons disappear while the command is out

func test_a_choice_action_asks_for_a_target_first() -> void:
	var a := _screen()
	var s: BattleScreen = a[0]
	var view: Dictionary = fx.first.duplicate(true)
	view.legal = [{"type": "basic_attack", "targets": ["e0", "e1"]}, {"type": "defend"}]
	a[1].handle_text(_frame("battle_state", {"view": view}))
	var sent_before: int = a[2].sent.size()
	(_buttons(s)[0] as Button).pressed.emit()
	assert_int(a[2].sent.size()).is_equal(sent_before)  # nothing sent yet
	var picks := _buttons(s)
	assert_int(picks.size()).is_equal(3)                # two targets + Back
	(picks[1] as Button).pressed.emit()
	var sent: Dictionary = a[2].sent[-1]
	assert_str(sent.command.target).is_equal("e1")

func test_plays_events_then_shows_the_servers_snapshot() -> void:
	var a := _screen()
	var s: BattleScreen = a[0]
	a[1].handle_text(_frame("battle_state", {"view": fx.first}))
	var step: Dictionary = fx.steps[0]
	a[1].handle_text(_frame("battle_events", {"battleId": "fixture", "events": step.events, "view": step.after}))
	await await_idle_frame()
	assert_bool(s.model.matches(step.after)).is_true()
	assert_int(int(s.model.seq)).is_equal(int(step.after.seq))
	var log := s.find_child("Log", true, false) as Label
	assert_str(log.text).is_not_empty()

func test_a_whole_recorded_battle_ends_with_a_result_and_continue() -> void:
	var a := _screen()
	var s: BattleScreen = a[0]
	a[1].handle_text(_frame("battle_state", {"view": fx.first}))
	for step in fx.steps:
		a[1].handle_text(_frame("battle_events", {"battleId": "fixture", "events": step.events, "view": step.after}))
		await await_idle_frame()
	assert_str(str(s.model.result.outcome)).is_equal("defeat")
	var buttons := _buttons(s)
	assert_int(buttons.size()).is_equal(1)
	assert_str((buttons[0] as Button).text).is_equal("Continue")
	var got := []
	s.finished.connect(func(r: Dictionary) -> void: got.append(r))
	(buttons[0] as Button).pressed.emit()
	assert_str(str(got[0].outcome)).is_equal("defeat")
	assert_str((s.find_child("Status", true, false) as Label).text).is_equal("Defeat...")

func test_a_stale_command_error_asks_for_the_snapshot_again() -> void:
	var a := _screen()
	a[1].handle_text(_frame("battle_state", {"view": fx.first}))
	var before: int = a[2].sent.size()
	a[1].handle_text(_frame("error", {"ref": "cmd", "code": "stale_command", "message": "old"}))
	assert_int(a[2].sent.size()).is_equal(before + 1)
	assert_str(a[2].sent[-1].type).is_equal("battle_resume")

func test_resumes_by_itself_after_a_reconnect() -> void:
	var a := _screen()
	var rt: RealtimeClient = a[1]
	rt._reconnect_pending = true
	var before: int = a[2].sent.size()
	rt.handle_text('{"type":"auth_ok"}')
	assert_int(a[2].sent.size()).is_equal(before + 1)
	assert_str(a[2].sent[-1].type).is_equal("battle_resume")
