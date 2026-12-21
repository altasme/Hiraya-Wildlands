# ENG-011a: RealtimeClient against a fake socket (no network).
extends GdUnitTestSuite

class FakeSocket extends RefCounted:
	var ready_state := WebSocketPeer.STATE_CONNECTING
	var sent: Array = []
	var inbox: Array = []
	var close_code := 0
	var close_reason := ""
	var url := ""
	func connect_to_url(u: String) -> int:
		url = u
		return OK
	func poll() -> void:
		pass
	func get_ready_state() -> int:
		return ready_state
	func get_available_packet_count() -> int:
		return inbox.size()
	func get_packet() -> PackedByteArray:
		return inbox.pop_front().to_utf8_buffer()
	func send_text(t: String) -> int:
		sent.append(JSON.parse_string(t))
		return OK
	func close(code := 1000, reason := "") -> void:
		close_code = code
		close_reason = reason
		ready_state = WebSocketPeer.STATE_CLOSED
	func get_close_code() -> int:
		return close_code
	func get_close_reason() -> String:
		return close_reason

var sockets: Array = []

func before_test() -> void:
	sockets = []

func _make_socket() -> Object:
	var s := FakeSocket.new()
	sockets.append(s)
	return s

func _client() -> RealtimeClient:
	var c := RealtimeClient.new()
	c.url = "ws://test/ws"
	c.token_provider = func() -> String: return "TOKEN"
	c.socket_factory = _make_socket
	auto_free(c)
	return c

func test_opens_then_sends_auth_with_the_token_and_becomes_ready() -> void:
	var c := _client()
	c.open()
	assert_int(c.state).is_equal(RealtimeClient.State.CONNECTING)
	assert_str(sockets[0].url).is_equal("ws://test/ws")
	sockets[0].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	assert_int(c.state).is_equal(RealtimeClient.State.AUTHENTICATING)
	assert_dict(sockets[0].sent[0]).is_equal({"type": "auth", "token": "TOKEN"})
	var got := [false]
	c.authenticated.connect(func() -> void: got[0] = true)
	sockets[0].inbox.append('{"type":"auth_ok","accountId":"a"}')
	c._process(0.0)
	assert_bool(c.is_ready()).is_true()
	assert_bool(got[0]).is_true()

func test_sends_resume_and_commands_in_the_protocol_shape() -> void:
	var c := _client()
	c.open()
	sockets[0].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	c.resume("r1")
	c.send_command("B1", {"type": "defend", "uid": "p0", "seq": 4}, "r2")
	assert_dict(sockets[0].sent[1]).is_equal({"type": "battle_resume", "ref": "r1"})
	var m: Dictionary = sockets[0].sent[2]          # JSON numbers come back as floats, so compare the fields one by one
	assert_str(m.type).is_equal("battle_command")
	assert_str(m.battleId).is_equal("B1")
	assert_str(m.ref).is_equal("r2")
	assert_str(m.command.type).is_equal("defend")
	assert_int(int(m.command.seq)).is_equal(4)

func test_dispatches_server_messages_to_signals() -> void:
	var c := _client()
	var seen := {"state": null, "none": false, "events": null, "err": null}
	c.battle_state.connect(func(v: Dictionary) -> void: seen.state = v)
	c.battle_none.connect(func() -> void: seen.none = true)
	c.battle_events.connect(func(id: String, ev: Array, v: Dictionary) -> void: seen.events = [id, ev.size(), int(v.seq)])
	c.server_error.connect(func(code: String, _m: String, ref: String) -> void: seen.err = [code, ref])
	c.handle_text('{"type":"battle_none","ref":"1"}')
	c.handle_text('{"type":"battle_state","ref":"2","view":{"seq":3}}')
	c.handle_text('{"type":"battle_events","battleId":"B","events":[{"type":"defend","uid":"p0"}],"view":{"seq":5}}')
	c.handle_text('{"type":"error","ref":"9","code":"stale_command","message":"x"}')
	c.handle_text("not json")
	c.handle_text('{"no_type":1}')
	assert_bool(seen.none).is_true()
	assert_int(int(seen.state.seq)).is_equal(3)
	assert_array(seen.events).is_equal(["B", 1, 5])
	assert_array(seen.err).is_equal(["stale_command", "9"])

func test_reconnects_after_a_drop_with_backoff_then_reports_reconnected() -> void:
	var c := _client()
	c.open()
	sockets[0].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	sockets[0].inbox.append('{"type":"auth_ok"}')
	c._process(0.0)
	var closed_codes: Array = []
	var re := [0]
	c.closed.connect(func(code: int, _r: String) -> void: closed_codes.append(code))
	c.reconnected.connect(func() -> void: re[0] += 1)
	sockets[0].ready_state = WebSocketPeer.STATE_CLOSED
	sockets[0].close_code = 1006
	c._process(0.0)
	assert_array(closed_codes).is_equal([1006])
	assert_int(c.state).is_equal(RealtimeClient.State.DISCONNECTED)
	assert_int(sockets.size()).is_equal(1)
	c._process(0.5)                               # first delay is 1 s: not yet
	assert_int(sockets.size()).is_equal(1)
	c._process(0.6)
	assert_int(sockets.size()).is_equal(2)
	sockets[1].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	sockets[1].inbox.append('{"type":"auth_ok"}')
	c._process(0.0)
	assert_int(re[0]).is_equal(1)
	assert_bool(c.is_ready()).is_true()

func test_backoff_grows_and_resets_after_a_good_connection() -> void:
	var c := _client()
	c.open()
	for i in 3:
		sockets[-1].ready_state = WebSocketPeer.STATE_CLOSED
		sockets[-1].close_code = 1006
		c._process(0.0)
		c._process(20.0)                          # longer than any delay
	assert_int(sockets.size()).is_equal(4)
	assert_float(c._wait).is_equal(0.0)
	sockets[-1].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	sockets[-1].inbox.append('{"type":"auth_ok"}')
	c._process(0.0)
	assert_int(c._attempt).is_equal(0)

func test_does_not_reconnect_when_replaced_unauthorized_or_closed_on_purpose() -> void:
	for code in [4001, 4003]:
		sockets = []
		var c := _client()
		c.open()
		sockets[0].ready_state = WebSocketPeer.STATE_CLOSED
		sockets[0].close_code = code
		c._process(0.0)
		c._process(30.0)
		assert_int(sockets.size()).is_equal(1)
	sockets = []
	var d := _client()
	d.open()
	sockets[0].ready_state = WebSocketPeer.STATE_OPEN
	d._process(0.0)
	d.close_now()
	d._process(0.0)
	d._process(30.0)
	assert_int(sockets.size()).is_equal(1)

func test_make_command_builds_each_kind_and_demands_a_choice_when_needed() -> void:
	assert_dict(RealtimeClient.make_command({"type": "defend"}, "p0", 3)).is_equal({"type": "defend", "uid": "p0", "seq": 3})
	assert_dict(RealtimeClient.make_command({"type": "basic_attack", "targets": "auto"}, "p0", 3)).is_equal({"type": "basic_attack", "uid": "p0", "seq": 3})
	assert_dict(RealtimeClient.make_command({"type": "basic_attack", "targets": ["e0", "e1"]}, "p0", 3)).is_empty()
	assert_dict(RealtimeClient.make_command({"type": "card", "cardId": "card_x", "targets": ["e1"]}, "p0", 3, "e1")).is_equal({"type": "card", "uid": "p0", "seq": 3, "cardId": "card_x", "target": "e1"})
	assert_dict(RealtimeClient.make_command({"type": "card", "cardId": "card_x", "targets": "auto"}, "p0", 3)).is_equal({"type": "card", "uid": "p0", "seq": 3, "cardId": "card_x"})
	assert_dict(RealtimeClient.make_command({"type": "switch", "reserve": ["p2"]}, "p0", 3, "p2")).is_equal({"type": "switch", "uid": "p0", "seq": 3, "reserveUid": "p2"})
	assert_dict(RealtimeClient.make_command({"type": "reposition", "toRows": ["mid"]}, "p0", 3, "mid")).is_equal({"type": "reposition", "uid": "p0", "seq": 3, "toRow": "mid"})
	assert_dict(RealtimeClient.make_command({"type": "capsule", "targets": ["e0"]}, "p0", 3, "e0")).is_equal({"type": "capsule", "uid": "p0", "seq": 3, "target": "e0"})
	assert_dict(RealtimeClient.make_command({"type": "flee"}, "p0", 3)).is_equal({"type": "flee", "uid": "p0", "seq": 3})
	assert_dict(RealtimeClient.make_command({"type": "switch", "reserve": ["p2"]}, "p0", 3)).is_empty()

# ---- retry contract (D-ENG-041, KI-ENG-045) and the pre-battle messages (KI-ENG-041/044) ------------------------------------

func _ready_client() -> RealtimeClient:
	var c := _client()
	c.open()
	sockets[0].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	sockets[0].inbox.append('{"type":"auth_ok"}')
	c._process(0.0)
	return c

func test_retry_resends_the_exact_command_with_the_same_seq_after_a_reconnect() -> void:
	var c := _ready_client()
	var cmd := {"type": "basic_attack", "uid": "p0", "seq": 7, "target": "e0"}
	c.send_command("b1", cmd, "cmd")
	assert_bool(c.has_in_flight()).is_true()
	var first: Dictionary = sockets[0].sent[-1]
	# the connection drops before the reply arrives
	sockets[0].ready_state = WebSocketPeer.STATE_CLOSED
	sockets[0].close_code = 1006
	c._process(0.0)
	c._process(1.5)
	sockets[1].ready_state = WebSocketPeer.STATE_OPEN
	c._process(0.0)
	sockets[1].inbox.append('{"type":"auth_ok"}')
	c._process(0.0)
	var retried: Dictionary = sockets[1].sent[-1]
	assert_dict(retried).is_equal(first)                       # same battleId, same payload, same seq, same ref
	assert_int(int(retried.command.seq)).is_equal(7)
	assert_bool(c.has_in_flight()).is_true()                   # still unanswered

func test_the_reply_clears_the_in_flight_command_and_nothing_is_retried() -> void:
	var c := _ready_client()
	c.send_command("b1", {"type": "defend", "uid": "p0", "seq": 3}, "cmd")
	c.handle_text('{"type":"battle_events","battleId":"b1","events":[],"view":{"id":"b1"}}')
	assert_bool(c.has_in_flight()).is_false()
	assert_bool(c.retry_in_flight()).is_false()
	var n: int = sockets[0].sent.size()
	c.retry_in_flight()
	assert_int(sockets[0].sent.size()).is_equal(n)

func test_a_refused_command_is_not_retried_and_the_payload_is_a_copy() -> void:
	var c := _ready_client()
	var cmd := {"type": "defend", "uid": "p0", "seq": 3}
	c.send_command("b1", cmd, "cmd")
	cmd["seq"] = 99                                            # changing the caller's dictionary must not change what is retried
	assert_int(int(c._in_flight.command.seq)).is_equal(3)
	c.handle_text('{"type":"error","ref":"cmd","code":"stale_command","message":"x"}')
	assert_bool(c.has_in_flight()).is_false()

func test_open_confirm_cancel_messages_and_replies() -> void:
	var c := _ready_client()
	var got: Array = []
	c.battle_opened.connect(func(v: Dictionary) -> void: got.append(["opened", v.id]))
	c.battle_cancelled.connect(func(id: String, persisted: bool) -> void: got.append(["cancelled", id, persisted]))
	c.open_battle("b1", "open")
	assert_dict(sockets[0].sent[-1]).is_equal({"type": "battle_open", "battleId": "b1", "ref": "open"})
	c.confirm_battle("b1", {}, "confirm")
	assert_dict(sockets[0].sent[-1]).is_equal({"type": "battle_confirm", "battleId": "b1", "ref": "confirm"})
	c.confirm_battle("b1", {"front": "x", "mid": "y"}, "confirm")
	assert_dict(sockets[0].sent[-1].formation).is_equal({"front": "x", "mid": "y"})
	c.cancel_battle("b1", "cancel")
	assert_dict(sockets[0].sent[-1]).is_equal({"type": "battle_cancel", "battleId": "b1", "ref": "cancel"})
	c.handle_text('{"type":"battle_opened","ref":"open","battleId":"b1","view":{"id":"b1"}}')
	c.handle_text('{"type":"battle_cancelled","ref":"cancel","battleId":"b1","persisted":true}')
	assert_array(got).is_equal([["opened", "b1"], ["cancelled", "b1", true]])
