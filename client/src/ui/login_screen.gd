# ENG-006b. Login screen.
class_name LoginScreen
extends FormScreen

var email_edit: LineEdit
var password_edit: LineEdit

func _ready() -> void:
	super._ready()
	_title("Hiraya Wildlands")
	email_edit = _field("Email")
	password_edit = _field("Password", true)
	_footer("Sign in", "New here? Create an account")
	password_edit.text_submitted.connect(func(_t: String) -> void: _on_primary())

func _on_primary() -> void:
	if _busy:
		return
	var problem := AccountHints.email_problem(email_edit.text)
	if problem != "":
		show_error(problem)
		return
	if password_edit.text == "":
		show_error("Enter your password.")
		return
	_set_busy(true)
	show_error("")
	var r: Dictionary = await session.api.login(email_edit.text.strip_edges(), password_edit.text)
	_set_busy(false)
	if not r.ok:
		show_error(_friendly(r))
		return
	password_edit.text = ""
	finished.emit(await session.load_profile())

func _on_link() -> void:
	finished.emit("register")

static func _friendly(r: Dictionary) -> String:
	match r.code:
		"invalid_credentials": return "Wrong email or password."
		"account_unavailable": return "This account cannot sign in."
		"rate_limited": return "Too many attempts. Please wait a few minutes."
		"network": return str(r.message)
	return str(r.message)
