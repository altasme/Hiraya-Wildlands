# DES guidance overlay (D-DES-105): decides WHICH hint or banner an event gets and shows it. Isolated: nothing calls it from WorldScene yet.
# Hook contract for ENG (not wired): `overlay.notify("warden_confirm", {"npc_id": id})` when the pre-battle confirmation of an NPC opens;
# `overlay.notify("defeat_return", {"needs_recovery": true})` when the world loads after a defeat. Persistence of `seen` is the caller's.
# Approval boundary: APPROVED text shows always; PROPOSED text (the defeat banner) shows only when `allow_proposed` is true (the demo sets it, production decides).
class_name GuidanceOverlay
extends Control

signal shown(key: String)

const WARDEN := "npc_ph_04"
var seen: Dictionary = {}
var allow_proposed := false

## Pure decision: {"kind": "hint"|"banner"|"none", "key": String, "proposed": bool}.
static func decide(event: String, ctx: Dictionary, seen_keys: Dictionary, allow_prop: bool) -> Dictionary:
	match event:
		"warden_confirm":
			if str(ctx.get("npc_id", "")) == WARDEN and HintCard.should_show(HintCard.H10, seen_keys):
				return {"kind": "hint", "key": HintCard.H10, "proposed": false}
		"defeat_return":
			if allow_prop and bool(ctx.get("needs_recovery", false)):          # shown after every defeat, not once: it is state, not a tutorial
				return {"kind": "banner", "key": "ui.tc.welcome_back", "proposed": true}
	return {"kind": "none", "key": "", "proposed": false}

func notify(event: String, ctx: Dictionary = {}) -> Dictionary:
	var d := decide(event, ctx, seen, allow_proposed)
	match str(d.kind):
		"hint":
			add_child(HintCard.make(str(d.key), seen))
			shown.emit(str(d.key))
		"banner":
			for old in find_children("*", "WelcomeBanner", true, false):
				old.queue_free()                                              # never stack two banners
			add_child(WelcomeBanner.new())
			shown.emit(str(d.key))
	return d

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
