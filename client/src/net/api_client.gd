# ENG-006b. HTTP client for the Hiraya API (presentation layer only: it sends commands and returns server results).
# Every call returns {ok, status, data, code, message, field}. Tokens live here; Session persists the refresh token.
class_name ApiClient
extends Node

signal tokens_changed
signal session_expired

const DEFAULT_BASE_URL := "http://localhost/api"

var base_url: String = DEFAULT_BASE_URL
## Replaceable for tests: (method: String, url: String, headers: PackedStringArray, body: String) -> {status: int, text: String}.
## status 0 means the network failed.
var transport: Callable = Callable(self, "_http_transport")
var access_token: String = ""
var refresh_token: String = ""

func _init() -> void:
	var env := OS.get_environment("HIRAYA_API_URL")
	if env == "":
		env = WebConfig.get_value("HIRAYA_API_URL")
	base_url = env if env != "" else str(ProjectSettings.get_setting("hiraya/api_base_url", DEFAULT_BASE_URL))

func set_tokens(pair: Dictionary) -> void:
	access_token = str(pair.get("accessToken", ""))
	refresh_token = str(pair.get("refreshToken", ""))
	tokens_changed.emit()

func clear_tokens() -> void:
	access_token = ""
	refresh_token = ""
	tokens_changed.emit()

# --- endpoints -------------------------------------------------------------

## `guest` only labels a throwaway browser-prototype account (the server then requires the reserved guest email domain); it grants nothing.
func register(email: String, password: String, guest := false) -> Dictionary:
	var body := {"email": email, "password": password}
	if guest:
		body["guest"] = true
	var r := await _call("POST", "/auth/register", body, false)
	if r.ok:
		set_tokens(r.data)
	return r

func login(email: String, password: String) -> Dictionary:
	var r := await _call("POST", "/auth/login", {"email": email, "password": password}, false)
	if r.ok:
		set_tokens(r.data)
	return r

func logout() -> Dictionary:
	var r := await _call("POST", "/auth/logout", null, true)
	clear_tokens()
	return r

func me() -> Dictionary:
	return await _call("GET", "/me", null, true)

func name_available(name: String) -> Dictionary:
	return await _call("GET", "/tamer/name-available?name=" + name.uri_encode(), null, true)

func create_tamer(tamer_name: String, appearance: Dictionary) -> Dictionary:
	return await _call("POST", "/tamer", {"name": tamer_name, "appearance": appearance}, true)

## The starter Beast choices (D-23 PROPOSED): {starters: [{speciesId, rarity, element, maxHp, apMax, priceCentavos}]}. The price is the server's.
func starters() -> Dictionary:
	return await _call("GET", "/starters", null, true)

## Starts a purchase. The client names the item and target only, never a price. `idem_key` must be reused when retrying the same attempt.
func create_purchase(sku_id: String, target_id: String, idem_key: String) -> Dictionary:
	return await _call("POST", "/purchases", {"skuId": sku_id, "targetId": target_id, "idemKey": idem_key}, true)

## The FREE starter (director 2026-12-22): exactly one per account, tamed and battle-ready, never harvestable; a repeat returns the same Beast. Sends the species
## only (no price, no purchase). Reply: {beast, granted}. Refusals: invalid_target, starter_already_chosen, starter_already_purchased.
func claim_starter(species_id: String) -> Dictionary:
	return await _call("POST", "/starters/claim", {"speciesId": species_id}, true)

## One purchase with its status (created, pending, paid, fulfilled, failed, expired, ...).
func purchase(purchase_id: String) -> Dictionary:
	return await _call("GET", "/purchases/%s" % purchase_id, null, true)

## Test builds only: plays the sandbox provider's "paid" confirmation for your own purchase. 404 on any server without the sandbox.
func sandbox_pay(purchase_id: String) -> Dictionary:
	return await _call("POST", "/sandbox/pay", {"purchaseId": purchase_id}, true)

## The Tamer's collection (ENG-015/016): {beasts: [...]} with state, level, HP, unlocked cards and taming price.
func beasts() -> Dictionary:
	return await _call("GET", "/beasts", null, true)

## DEMO ONLY (D-DES-080 option B): tames a captured Beast without payment. The server refuses (403 demo_taming_disabled) unless its demo switch is on, and it
## cannot be on in production. No purchase, no ledger entry, no commission, no reward. The client never decides this: it only shows the button when GET /beasts says so.
func demo_tame(beast_id: String) -> Dictionary:
	return await _call("POST", "/beasts/%s/demo-tame" % beast_id, null, true)

## What the harvest confirmation screen must show (GDD §6.5). Server values only.
func harvest_preview(beast_id: String) -> Dictionary:
	return await _call("GET", "/beasts/%s/harvest-preview" % beast_id, null, true)

## Harvests a Beast. `idem_key` must be reused when retrying the same attempt; `expected_be_micro` is the amount the screen showed.
func harvest(beast_id: String, idem_key: String, expected_be_micro: int) -> Dictionary:
	return await _call("POST", "/beasts/%s/harvest" % beast_id, {"idemKey": idem_key, "expectedBeMicro": expected_be_micro, "confirm": true}, true)

## The saved formation (positions front/mid/back, reserve, version) with the party's Beasts. Server values only.
func formation() -> Dictionary:
	return await _call("GET", "/formation", null, true)

## Saves the DEFAULT formation (out of battle only). `expected_version` guards against a change made elsewhere.
func save_formation(positions: Dictionary, reserve: Array, expected_version: int) -> Dictionary:
	return await _call("PUT", "/formation", {"positions": positions, "reserve": reserve, "expectedVersion": expected_version}, true)

## Adds ONE tamed Beast to the party (first free position, else reserve). Server-authoritative and retry-safe: a repeat answers `added: false`, never duplicates,
## never replaces a member. Reply: {formation, added}. Refusals: unknown_beast, beast_not_ready, party_too_large, formation_locked.
func add_to_party(beast_id: String) -> Dictionary:
	return await _call("POST", "/formation/add", {"beastId": beast_id}, true)

## Balances and the last entries of each ledger (UX wallet.md). Server values only.
func wallet() -> Dictionary:
	return await _call("GET", "/wallet", null, true)

## Trainer Center: Beasts with state and timers, items owned, BC, recovery times.
func recovery_center() -> Dictionary:
	return await _call("GET", "/recovery", null, true)

func start_recovery(beast_ids: Array, all := false) -> Dictionary:
	return await _call("POST", "/recovery/start", {"all": true} if all else {"beastIds": beast_ids}, true)

func buy_healing_potion(idem_key: String) -> Dictionary:
	return await _call("POST", "/items/healing-potion/buy", {"idemKey": idem_key}, true)

func use_item(beast_id: String, item_id: String) -> Dictionary:
	return await _call("POST", "/beasts/%s/use-item" % beast_id, {"itemId": item_id}, true)

## Sets the cards a tamed Beast carries into battle.
func equip_cards(beast_id: String, card_ids: Array) -> Dictionary:
	return await _call("PUT", "/beasts/%s/cards" % beast_id, {"cards": card_ids}, true)

## Exchanges the refresh token for a new pair. Returns true on success.
## One refresh at a time. Refresh tokens rotate and the server revokes every session when an old one is presented again, so two requests that both met an
## expired access token must share ONE refresh instead of each sending the same refresh token (found by the D1 journey driver at the 15 minute mark).
var _refreshing := false
signal _refresh_finished(ok: bool)

func refresh() -> bool:
	if refresh_token == "":
		return false
	if _refreshing:
		return await _refresh_finished
	_refreshing = true
	var ok := false
	var r := await _call("POST", "/auth/refresh", {"refreshToken": refresh_token}, false)
	if r.ok:
		set_tokens(r.data)
		ok = true
	elif r.status == 401:
		clear_tokens()
		session_expired.emit()
	_refreshing = false
	_refresh_finished.emit(ok)
	return ok

# --- internals -------------------------------------------------------------

func _call(method: String, path: String, body: Variant, auth: bool) -> Dictionary:
	var used := access_token
	var r := await _send(method, path, body, auth)
	if auth and r.status == 401 and refresh_token != "":
		if access_token != used or await refresh():            # another request already refreshed the tokens: just retry with them
			r = await _send(method, path, body, auth)
		else:
			session_expired.emit()
	return r

func _send(method: String, path: String, body: Variant, auth: bool) -> Dictionary:
	var headers := PackedStringArray(["accept: application/json"])
	var payload := ""
	if body != null:
		headers.append("content-type: application/json")
		payload = JSON.stringify(body)
	if auth and access_token != "":
		headers.append("authorization: Bearer " + access_token)
	var raw: Dictionary = await transport.call(method, base_url + path, headers, payload)
	return parse_response(int(raw.get("status", 0)), str(raw.get("text", "")))

## Turns a status and body into the result dictionary. Static so it can be tested without a transport.
static func parse_response(status: int, text: String) -> Dictionary:
	var out := {"ok": false, "status": status, "data": null, "code": "", "message": "", "field": ""}
	if status == 0:
		out.code = "network"
		out.message = "Cannot reach the server."
		return out
	var parsed: Variant = null
	if text != "":
		parsed = JSON.parse_string(text)
	if status >= 200 and status < 300:
		out.ok = true
		out.data = parsed
		return out
	if parsed is Dictionary and (parsed as Dictionary).get("error") is Dictionary:
		var e: Dictionary = parsed.error
		out.code = str(e.get("code", "error"))
		out.message = str(e.get("message", "Something went wrong."))
		out.field = str(e.get("field", ""))
	else:
		out.code = "http_%d" % status
		out.message = "Unexpected server response (%d)." % status
	return out

func _http_transport(method: String, url: String, headers: PackedStringArray, body: String) -> Dictionary:
	var http := HTTPRequest.new()
	add_child(http)
	var methods := {"GET": HTTPClient.METHOD_GET, "POST": HTTPClient.METHOD_POST, "PUT": HTTPClient.METHOD_PUT}
	var err := http.request(url, headers, methods.get(method, HTTPClient.METHOD_GET), body)
	if err != OK:
		http.queue_free()
		return {"status": 0, "text": ""}
	var res: Array = await http.request_completed
	http.queue_free()
	if int(res[0]) != HTTPRequest.RESULT_SUCCESS:
		return {"status": 0, "text": ""}
	return {"status": int(res[1]), "text": (res[3] as PackedByteArray).get_string_from_utf8()}
