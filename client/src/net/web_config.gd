# Web preview only. Reads a setting the hosting page put in `window.HIRAYA_CONFIG` (see web/shell.html: ?api=, ?ws=, ?density=).
# Godot's Web export has no process environment, so this is the one place a browser build learns the server address. On every other
# platform, and on the Web when nothing is set, it returns "" and the callers keep their normal OS-environment / project-setting path.
class_name WebConfig
extends RefCounted

static func get_value(key: String) -> String:
	if not OS.has_feature("web"):
		return ""
	var v: Variant = JavaScriptBridge.eval("(window.HIRAYA_CONFIG && window.HIRAYA_CONFIG['%s']) || ''" % key.replace("'", ""), true)
	return str(v) if v != null else ""
