# ENG-006b. Autoload "Session": who is signed in. Holds the ApiClient and the account/Tamer summary the server sent.
# The refresh token is kept in user://session.cfg so the player stays signed in (PROPOSED, D-ENG-019; plain file,
# acceptable for dev, revisit before release).
extends Node

signal signed_out

const SAVE_PATH := "user://session.cfg"

var api: ApiClient
var account: Dictionary = {}
var tamer: Dictionary = {}
var save_path: String = SAVE_PATH

func _ready() -> void:
	if api == null:
		api = ApiClient.new()
		add_child(api)
	api.tokens_changed.connect(_persist)
	api.session_expired.connect(func() -> void:
		account = {}
		tamer = {}
		signed_out.emit())

## Tries to resume a saved session. Returns "login", "tamer_creation" or "ready".
func restore() -> String:
	var cfg := ConfigFile.new()
	if cfg.load(save_path) != OK:
		return "login"
	api.refresh_token = str(cfg.get_value("session", "refresh_token", ""))
	if api.refresh_token == "" or not await api.refresh():
		return "login"
	return await load_profile()

## Fetches /me and says where the flow should go next.
func load_profile() -> String:
	var r := await api.me()
	if not r.ok:
		return "login"
	account = r.data.account
	tamer = r.data.tamer if r.data.tamer is Dictionary else {}
	return "ready" if not tamer.is_empty() else "tamer_creation"

func sign_out() -> void:
	if api.access_token != "":
		await api.logout()
	account = {}
	tamer = {}
	signed_out.emit()

func _persist() -> void:
	var cfg := ConfigFile.new()
	if api.refresh_token == "":
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
		return
	cfg.set_value("session", "refresh_token", api.refresh_token)
	cfg.save(save_path)
