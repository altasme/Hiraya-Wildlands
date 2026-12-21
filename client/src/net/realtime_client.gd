# ENG-011a. WebSocket client for the realtime service (protocol: server/apps/realtime/src/protocol.ts).
# Presentation layer only: it sends commands and hands the server's answers to the screen. It keeps no game state, so a
# dropped connection loses nothing: after a reconnect the owner calls resume() and the server sends the stored snapshot (CR-20).
class_name RealtimeClient
extends Node

signal authenticated
signal reconnected                       # authenticated again after a drop; call resume()
signal closed(code: int, reason: String)
signal battle_state(view: Dictionary)
signal battle_none
signal battle_events(battle_id: String, events: Array, view: Dictionary)
signal server_error(code: String, message: String, ref: String)

enum State { DISCONNECTED, CONNECTING, AUTHENTICATING, READY }

const DEFAULT_URL := "ws://localhost/ws"
const CLOSE_REPLACED := 4001
const CLOSE_UNAUTHORIZED := 4003
const BACKOFF := [1.0, 2.0, 4.0, 8.0, 15.0]

var url: String = DEFAULT_URL
var state: State = State.DISCONNECTED
## () -> String : returns a fresh access token (Session supplies ApiClient.access_token). Replaceable for tests.
var token_provider: Callable = Callable()
## () -> object with the WebSocketPeer methods used below. Replaceable for tests.
var socket_factory: Callable = Callable(self, "_new_peer")
var auto_reconnect := true

var _socket: Object
var _intentional_close := false
var _attempt := 0
var _wait := 0.0
var _reconnect_pending := false      # set while a retry is scheduled or running; cleared by auth_ok

func _init() -> void:
	var env := OS.get_environment("HIRAYA_WS_URL")
	if env == "":
		env = WebConfig.get_value("HIRAYA_WS_URL")
	url = env if env != "" else str(ProjectSettings.get_setting("hiraya/ws_url", DEFAULT_URL))

func _new_peer() -> Object:
	return WebSocketPeer.new()

# --- connection ------------------------------------------------------------

func open() -> void:
	_intentional_close = false
	_connect_now()

func close_now() -> void:
	_intentional_close = true
	if _socket != null:
		_socket.close(1000, "bye")

func is_ready() -> bool:
	return state == State.READY

func _connect_now() -> void:
	_socket = socket_factory.call()
	state = State.CONNECTING
	if _socket.connect_to_url(url) != OK:
		_dropped(1006, "connect failed")

func _process(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		if _wait <= 0.0:
			_wait = 0.0
			_connect_now()
		return
	if _socket == null or state == State.DISCONNECTED:
		return
	_socket.poll()
	match _socket.get_ready_state():
		WebSocketPeer.STATE_OPEN:
			if state == State.CONNECTING:
				state = State.AUTHENTICATING
				_send({"type": "auth", "token": str(token_provider.call()) if token_provider.is_valid() else ""})
			while _socket.get_available_packet_count() > 0:
				handle_text(_socket.get_packet().get_string_from_utf8())
		WebSocketPeer.STATE_CLOSED:
			_dropped(_socket.get_close_code(), _socket.get_close_reason())

func _dropped(code: int, reason: String) -> void:
	state = State.DISCONNECTED
	_socket = null
	closed.emit(code, reason)
	# A replaced or unauthorized connection is final; anything else is retried with a growing delay.
	if _intentional_close or not auto_reconnect or code == CLOSE_REPLACED or code == CLOSE_UNAUTHORIZED:
		return
	_wait = BACKOFF[mini(_attempt, BACKOFF.size() - 1)]
	_attempt += 1
	_reconnect_pending = true

# --- sending ---------------------------------------------------------------

func resume(ref := "") -> void:
	_send(_with_ref({"type": "battle_resume"}, ref))

func send_command(battle_id: String, command: Dictionary, ref := "") -> void:
	_send(_with_ref({"type": "battle_command", "battleId": battle_id, "command": command}, ref))

func _with_ref(m: Dictionary, ref: String) -> Dictionary:
	if ref != "":
		m["ref"] = ref
	return m

func _send(m: Dictionary) -> void:
	if _socket != null and _socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		_socket.send_text(JSON.stringify(m))

## Builds the command for a legal action the server listed. `choice` is the target uid, the reserve uid or the row
## name, whichever the action needs; unused for the others. Returns {} if the action needs a choice and none was given.
static func make_command(action: Dictionary, uid: String, seq: int, choice := "") -> Dictionary:
	var c := {"type": str(action.type), "uid": uid, "seq": seq}
	match action.type:
		"card":
			c["cardId"] = str(action.cardId)
			if action.targets is Array:
				if choice == "":
					return {}
				c["target"] = choice
		"basic_attack":
			if action.targets is Array:
				if choice == "":
					return {}
				c["target"] = choice
		"switch":
			if choice == "":
				return {}
			c["reserveUid"] = choice
		"reposition":
			if choice == "":
				return {}
			c["toRow"] = choice
		"capsule":
			if choice == "":
				return {}
			c["target"] = choice
	return c

# --- receiving -------------------------------------------------------------

## Dispatches one text frame from the server. Public so tests can feed frames without a socket.
func handle_text(text: String) -> void:
	var m: Variant = JSON.parse_string(text)
	if not (m is Dictionary) or not m.has("type"):
		return
	var ref := str(m.get("ref", "")) if m.get("ref") != null else ""
	match m.type:
		"auth_ok":
			state = State.READY
			_attempt = 0
			authenticated.emit()
			if _reconnect_pending:
				_reconnect_pending = false
				reconnected.emit()
		"battle_none":
			battle_none.emit()
		"battle_state":
			battle_state.emit(m.view)
		"battle_events":
			battle_events.emit(str(m.battleId), m.events, m.view)
		"error":
			server_error.emit(str(m.get("code", "")), str(m.get("message", "")), ref)
