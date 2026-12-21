extends SceneTree
## ART-004 pose render (needs a display: xvfb-run). Writes a contact sheet of clip poses to the path in env BEAST_OUT.
const D := "res://assets/beasts/beast_ph_02/"
func _init() -> void:
	var poses := [["idle", 0.0], ["idle", 1.2], ["attack", 0.2], ["attack", 0.35], ["cast", 0.5], ["hit", 0.1], ["faint", 1.0], ["capture", 0.5]]
	var sv := SubViewport.new(); sv.size = Vector2i(2600, 1120); sv.transparent_bg = false
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(sv)
	var bg := ColorRect.new(); bg.color = Color(0.42, 0.55, 0.36); bg.size = Vector2(2600, 1120); sv.add_child(bg)
	var rigs := []
	for i in poses.size():
		var r = load(D + "beast_ph_02__rig.tscn").instantiate(); r.position = Vector2(330 + (i % 4) * 650, 440 + (i / 4) * 560); sv.add_child(r)
		r.get_node("AnimationPlayer").play(poses[i][0]); r.get_node("AnimationPlayer").seek(poses[i][1], true); r.get_node("AnimationPlayer").pause()
		rigs.append(r)
	for i in 6: await process_frame
	sv.get_texture().get_image().save_png(OS.get_environment("BEAST_OUT"))
	quit()
