# ENG-006b. Quick checks that save a round trip. The SERVER is the authority (D-ENG-019): it re-checks everything,
# and its message is what the player sees if these pass but the server disagrees.
class_name AccountHints
extends RefCounted

static func email_problem(email: String) -> String:
	var e := email.strip_edges()
	if e.length() < 3 or not "@" in e or not "." in e.get_slice("@", 1):
		return "Enter a valid email address."
	return ""

static func password_problem(password: String) -> String:
	if password.length() < 8:
		return "Password must be at least 8 characters."
	if password.length() > 128:
		return "Password must be at most 128 characters."
	return ""

static func name_problem(name: String) -> String:
	var n := name.strip_edges()
	if n.length() < 3 or n.length() > 16:
		return "Name must be 3 to 16 characters."
	var rx := RegEx.new()
	rx.compile("^[A-Za-z0-9_]+$")
	if rx.search(n) == null:
		return "Use letters, numbers and underscore only."
	return ""
