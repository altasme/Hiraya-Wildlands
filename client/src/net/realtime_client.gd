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
signal battle_opened(view: Dictionary)     # the pre-battle confirmation of a pending encounter is open (view.setup holds what may be shown)
signal world_state(snapshot: Dictionary)                      # position, NPCs and discovery points of the region (server values)
signal move_ok(x: int, y: int)
signal move_reject(reason: String, x: int, y: int)
signal encounter_started(message: Dictionary)                 # a step, NPC or discovery point started an encounter; message.view is the setup view
signal battle_cancelled(battle_id: String, persisted: bool)   # persisted = a wild encounter stays and returns to Pending (same encounter, no reroll)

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
## RETRY CONTRACT (D-ENG-041, KI-ENG-045). The last battle command is kept EXACTLY as it was sent (same battleId, same payload, same `seq`)
## until the server answers it (battle_events for that battle, or a fresh battle_state / battle_none). After a reconnect the client
## resends that identical payload once: the server either applies it (it never arrived) or returns the stored events of the original
## application (it arrived, the reply was lost). It never rebuilds the command or takes a new `seq` for a retry. A client that omits `seq`
## gets no replay protection (KI-ENG-045).
var _in_flight: Dictionary = {}      # {battleId, command, ref} or empty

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
	_in_flight = {"battleId": battle_id, "command": command.duplicate(true), "ref": ref}
	_send_in_flight()

## True while a command has been sent and not yet answered.
func has_in_flight() -> bool:
	return not _in_flight.is_empty()

## Resends the unanswered command, byte for byte (same seq). Called automatically after a reconnect; safe to call again.
func retry_in_flight() -> bool:
	if _in_flight.is_empty():
		return false
	_send_in_flight()
	return true

func _send_in_flight() -> void:
	_send(_with_ref({"type": "battle_command", "battleId": _in_flight.battleId, "command": _in_flight.command}, str(_in_flight.ref)))

# --- world (ENG-013b protocol: world_resume, move_step, npc_interact, poi_interact) -----------------------------------

func world_resume(ref := "") -> void:
	_send(_with_ref({"type": "world_resume"}, ref))

## Asks to step to the ADJACENT tile (x, y). The server decides; the answer is move_ok / move_reject / encounter_started.
func move_step(x: int, y: int, ref := "") -> void:
	_send(_with_ref({"type": "move_step", "x": x, "y": y}, ref))

func npc_interact(npc_id: String, ref := "") -> void:
	_send(_with_ref({"type": "npc_interact", "npcId": npc_id}, ref))

func poi_interact(poi_id: String, ref := "") -> void:
	_send(_with_ref({"type": "poi_interact", "poiId": poi_id}, ref))

## Opens the pre-battle confirmation of a pending encounter. Idempotent: the same encounter every time.
func open_battle(battle_id: String, ref := "") -> void:
	_send(_with_ref({"type": "battle_open", "battleId": battle_id}, ref))

## Confirms the formation (server validates, locks and starts the battle in one step). `formation` = {front, mid, back} Beast ids for THIS battle
## only (never saved as the default); leave it empty to use the formation the server proposed. Repeating this never starts a second battle.
func confirm_battle(battle_id: String, formation := {}, ref := "") -> void:
	var m := {"type": "battle_confirm", "battleId": battle_id}
	if not formation.is_empty():
		m["formation"] = formation
	_send(_with_ref(m, ref))

## Cancels before confirmation. A wild encounter stays (Pending); an NPC or discovery point is simply available again.
func cancel_battle(battle_id: String, ref := "") -> void:
	_send(_with_ref({"type": "battle_cancel", "battleId": battle_id}, ref))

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
				retry_in_flight()
		"battle_none":
			_in_flight = {}
			battle_none.emit()
		"battle_state":
			battle_state.emit(m.view)
		"battle_events":
			if not _in_flight.is_empty() and str(m.battleId) == str(_in_flight.battleId):
				_in_flight = {}
			battle_events.emit(str(m.battleId), m.events, m.view)
		"world_state":
			world_state.emit(m)
		"move_ok":
			move_ok.emit(int(m.x), int(m.y))
		"move_reject":
			move_reject.emit(str(m.get("reason", "")), int(m.x), int(m.y))
		"encounter_start":
			encounter_started.emit(m)
		"battle_opened":
			battle_opened.emit(m.view)
		"battle_cancelled":
			battle_cancelled.emit(str(m.battleId), bool(m.get("persisted", false)))
		"error":
			if not _in_flight.is_empty() and ref != "" and ref == str(_in_flight.ref):
				_in_flight = {}              # the server refused it (stale, not your turn, ...): it will not be retried
			server_error.emit(str(m.get("code", "")), str(m.get("message", "")), ref)
