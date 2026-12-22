# Login-free browser prototype entry (director decision 2026-12-22, D-ENG-064). TEMPORARY and prototype-only.
# Opening the game URL creates a throwaway guest account through the NORMAL public endpoints (register, Tamer, free starter), so no server code,
# security rule or database path is special-cased: the server sees an ordinary new player. Guest accounts live only in the prototype's own database
# (never a real player database) and use the reserved address domain below. The refresh token is stored like any session, so a browser refresh
# returns to the same guest. Authentication and account screens are untouched and reachable with ?guest=0.
class_name GuestEntry
extends RefCounted

const EMAIL_DOMAIN := "guest.hiraya.test"
## What the free-starter claim granted (the server's `kit`), kept for the one-time welcome notice the world scene shows (PT-05). Empty after the notice was taken.
static var pending_kit: Array = []
const TAMER_PREFIX := "Demo"
const STARTER_SPECIES := "beast_ph_01"   # the predefined demo Tamer's free starter (PH_Sprigdeer, one of the three approved starters)
const APPEARANCE := {
	"body_type": "body_ph_01", "skin_tone": "skin_ph_01", "hair_style": "hair_ph_01", "hair_color": "color_ph_01", "outfit": "outfit_ph_01",
}

## True only in a Web build whose page enabled it (web/shell.html sets HIRAYA_GUEST; ?guest=0 turns it off). Never true on native platforms or in tests.
static func enabled() -> bool:
	return WebConfig.get_value("HIRAYA_GUEST") == "1"

static func _token(n: int) -> String:
	var chars := "abcdefghijklmnopqrstuvwxyz0123456789"
	var out := ""
	var crypto := Crypto.new()
	for b in crypto.generate_random_bytes(n):
		out += chars[b % chars.length()]
	return out

## Creates the guest account, its Tamer and its free starter through `api` (an ApiClient; untyped so tests can pass a stub). Returns "ready" or "login" when anything is refused.
static func enter(api) -> String:
	var email := "guest-%s@%s" % [_token(16), EMAIL_DOMAIN]
	var reg: Dictionary = await api.register(email, _token(32), true)
	if not reg.ok:
		return "login"
	for _attempt in 5:
		var made: Dictionary = await api.create_tamer("%s%s" % [TAMER_PREFIX, _token(5)], APPEARANCE)
		if made.ok:
			break
		if _attempt == 4:
			return "login"
	var claim: Dictionary = await api.claim_starter(STARTER_SPECIES)
	if claim.ok and claim.data is Dictionary and (claim.data as Dictionary).get("kit") is Array:
		pending_kit = (claim.data as Dictionary).kit
	return "ready" if claim.ok else "login"
