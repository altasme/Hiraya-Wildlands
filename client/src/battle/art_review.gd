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
	var shown := get_viewport().get_texture().get_image()
	if out != "":
		shown.save_png(out)
	# COVERAGE (pixel proof for R-ENG-015): draw the same frame with every sprite hidden; any pixel of a name/HP/info rect that differs between the two
	# frames is covered by art. 0 differing pixels = nothing hides the HUD. Rects are canvas units; scale them to the captured image.
	for i in 3:
		await get_tree().process_frame
	var again := get_viewport().get_texture().get_image()        # same frame content a moment later: anything that differs here is animation, not art
	for spr in s.find_children("Sprite", "Sprite2D", true, false):
		(spr as Sprite2D).visible = false
	for i in 3:
		await get_tree().process_frame
	var bare := get_viewport().get_texture().get_image()
	var k := float(shown.get_width()) / get_viewport().get_visible_rect().size.x
	var covered := 0
	var total := 0
	for hud_name in ["NameLabel", "HpBar", "Info"]:
		for node in s.find_children(hud_name, "Control", true, false):
			var r := (node as Control).get_global_rect()
			var x0 := clampi(int(r.position.x * k), 0, shown.get_width() - 1)
			var y0 := clampi(int(r.position.y * k), 0, shown.get_height() - 1)
			var x1 := clampi(int((r.position.x + r.size.x) * k), 0, shown.get_width())
			var y1 := clampi(int((r.position.y + r.size.y) * k), 0, shown.get_height())
			var bad := 0
			for yy in range(y0, y1):
				for xx in range(x0, x1):
					total += 1
					var a := shown.get_pixel(xx, yy)
					var b := bare.get_pixel(xx, yy)
					var c := again.get_pixel(xx, yy)
					if maxf(maxf(absf(c.r - b.r), absf(c.g - b.g)), absf(c.b - b.b)) > 0.25 and maxf(maxf(absf(a.r - c.r), absf(a.g - c.g)), absf(a.b - c.b)) <= 0.25:      # art seen faintly through a translucent plate (up to 22 %) is not "covered"
						bad += 1
			covered += bad
			if bad > 0 and OS.get_environment("HIRAYA_REVIEW_DETAIL") != "":
				print("REVIEW detail: %s of %s covered %d px of %d" % [hud_name, node.get_parent().get_parent().name, bad, (x1 - x0) * (y1 - y0)])
	print("REVIEW COVERAGE: %d of %d HUD pixels change by more than 25 percent when sprites are hidden (0 = art never hides the HUD)" % [covered, total])
	for spr in s.find_children("Sprite", "Sprite2D", true, false):
		(spr as Sprite2D).visible = true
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
