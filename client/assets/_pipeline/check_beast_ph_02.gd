extends SceneTree
## ART-004 verification for beast_ph_02. Run: godot --headless --path client --script res://assets/_pipeline/check_beast_ph_02.gd
## Exit code 1 on failure. Checks the asset_spec §3.1/§3.2 contract; plays attack/cast in real time to count anim_event calls.
const D := "res://assets/beasts/beast_ph_02/"
var failures := 0
func _ok(c: bool, m: String) -> void:
	if not c: failures += 1; printerr("FAIL: ", m)
func _init() -> void:
	for f in ["__rig.tscn", "__parts.png", "__portrait.png", "__card.png"]:
		_ok(ResourceLoader.exists(D + "beast_ph_02" + f), f + " missing")
	var rig = load(D + "beast_ph_02__rig.tscn").instantiate(); root.add_child(rig)
	for n in ["Skeleton2D/root", "Parts", "Markers/fx_hit", "Markers/fx_cast", "Markers/fx_status", "AnimationPlayer"]:
		_ok(rig.has_node(n), "missing " + n)
	var np: int = rig.get_node("Parts").get_child_count()
	_ok(np == 6, "part count %d != 6 (simplified rig)" % np)
	var tex: Texture2D = rig.get_node("Parts").get_child(0).texture
	_ok(tex.get_width() <= 2048 and tex.get_height() <= 2048, "atlas > 2048")
	var top := 0.0; var bottom := -1e9
	for sp in rig.get_node("Parts").get_children():
		var tl: Vector2 = sp.position + sp.offset
		top = min(top, tl.y); bottom = max(bottom, tl.y + sp.region_rect.size.y)
	_ok(abs(-top - 420.0) <= 6.0, "height %.0f != size class M 420" % -top)
	_ok(abs(bottom) <= 6.0, "feet not at y=0 (%.1f)" % bottom)
	var ap: AnimationPlayer = rig.get_node("AnimationPlayer")
	var lens := {"idle": [2.0, 3.0], "attack": [0.6, 1.0], "cast": [0.8, 1.2], "hit": [0.3, 0.4], "faint": [0.8, 1.2], "capture": [0.8, 1.2]}
	for c in lens:
		_ok(ap.has_animation(c), "missing clip " + c)
		var l := ap.get_animation(c).length
		_ok(l >= lens[c][0] - 0.001 and l <= lens[c][1] + 0.001, "%s length %.2f" % [c, l])
		_ok((ap.get_animation(c).loop_mode == Animation.LOOP_LINEAR) == (c == "idle"), c + " loop flag")
	# every animated bone path resolves
	for c in lens:
		var a := ap.get_animation(c)
		for t in a.get_track_count():
			var p := String(a.track_get_path(t)).get_slice(":", 0)
			_ok(p == "." or rig.has_node(p), "%s track path %s unresolved" % [c, p])
	# idle seamless: first key == last key on every track
	var ia := ap.get_animation("idle")
	for t in ia.get_track_count():
		_ok(ia.track_get_key_value(t, 0) == ia.track_get_key_value(t, ia.track_get_key_count(t) - 1), "idle track %d not seamless" % t)
	var fired: Array = []
	rig.anim_event_fired.connect(func(e): fired.append(String(e)))
	for c in ["attack", "cast"]:
		ap.play(c); await create_timer(ap.get_animation(c).length + 0.15).timeout
	_ok(fired == ["impact", "release"], "events %s" % str(fired))
	var torso: Node2D = rig.get_node("Skeleton2D/root/torso")
	_ok(torso.position.distance_to(torso.rest.origin) < 0.5, "attack/cast must end in the idle pose")
	ap.play("capture"); await create_timer(1.2).timeout
	_ok(rig.get_node("Parts").modulate.a == 0.0, "capture must end alpha 0")
	_ok(rig.position == Vector2.ZERO, "root moved")
	var por := load(D + "beast_ph_02__portrait.png") as Texture2D; var card := load(D + "beast_ph_02__card.png") as Texture2D
	_ok(por.get_size() == Vector2(512, 512), "portrait size"); _ok(card.get_size() == Vector2(512, 720), "card size")
	print("check_beast_ph_02: ", "PASS" if failures == 0 else "FAILED (%d)" % failures)
	quit(1 if failures else 0)
