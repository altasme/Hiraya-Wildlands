# ENG art review tool (director 2026-12-22, priority 2). Draws the REAL BattleScreen with chosen Beasts in the three rows of both sides and saves a
# screenshot, with the approved art or the Batch 1 candidate art (`art_variant`). Review aid only: it never changes what the game loads.
# Env: HIRAYA_REVIEW_LAYOUT "p_front,p_mid,p_back|e_front,e_mid,e_back" (species ids), HIRAYA_REVIEW_VARIANT approved|candidate, HIRAYA_REVIEW_OUT png path.
# Needs a display (xvfb-run). Run through tools/art_review.sh.
extends Control

const FIXTURE := "res://test/fixtures/vfx_sequence.json"

func _ready() -> void:
	var layout := OS.get_environment("HIRAYA_REVIEW_LAYOUT").split("|")
	var mine := layout[0].split(",")
	var foes := layout[1].split(",")
	var f := FileAccess.open(FIXTURE, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	var v: Dictionary = data.battles[3].first.duplicate(true)
	var units: Dictionary = {}
	var rows := {"player": {}, "enemy": {}}
	var order: Array = []
	var proto: Dictionary = v.state.units.mud
	for side in ["player", "enemy"]:
		var ids: PackedStringArray = mine if side == "player" else foes
		for i in 3:
			var uid := "%s_%d" % [side, i]
			var u: Dictionary = proto.duplicate(true)
			u.uid = uid
			u.side = side
			u.speciesId = ids[i]
			u.level = 10
			u.hp = int(u.maxHp)
			u.fainted = false
			u.statuses = {}
			u.defending = false
			units[uid] = u
			rows[side][["front", "mid", "back"][i]] = uid
			order.append(uid)
	v.state.units = units
	v.state.rows = rows
	v.state.order = order
	v.state.current = order[0]
	var s := BattleScreen.new()
	s.art_variant = OS.get_environment("HIRAYA_REVIEW_VARIANT") if OS.get_environment("HIRAYA_REVIEW_VARIANT") != "" else "approved"
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(s)
	await get_tree().process_frame
	s._on_state(v)
	for i in 30:
		await get_tree().process_frame
	await get_tree().create_timer(0.6).timeout
	var out := OS.get_environment("HIRAYA_REVIEW_OUT")
	if out != "":
		get_viewport().get_texture().get_image().save_png(out)
	# measured facts: sprite rects per slot (for overlap checks), in this viewport's canvas pixels
	for side in ["player", "enemy"]:
		for row in ["front", "mid", "back"]:
			var rig := s.find_child("Rig_%s_%d" % [side, ["front", "mid", "back"].find(row)], true, false)
			if rig == null:
				continue
			var spr := rig.find_child("Sprite", true, false) as Sprite2D
			var hp := rig.find_child("HpBar", true, false) as Control
			var nm := rig.find_child("NameLabel", true, false) as Control
			if spr == null:
				print("REVIEW %s/%s: NO SPRITE (box) species=%s" % [side, row, s.model.units["%s_%d" % [side, ["front", "mid", "back"].find(row)]].species])
				continue
			var tex := spr.texture
			var sz := Vector2(tex.get_width(), tex.get_height()) * spr.scale.abs()
			var feet := spr.get_global_position()
			var r := Rect2(Vector2(feet.x - sz.x / 2.0, feet.y - sz.y), sz)
			print("REVIEW %s/%s: sprite rect=%s hp=%s label=%s" % [side, row, r, hp.get_global_rect() if hp != null else "-", nm.get_global_rect() if nm != null else "-"])
	get_tree().quit()
