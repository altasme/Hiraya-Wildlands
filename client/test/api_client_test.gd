# ENG-006b: ApiClient against a fake transport (no network).
extends GdUnitTestSuite

var calls: Array = []
var script_replies: Array = []   # each entry: {status, text}

func before_test() -> void:
	calls = []
	script_replies = []

func _fake(method: String, url: String, headers: PackedStringArray, body: String) -> Dictionary:
	calls.append({"method": method, "url": url, "headers": headers, "body": body})
	return script_replies.pop_front() if not script_replies.is_empty() else {"status": 0, "text": ""}

func _client() -> ApiClient:
	var c := ApiClient.new()
	c.base_url = "http://test/api"
	c.transport = _fake
	auto_free(c)
	return c

func test_parse_success_and_error_shapes() -> void:
	var ok := ApiClient.parse_response(201, '{"a":1}')
	assert_bool(ok.ok).is_true()
	assert_int(int(ok.data.a)).is_equal(1)
	var bad := ApiClient.parse_response(409, '{"error":{"code":"email_taken","message":"taken","field":"email"}}')
	assert_bool(bad.ok).is_false()
	assert_str(bad.code).is_equal("email_taken")
	assert_str(bad.field).is_equal("email")
	assert_str(ApiClient.parse_response(500, "<html>").code).is_equal("http_500")
	assert_str(ApiClient.parse_response(0, "").code).is_equal("network")
	assert_bool(ApiClient.parse_response(204, "").ok).is_true()

func test_login_stores_tokens_and_sends_json() -> void:
	var c := _client()
	script_replies = [{"status": 200, "text": '{"accessToken":"A1","refreshToken":"R1","accessExpiresIn":900,"accountId":"x"}'}]
	var r: Dictionary = await c.login("a@b.co", "password123")
	assert_bool(r.ok).is_true()
	assert_str(c.access_token).is_equal("A1")
	assert_str(c.refresh_token).is_equal("R1")
	assert_str(calls[0].method).is_equal("POST")
	assert_str(calls[0].url).is_equal("http://test/api/auth/login")
	assert_dict(JSON.parse_string(calls[0].body)).is_equal({"email": "a@b.co", "password": "password123"})

func test_failed_login_keeps_no_tokens() -> void:
	var c := _client()
	script_replies = [{"status": 401, "text": '{"error":{"code":"invalid_credentials","message":"wrong email or password"}}'}]
	var r: Dictionary = await c.login("a@b.co", "nope")
	assert_str(r.code).is_equal("invalid_credentials")
	assert_str(c.access_token).is_equal("")

func test_authenticated_call_sends_bearer_token() -> void:
	var c := _client()
	c.access_token = "TOK"
	script_replies = [{"status": 200, "text": '{"account":{},"tamer":null}'}]
	await c.me()
	assert_bool("authorization: Bearer TOK" in calls[0].headers).is_true()

func test_expired_access_token_refreshes_once_and_retries() -> void:
	var c := _client()
	c.access_token = "OLD"
	c.refresh_token = "R1"
	script_replies = [
		{"status": 401, "text": '{"error":{"code":"unauthorized","message":"x"}}'},
		{"status": 200, "text": '{"accessToken":"NEW","refreshToken":"R2","accessExpiresIn":900}'},
		{"status": 200, "text": '{"account":{"id":"1"},"tamer":null}'},
	]
	var r: Dictionary = await c.me()
	assert_bool(r.ok).is_true()
	assert_str(c.access_token).is_equal("NEW")
	assert_str(c.refresh_token).is_equal("R2")
	assert_int(calls.size()).is_equal(3)
	assert_str(calls[1].url).is_equal("http://test/api/auth/refresh")
	assert_bool("authorization: Bearer NEW" in calls[2].headers).is_true()

func test_failed_refresh_signs_the_session_out() -> void:
	var c := _client()
	c.access_token = "OLD"
	c.refresh_token = "R1"
	var expired := [false]
	c.session_expired.connect(func() -> void: expired[0] = true)
	script_replies = [
		{"status": 401, "text": '{"error":{"code":"unauthorized","message":"x"}}'},
		{"status": 401, "text": '{"error":{"code":"invalid_refresh_token","message":"sign in again"}}'},
	]
	var r: Dictionary = await c.me()
	assert_bool(r.ok).is_false()
	assert_bool(expired[0]).is_true()
	assert_str(c.refresh_token).is_equal("")

func test_network_failure_is_reported_not_crashed() -> void:
	var c := _client()
	script_replies = [{"status": 0, "text": ""}]
	var r: Dictionary = await c.register("a@b.co", "password123")
	assert_str(r.code).is_equal("network")
	assert_str(c.access_token).is_equal("")

func test_name_is_uri_encoded() -> void:
	var c := _client()
	script_replies = [{"status": 200, "text": '{"available":true}'}]
	await c.name_available("a b&c")
	assert_str(calls[0].url).is_equal("http://test/api/tamer/name-available?name=a%20b%26c")

func test_add_to_party_and_free_starter_send_only_the_ids() -> void:
	var c := _client()
	c.set_tokens({"accessToken": "a", "refreshToken": "r"})
	script_replies = [{"status": 200, "text": '{"added":true,"formation":{}}'}, {"status": 201, "text": '{"granted":true,"beast":{}}'}]
	var a: Dictionary = await c.add_to_party("b1")
	var s: Dictionary = await c.claim_starter("beast_ph_01")
	assert_bool(a.ok and s.ok).is_true()
	assert_str(calls[0].url).ends_with("/formation/add")
	assert_str(calls[0].body).is_equal('{"beastId":"b1"}')
	assert_str(calls[1].url).ends_with("/starters/claim")
	assert_str(calls[1].body).is_equal('{"speciesId":"beast_ph_01"}')

## Two requests meet the expired access token at the same time: ONE refresh is sent, both retry with the new tokens, nobody is signed out (a second use of the
## old refresh token would make the server revoke every session of the account).
func test_concurrent_expired_requests_share_one_refresh() -> void:
	var c := ApiClient.new()
	c.base_url = "http://test/api"
	auto_free(c)
	var refreshes := [0]
	var ended := [0]
	c.transport = func(_m: String, url: String, headers: PackedStringArray, _b: String) -> Dictionary:
		await get_tree().process_frame                  # a real request takes time: this is what lets two requests overlap
		if url.ends_with("/auth/refresh"):
			refreshes[0] += 1
			if refreshes[0] > 1:
				return {"status": 401, "text": '{"error":{"code":"invalid_refresh_token","message":"sign in again"}}'}
			return {"status": 200, "text": '{"accessToken":"NEW","refreshToken":"R2","accessExpiresIn":900}'}
		if "authorization: Bearer OLD" in headers:
			return {"status": 401, "text": '{"error":{"code":"unauthorized","message":"expired"}}'}
		return {"status": 200, "text": '{"beasts":[]}'}
	c.session_expired.connect(func() -> void: ended[0] += 1)
	c.set_tokens({"accessToken": "OLD", "refreshToken": "R1"})
	var results: Array = []
	var run := func() -> void: results.append(await c.beasts())
	run.call()
	run.call()
	for i in 20:
		await get_tree().process_frame
	assert_int(results.size()).is_equal(2)
	assert_bool(results[0].ok and results[1].ok).is_true()
	assert_int(refreshes[0]).is_equal(1)
	assert_int(ended[0]).is_equal(0)
	assert_str(c.refresh_token).is_equal("R2")
