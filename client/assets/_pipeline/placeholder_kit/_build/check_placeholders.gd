extends SceneTree
## ART-003 verification (until ENG-012 validate_assets exists). Run:
##   godot --headless --path client --script res://assets/_placeholder/_build/check_placeholders.gd
## Exit code 1 if any check fails.

const BASE := "res://assets/_placeholder/"
var failures := 0

func _ok(cond: bool, msg: String) -> void:
	if not cond:
		failures += 1
		printerr("FAIL: ", msg)

func _init() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(BASE + "_build/layout.json"))
	var clips := ["idle", "attack", "cast", "hit", "faint", "capture"]
	var fired: Array = []
	for bid in data["beasts"]:
		var b: Dictionary = data["beasts"][bid]
		for f in ["__rig.tscn", "__parts.png", "__portrait.png", "__card.png"]:
			_ok(ResourceLoader.exists(BASE + "beasts/%s/%s%s" % [bid, bid, f]), bid + f + " missing")
		var rig = load(BASE + "beasts/%s/%s__rig.tscn" % [bid, bid]).instantiate()
		root.add_child(rig)
		_ok(rig.name == bid, bid + " root name")
		for n in ["Skeleton2D", "Parts", "Markers/fx_hit", "Markers/fx_cast", "Markers/fx_status", "AnimationPlayer"]:
			_ok(rig.has_node(n), bid + " missing node " + n)
		var np: int = rig.get_node("Parts").get_child_count()
		_ok(np >= 6 and np <= 14, "%s part count %d outside 6-14" % [bid, np])
		_ok(rig.get_node("Skeleton2D/root").get_child_count() == np, bid + " bone count != part count")
		var tex: Texture2D = rig.get_node("Parts").get_child(0).texture
		_ok(tex.get_width() <= 2048 and tex.get_height() <= 2048, bid + " atlas > 2048")
		# silhouette height equals the size class (feet at y=0)
		var top := 0.0
		for sp in rig.get_node("Parts").get_children():
			top = min(top, sp.position.y - sp.region_rect.size.y / 2.0)
		_ok(abs(-top - b["height"]) <= 6.0, "%s height %.0f != class %d" % [bid, -top, b["height"]])
		var ap: AnimationPlayer = rig.get_node("AnimationPlayer")
		for c in clips:
			_ok(ap.has_animation(c), bid + " missing clip " + c)
		_ok(ap.get_animation("idle").loop_mode == Animation.LOOP_LINEAR, bid + " idle must loop")
		for c in ["attack", "cast", "hit", "faint", "capture"]:
			_ok(ap.get_animation(c).loop_mode == Animation.LOOP_NONE, bid + " " + c + " must not loop")
		var lens := {"idle": [2.0, 3.0], "attack": [0.6, 1.0], "cast": [0.8, 1.2], "hit": [0.3, 0.4], "faint": [0.8, 1.2], "capture": [0.8, 1.2]}
		for c in clips:
			var l := ap.get_animation(c).length
			_ok(l >= lens[c][0] - 0.001 and l <= lens[c][1] + 0.001, "%s %s length %.2f outside range" % [bid, c, l])
		rig.anim_event_fired.connect(func(e): fired.append(bid + ":" + String(e)))
		# play attack and cast in real time (method tracks call anim_event, deferred by default)
		for c in ["attack", "cast"]:
			ap.play(c)
			await create_timer(ap.get_animation(c).length + 0.15).timeout
		# idle pose at the end of attack: bone positions back at rest
		var main: Node2D = rig.get_node("Skeleton2D/root/" + b["main"])
		_ok(main.position.distance_to(Vector2(b["parts"].filter(func(p): return p["name"] == b["main"])[0]["x"], b["parts"].filter(func(p): return p["name"] == b["main"])[0]["y"])) < 0.5, bid + " attack must end in the idle pose")
		# root must not move (clips are bone-local)
		_ok(rig.position == Vector2.ZERO, bid + " root moved")
		rig.queue_free()
	_ok(fired.size() == 16, "expected 16 anim events, got %d: %s" % [fired.size(), str(fired)])
	# tamer
	var tamer = load(BASE + "tamer/tamer__rig.tscn").instantiate(); root.add_child(tamer)
	var tap: AnimationPlayer = tamer.get_node("AnimationPlayer")
	for dr in ["down", "up", "left", "right"]:
		for c in ["idle", "walk"]:
			_ok(tap.has_animation(c + "_" + dr), "tamer missing " + c + "_" + dr)
		for layer in ["body", "outfit", "hair"]:
			_ok(tamer.has_node("dir_%s/%s" % [dr, layer]), "tamer layer " + dr + "/" + layer)
	_ok(tamer.get_node("dir_down/body").texture.get_height() == 112, "tamer height != 112")
	tamer.queue_free()
	for hab in ["hab_forest", "hab_river", "hab_cave"]:
		for v in ["a", "b"]:
			var t: Texture2D = load(BASE + "world/%s/%s__ground_%s.png" % [hab, hab, v])
			_ok(t != null and t.get_width() == 512 and t.get_height() == 512, "ground " + hab + v)
	print("check_placeholders: %d beasts, %d failures" % [data["beasts"].size(), failures])
	quit(1 if failures > 0 else 0)
