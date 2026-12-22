# ENG-006b. Entry scene: decides which account screen to show and moves between them.
# The "ready" state is a placeholder until the world scene exists (ENG-010+).
extends Control

var session: Node
var _current: Control
var _without_beast := false          # the player chose to enter the world with no Beast while purchases are off

func _ready() -> void:
	if session == null:
		session = get_node("/root/Session")
	_show_message("Connecting...")
	var first: String = await session.restore()
	if first == "login" and GuestEntry.enabled():
		_show_message("Entering the demo...")
		first = await GuestEntry.enter(session.api)
		if first == "ready":
			first = await session.load_profile()
	_go(first)
	session.signed_out.connect(func() -> void: _go("login" if not GuestEntry.enabled() else "guest"))

func _go(next: String) -> void:
	if _current:
		_current.queue_free()
		_current = null
	match next:
		"login": _current = _screen(LoginScreen.new())
		"register": _current = _screen(RegisterScreen.new())
		"tamer_creation": _current = _screen(TamerCreationScreen.new())
		"guest":
			_without_beast = false
			var again: String = await GuestEntry.enter(session.api)
			_go(await session.load_profile() if again == "ready" else "login")
		"ready": await _enter()
		"ready_without_beast":
			_without_beast = true
			_show_world()
		_: _show_message("Unknown state: " + next)

## A Tamer with no Beast goes to the starter pick first (D-ENG-051); otherwise straight to the world.
func _enter() -> void:
	if not _without_beast and StarterScreen.needed(await session.api.beasts()):
		_current = _screen(StarterScreen.new())
		return
	_show_world()

func _show_world() -> void:
	var w := WorldScene.new()
	w.api = session.api
	add_child(w)
	_current = w

func _screen(s: FormScreen) -> FormScreen:
	s.session = session
	s.finished.connect(_go)
	add_child(s)
	return s

func _show_message(text: String) -> void:
	if _current:
		_current.queue_free()
	var l := Label.new()
	l.text = text
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(l)
	_current = l
