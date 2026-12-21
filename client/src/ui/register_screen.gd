# ENG-006b. Register screen: email + password (twice). Success continues to Tamer creation.
class_name RegisterScreen
extends FormScreen

var email_edit: LineEdit
var password_edit: LineEdit
var confirm_edit: LineEdit

func _ready() -> void:
	super._ready()
	_title("Create account")
	email_edit = _field("Email")
	password_edit = _field("Password (8 or more characters)", true)
	confirm_edit = _field("Repeat password", true)
	_footer("Create account", "I already have an account")
	confirm_edit.text_submitted.connect(func(_t: String) -> void: _on_primary())

func _on_primary() -> void:
	if _busy:
		return
	var problem := AccountHints.email_problem(email_edit.text)
	if problem == "":
		problem = AccountHints.password_problem(password_edit.text)
	if problem == "" and password_edit.text != confirm_edit.text:
		problem = "The two passwords are not the same."
	if problem != "":
		show_error(problem)
		return
	_set_busy(true)
	show_error("")
	var r: Dictionary = await session.api.register(email_edit.text.strip_edges(), password_edit.text)
	_set_busy(false)
	if not r.ok:
		show_error(_friendly(r))
		return
	password_edit.text = ""
	confirm_edit.text = ""
	finished.emit(await session.load_profile())

func _on_link() -> void:
	finished.emit("login")

static func _friendly(r: Dictionary) -> String:
	match r.code:
		"email_taken": return "That email is already registered. Try signing in."
		"rate_limited": return "Too many attempts. Please wait a few minutes."
	return str(r.message)
