extends GdUnitTestSuite

class FakeApi:
	extends RefCounted
	var calls: Array = []
	var fail_register := false
	func register(email: String, password: String, guest := false) -> Dictionary:
		calls.append(["register", email, password, guest])
		return {"ok": not fail_register, "data": {}}
	func create_tamer(n: String, appearance: Dictionary) -> Dictionary:
		calls.append(["tamer", n, appearance])
		return {"ok": true, "data": {}}
	func claim_starter(species: String) -> Dictionary:
		calls.append(["starter", species])
		return {"ok": true, "data": {}}

func test_off_everywhere_but_an_enabled_web_page() -> void:
	assert_bool(GuestEntry.enabled()).is_false()   # native platforms and tests never enter as a guest

func test_creates_account_tamer_and_free_starter_through_normal_endpoints() -> void:
	var api := FakeApi.new()
	assert_str(await GuestEntry.enter(api)).is_equal("ready")
	assert_array(api.calls.map(func(c): return c[0])).is_equal(["register", "tamer", "starter"])
	assert_str(api.calls[0][1]).ends_with("@guest.hiraya.test")
	assert_int(str(api.calls[0][2]).length()).is_equal(32)
	assert_bool(api.calls[0][3]).is_true()          # declares itself a guest, so the server accepts the reserved domain
	assert_str(api.calls[1][1]).starts_with("Demo")
	assert_str(api.calls[2][1]).is_equal("beast_ph_01")

func test_two_guests_are_different_accounts() -> void:
	var a := FakeApi.new()
	var b := FakeApi.new()
	await GuestEntry.enter(a)
	await GuestEntry.enter(b)
	assert_str(a.calls[0][1]).is_not_equal(b.calls[0][1])

func test_a_refused_registration_falls_back_to_the_login_screen() -> void:
	var api := FakeApi.new()
	api.fail_register = true
	assert_str(await GuestEntry.enter(api)).is_equal("login")
	assert_int(api.calls.size()).is_equal(1)
