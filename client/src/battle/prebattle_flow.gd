# ENG-020 (KI-ENG-041/044). Drives the approved pre-battle flow between the server and the screens (formation_setup.md §2, §9):
#   server sends an encounter in `setup` -> confirmation view (open it first if `phase` is `pending`) -> Fight = battle_confirm (the server
#   validates, locks and starts the battle) | Not now = battle_cancel (a wild encounter returns to Pending, the same encounter; nothing is rerolled).
# After the battle starts the flow stops and hands the first events to the battle screen through `battle_started`.
class_name PreBattleFlow
extends Node

signal battle_started(battle_id: String, events: Array, view: Dictionary)   # the server accepted Confirm and locked the formation
signal left(persisted: bool)                                                # the player cancelled; `persisted` = the wild encounter is still waiting
var kind_last := ""                                 # "wild" | "npc" | "poi" of the latest encounter view (DES gives a wild-specific "has ended" line)
signal failed(code: String)                                                 # e.g. encounter_expired: the encounter is over

var rt: RealtimeClient
var api: Node                      # ApiClient: the party's Beasts (names, levels, HP) for the confirmation view
var host: Control                  # where the screen is added
var screen: FormationScreen
var battle_id := ""
var battle_id_last := ""          # the encounter of the last confirmation view (so the world can say which one is waiting)
var _busy := false

func start(client: RealtimeClient, api_client: Node, parent: Control) -> void:
	rt = client
	api = api_client
	host = parent
	rt.battle_state.connect(_on_view)
	rt.battle_opened.connect(_on_view)
	rt.encounter_started.connect(func(m: Dictionary) -> void: _on_view(m.view))   # a step, NPC or discovery point started it
	rt.battle_events.connect(_on_events)
	rt.battle_cancelled.connect(_on_cancelled)
	rt.server_error.connect(_on_error)

## A snapshot or an opened confirmation. Only battles in `setup` are ours; a battle that is already active belongs to the battle screen.
func _on_view(view: Dictionary) -> void:
	if str(view.get("status", "")) != "setup" or not view.has("setup"):
		return
	if battle_id == str(view.id) and screen != null:
		return
	battle_id = str(view.id)
	battle_id_last = battle_id
	kind_last = str(view.get("kind", ""))
	if str(view.get("phase", "")) == "pending":
		rt.open_battle(battle_id, "open")        # same encounter every time; idempotent
		return
	var r: Dictionary = await api.formation()
	if not r.ok:
		failed.emit(str(r.code))
		return
	_show(view, r.data.formation.beasts)

func _show(view: Dictionary, party: Array) -> void:
	_close()
	screen = FormationScreen.for_confirmation(view, party)
	screen.fight.connect(_on_fight)
	screen.not_now.connect(_on_not_now)
	host.add_child(screen)

func _on_fight(formation: Dictionary) -> void:
	rt.confirm_battle(battle_id, formation, "confirm")

func _on_not_now() -> void:
	rt.cancel_battle(battle_id, "cancel")

func _on_events(id: String, events: Array, view: Dictionary) -> void:
	if id != battle_id or screen == null:
		return
	_close()
	battle_started.emit(id, events, view)

func _on_cancelled(id: String, persisted: bool) -> void:
	if id != battle_id:
		return
	_close()
	battle_id = ""
	left.emit(persisted)

func _on_error(code: String, _message: String, ref: String) -> void:
	if screen == null or not (ref in ["open", "confirm", "cancel"]):
		return
	if code == "encounter_expired" or code == "not_found":
		_close()
		battle_id = ""
		failed.emit(code)
	else:
		screen.show_error(code)       # formation refused: the saved formation and the encounter are unchanged

func _close() -> void:
	if screen != null:
		screen.queue_free()
		screen = null
