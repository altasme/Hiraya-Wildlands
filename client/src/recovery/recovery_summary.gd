# DES prototype: pure view model for the Tamer Center recovery summary. No scene, no server, no rules: it only groups what the server reported
# (states, HP, secondsLeft) and picks the player's single next action. It never decides durations, costs or healing.
class_name RecoverySummary
extends RefCounted

const A_RECOVER := "recover_all"
const A_WAIT := "wait"
const A_LEAVE := "leave"
const A_NONE := "none"

## center = the `center` object of GET /recovery. Returns {need, recovering, healthy, next_ready, action, headline, hint}.
static func build(center: Dictionary) -> Dictionary:
	var need := 0
	var rec := 0
	var ok := 0
	var next_ready := -1
	var beasts: Array = center.get("beasts", [])
	for b: Dictionary in beasts:
		match str(b.get("state", "")):
			"damaged", "fainted": need += 1
			"recovering":
				rec += 1
				var s := int(b.get("secondsLeft", 0) if b.get("secondsLeft", null) != null else 0)
				next_ready = s if next_ready < 0 else mini(next_ready, s)
			"healthy": ok += 1
	var out := {"need": need, "recovering": rec, "healthy": ok, "next_ready": next_ready, "total": beasts.size()}
	if beasts.is_empty():
		out.merge({"action": A_NONE, "headline": "You have no Beasts yet.", "hint": ""})
	elif need > 0:
		out.merge({"action": A_RECOVER, "headline": "%d of %d Beasts need recovery." % [need, beasts.size()], "hint": "Recover is free. Recovering Beasts cannot battle until they finish."})
	elif rec > 0:
		out.merge({"action": A_WAIT, "headline": "%d recovering." % rec, "hint": "First ready in %s. You can leave; recovery keeps running." % clock(next_ready)})
	else:
		out.merge({"action": A_LEAVE, "headline": "Your Beasts are all healthy.", "hint": "You are ready to head out."})
	return out

static func clock(seconds: int) -> String:
	return "%02d:%02d" % [maxi(seconds, 0) / 60, maxi(seconds, 0) % 60]

## Beasts that were recovering in `before` and are healthy in `after` (by beastId): the "has recovered" toasts.
static func newly_recovered(before: Array, after: Array) -> Array[String]:
	var was := {}
	for b: Dictionary in before:
		if str(b.get("state", "")) == "recovering":
			was[str(b.get("beastId", ""))] = true
	var out: Array[String] = []
	for b: Dictionary in after:
		if was.has(str(b.get("beastId", ""))) and str(b.get("state", "")) == "healthy":
			out.append(str(b.get("speciesId", "")))
	return out
