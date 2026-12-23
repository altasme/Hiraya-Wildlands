# Post-battle result panel (DES prototype_strings_v1.json ui.result.*, PROPOSED). Shows only what the server decided: the battle result, and the difference between
# GET /beasts before and after the battle (levels, newly unlocked cards). It never computes EXP, levels or rewards.
class_name ResultPanel
extends Control

signal continued

const T_CONTINUE := "Continue"
const T_FLED := "You got away safely. No EXP earned."
const T_DRAW := "The fight was a stalemate. %s slipped away."          # DES ui.result.draw (PROPOSED, D-DES-091): a wild fight that reached the round cap; no EXP, no reward
const T_LOSS := "All your Beasts have fainted."
const T_LOSS_HINT := "Visit the Tamer Center to recover them. It is free."          # ENG placeholder: DES's "You return to the Tamer Center" is not built yet (KI-ENG-082)
const T_GATE := "The Cave Gate is open."
const WARDEN := "npc_ph_04"

var ui := UiScale.new()
var lines: Array[String] = []
var next_line := ""

static func _by_id(list: Array) -> Dictionary:
	var out := {}
	for b: Dictionary in list:
		out[str(b.get("id", ""))] = b
	return out

## The lines for one finished battle. `kind` = the battle kind ("wild", "npc", "poi"); `npc_id` = the NPC, if any; `before` and `after` = GET /beasts lists.
static func build(result: Dictionary, kind: String, npc_id: String, before: Array, after: Array, foe_name := "") -> Array[String]:
	var out: Array[String] = []
	var outcome := str(result.get("outcome", ""))
	var names := _by_id(after)
	var npc_name := DisplayNames.of(npc_id) if npc_id != "" else "the Tamer"
	var rewards: Variant = result.get("rewards", null)
	match outcome:
		"victory":
			if kind == "npc":
				out.append("You defeated %s!" % npc_name)
			var first := kind != "npc"                                   # a wild victory opens with DES's "Victory! ..." line, an NPC one with "You defeated ..."
			if rewards is Dictionary and not (rewards.get("recipients", []) as Array).is_empty():
				for uid: String in rewards.recipients:
					var b: Dictionary = names.get(uid, {})
					var who := DisplayNames.of(str(b.get("speciesId", ""))) if not b.is_empty() else "Your Beast"
					out.append("%s%s gained %d EXP." % ["Victory! " if first else "", who, int(rewards.get("expEach", 0))])
					first = false
			elif first:
				out.append("Victory!")
			if kind == "npc" and npc_id == WARDEN:
				out.append(T_GATE)
		"captured":
			var cap: Variant = result.get("captured", null)
			var cname := DisplayNames.of(str((cap as Dictionary).get("speciesId", ""))) if cap is Dictionary else "the Beast"
			out.append("Captured %s!" % cname)
			out.append("%s must be tamed before it can join a battle." % cname)
		"fled":
			out.append(T_FLED)
		"draw":
			out.append(T_DRAW % (foe_name if foe_name != "" else "The wild Beast"))
		"defeat":
			if kind == "npc":
				out.append("%s wins this time. Train and try again." % npc_name)
			else:
				out.append(T_LOSS)
			out.append(T_LOSS_HINT)
	var prev := _by_id(before)
	for b: Dictionary in after:
		var id := str(b.get("id", ""))
		if not prev.has(id):
			continue
		var p: Dictionary = prev[id]
		var nm := DisplayNames.of(str(b.get("speciesId", "")))
		if int(b.get("level", 0)) > int(p.get("level", 0)):
			out.append("%s reached Level %d." % [nm, int(b.level)])
		for c: String in b.get("unlockedCards", []):
			if not (p.get("unlockedCards", []) as Array).has(c):
				out.append("%s learned %s." % [nm, DisplayNames.of(c)])
	return out

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := PanelContainer.new()
	panel.name = "Panel"
	center.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	v.custom_minimum_size = Vector2(minf(720.0, get_viewport().get_visible_rect().size.x * 0.85), 0)
	panel.add_child(v)
	for i in lines.size():
		var l := Label.new()
		l.name = "Line%d" % i
		l.text = lines[i]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", ui.text_px())
		v.add_child(l)
	if next_line != "":
		var n := Label.new()
		n.name = "Next"
		n.text = "Next: %s" % next_line
		n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		n.add_theme_font_size_override("font_size", ui.small_px())
		v.add_child(n)
	var ok := Button.new()
	ok.name = "Continue"
	ok.text = T_CONTINUE
	ok.custom_minimum_size = Vector2(0, ui.button_h())
	ok.add_theme_font_size_override("font_size", ui.text_px())
	ok.pressed.connect(func() -> void: continued.emit())
	v.add_child(ok)
