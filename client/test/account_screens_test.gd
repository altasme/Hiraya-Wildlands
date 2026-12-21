# ENG-006b: the three account screens and the Session flow, driven through a fake transport.
extends GdUnitTestSuite

var calls: Array = []
var replies: Array = []

func before_test() -> void:
	calls = []
	replies = []

func _fake(method: String, url: String, _headers: PackedStringArray, body: String) -> Dictionary:
	calls.append({"method": method, "url": url, "body": body})
	return replies.pop_front() if not replies.is_empty() else {"status": 0, "text": ""}

func _session() -> Node:
	var s: Node = auto_free(load("res://src/autoload/session.gd").new())
	s.save_path = "user://test_session_%d.cfg" % Time.get_ticks_usec()
	add_child(s)   # runs _ready, which creates the ApiClient
	s.api.base_url = "http://test/api"
	s.api.transport = _fake
	return s

func _screen(scene: FormScreen, s: Node) -> FormScreen:
	scene.session = s
	auto_free(scene)
	add_child(scene)
	return scene

func _watch(screen: FormScreen) -> Array:
	var got := []
	screen.finished.connect(func(next: String) -> void: got.append(next))
	return got

func _settle() -> void:
	for i in 4:
		await get_tree().process_frame

const TOKENS := '{"accessToken":"A","refreshToken":"R","accessExpiresIn":900,"accountId":"x"}'
const ME_NO_TAMER := '{"account":{"id":"x","email":"a@b.co","verificationStatus":"unverified"},"tamer":null}'

func test_register_checks_input_locally_without_calling_the_server() -> void:
	var s := _session()
	var scr := _screen(RegisterScreen.new(), s) as RegisterScreen
	scr.email_edit.text = "not-an-email"
	scr._on_primary()
	assert_str(scr.error_text()).is_equal("Enter a valid email address.")
	scr.email_edit.text = "a@b.co"
	scr.password_edit.text = "short"
	scr._on_primary()
	assert_str(scr.error_text()).contains("at least 8")
	scr.password_edit.text = "password123"
	scr.confirm_edit.text = "password124"
	scr._on_primary()
	assert_str(scr.error_text()).contains("not the same")
	assert_int(calls.size()).is_equal(0)

func test_register_success_goes_to_tamer_creation() -> void:
	var s := _session()
	var scr := _screen(RegisterScreen.new(), s) as RegisterScreen
	var got := _watch(scr)
	replies = [{"status": 201, "text": TOKENS}, {"status": 200, "text": ME_NO_TAMER}]
	scr.email_edit.text = "a@b.co"
	scr.password_edit.text = "password123"
	scr.confirm_edit.text = "password123"
	scr._on_primary()
	await _settle()
	assert_array(got).is_equal(["tamer_creation"])
	assert_str(calls[0].url).is_equal("http://test/api/auth/register")
	assert_str(scr.password_edit.text).is_equal("")

func test_register_shows_the_server_reason_for_a_taken_email() -> void:
	var s := _session()
	var scr := _screen(RegisterScreen.new(), s) as RegisterScreen
	var got := _watch(scr)
	replies = [{"status": 409, "text": '{"error":{"code":"email_taken","message":"that email is already registered"}}'}]
	scr.email_edit.text = "a@b.co"
	scr.password_edit.text = "password123"
	scr.confirm_edit.text = "password123"
	scr._on_primary()
	await _settle()
	assert_array(got).is_empty()
	assert_str(scr.error_text()).contains("already registered")

func test_login_wrong_password_shows_a_friendly_error_and_stays() -> void:
	var s := _session()
	var scr := _screen(LoginScreen.new(), s) as LoginScreen
	var got := _watch(scr)
	replies = [{"status": 401, "text": '{"error":{"code":"invalid_credentials","message":"wrong email or password"}}'}]
	scr.email_edit.text = "a@b.co"
	scr.password_edit.text = "whatever1"
	scr._on_primary()
	await _settle()
	assert_array(got).is_empty()
	assert_str(scr.error_text()).is_equal("Wrong email or password.")

func test_login_with_existing_tamer_goes_straight_to_ready() -> void:
	var s := _session()
	var scr := _screen(LoginScreen.new(), s) as LoginScreen
	var got := _watch(scr)
	replies = [
		{"status": 200, "text": TOKENS},
		{"status": 200, "text": '{"account":{"id":"x","email":"a@b.co","verificationStatus":"unverified"},"tamer":{"id":"t","name":"Kaya"}}'},
	]
	scr.email_edit.text = "a@b.co"
	scr.password_edit.text = "password123"
	scr._on_primary()
	await _settle()
	assert_array(got).is_equal(["ready"])
	assert_str(str(s.tamer.name)).is_equal("Kaya")

func test_switching_between_login_and_register() -> void:
	var s := _session()
	var login := _screen(LoginScreen.new(), s) as LoginScreen
	var got := _watch(login)
	login._on_link()
	assert_array(got).is_equal(["register"])

func test_tamer_creation_sends_name_and_all_five_appearance_ids() -> void:
	var s := _session()
	s.api.access_token = "A"
	var scr := _screen(TamerCreationScreen.new(), s) as TamerCreationScreen
	var got := _watch(scr)
	replies = [{"status": 201, "text": '{"tamer":{"id":"t","name":"Kaya"}}'}]
	scr.name_edit.text = "Kaya"
	scr.pickers["hair_style"].select(2)
	scr._on_primary()
	await _settle()
	assert_array(got).is_equal(["ready"])
	var sent: Dictionary = JSON.parse_string(calls[0].body)
	assert_str(sent.name).is_equal("Kaya")
	assert_array(sent.appearance.keys()).contains_exactly_in_any_order(["body_type", "skin_tone", "hair_style", "hair_color", "outfit"])
	assert_str(sent.appearance.hair_style).is_equal("hair_ph_03")

func test_tamer_creation_rejects_bad_names_locally_and_shows_server_name_taken() -> void:
	var s := _session()
	var scr := _screen(TamerCreationScreen.new(), s) as TamerCreationScreen
	scr.name_edit.text = "ab"
	scr._on_primary()
	assert_str(scr.error_text()).contains("3 to 16")
	scr.name_edit.text = "bad name"
	scr._on_primary()
	assert_str(scr.error_text()).contains("letters")
	assert_int(calls.size()).is_equal(0)
	replies = [{"status": 409, "text": '{"error":{"code":"name_taken","message":"that name is taken"}}'}]
	scr.name_edit.text = "Kaya"
	scr._on_primary()
	await _settle()
	assert_str(scr.error_text()).contains("taken")

func test_session_restore_uses_the_saved_refresh_token() -> void:
	var s := _session()
	assert_str(await s.restore()).is_equal("login")   # nothing saved yet
	s.api.set_tokens({"accessToken": "A", "refreshToken": "SAVED"})   # persists the refresh token
	var s2 := _session()
	s2.save_path = s.save_path
	replies = [
		{"status": 200, "text": '{"accessToken":"A2","refreshToken":"R2","accessExpiresIn":900}'},
		{"status": 200, "text": ME_NO_TAMER},
	]
	assert_str(await s2.restore()).is_equal("tamer_creation")
	assert_str(calls[0].body).contains("SAVED")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(s.save_path))
