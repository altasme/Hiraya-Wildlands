# DES prototype runner for GuidanceOverlay: `godot --path client res://scenes/guidance_demo.tscn`. Buttons raise the two events; HIRAYA_SHOT=<png> saves a frame and quits.
extends Control

func _ready() -> void:
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var ov := GuidanceOverlay.new()
	ov.name = "Overlay"
	ov.allow_proposed = true          # the demo shows the PROPOSED banner; production keeps this false until the text is approved
	var ui := UiScale.from_viewport(get_viewport())
	var row := HBoxContainer.new()
	row.name = "Buttons"
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	row.offset_top = -ui.button_h() * 1.5
	row.offset_bottom = -ui.button_h() * 0.5
	add_child(row)
	for spec in [["Challenge the Warden", "warden_confirm", {"npc_id": "npc_ph_04"}], ["Lose a battle", "defeat_return", {"needs_recovery": true}]]:
		var b := Button.new()
		b.text = spec[0]
		b.name = spec[1]
		b.custom_minimum_size = Vector2(ui.tap_px() * 4.0, ui.button_h())
		b.add_theme_font_size_override("font_size", ui.text_px())
		b.pressed.connect(func() -> void: ov.notify(spec[1], spec[2]))
		row.add_child(b)
	add_child(ov)
	var shot := OS.get_environment("HIRAYA_SHOT")
	if shot != "":
		ov.notify("warden_confirm", {"npc_id": "npc_ph_04"})
		get_tree().create_timer(1.5).timeout.connect(func() -> void:
			get_viewport().get_texture().get_image().save_png(shot)
			get_tree().quit())
