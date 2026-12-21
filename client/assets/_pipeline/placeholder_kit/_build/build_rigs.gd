extends SceneTree
## ART-003 placeholder builder (step 2 of 2). Run after make_pngs.py and `godot --headless --import`:
##   godot --headless --path client --script res://assets/_placeholder/_build/build_rigs.gd
## Builds <beast_id>__rig.tscn (asset_spec §3.1) and tamer__rig.tscn from layout.json.

const BASE := "res://assets/_placeholder/"
const RIG_SCRIPT := "res://assets/_placeholder/placeholder_rig.gd"

func _init() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(BASE + "_build/layout.json"))
	for bid in data["beasts"]:
		_build_beast(bid, data["beasts"][bid])
	_build_tamer(data["tamer"])
	print("build_rigs: done")
	quit()

func _own(node: Node, owner_node: Node) -> void:
	node.owner = owner_node

func _build_beast(bid: String, b: Dictionary) -> void:
	var root := Node2D.new(); root.name = bid
	root.set_script(load(RIG_SCRIPT))
	var skel := Skeleton2D.new(); skel.name = "Skeleton2D"; root.add_child(skel); _own(skel, root)
	var root_bone := Bone2D.new(); root_bone.name = "root"; root_bone.rest = Transform2D.IDENTITY  # default rest is all zeros (det 0)
	root_bone.set_autocalculate_length_and_angle(false)
	skel.add_child(root_bone); _own(root_bone, root)
	var parts_node := Node2D.new(); parts_node.name = "Parts"; root.add_child(parts_node); _own(parts_node, root)
	var atlas: Texture2D = load(b["atlas"])
	var rest := {}
	for p in b["parts"]:
		var pos := Vector2(p["x"], p["y"])
		var bone := Bone2D.new(); bone.name = p["name"]; bone.position = pos; bone.rest = Transform2D(0.0, pos)
		bone.set_autocalculate_length_and_angle(false)
		root_bone.add_child(bone); _own(bone, root)
		var rt := RemoteTransform2D.new(); rt.name = "RemoteTransform2D"
		bone.add_child(rt); _own(rt, root)
		rt.remote_path = NodePath("../../../../Parts/" + String(p["name"]))
		var sp := Sprite2D.new(); sp.name = p["name"]; sp.texture = atlas; sp.position = pos
		sp.region_enabled = true; sp.region_rect = Rect2(p["ax"], p["ay"], p["w"], p["h"])
		parts_node.add_child(sp); _own(sp, root)
		rest[p["name"]] = pos
	var markers := Node2D.new(); markers.name = "Markers"; root.add_child(markers); _own(markers, root)
	var h: float = b["height"]
	var main_pos: Vector2 = rest[b["main"]]; var head_pos: Vector2 = rest[b["head"]]
	for m in [["fx_hit", main_pos], ["fx_cast", head_pos], ["fx_status", head_pos + Vector2(0, -0.12 * h)]]:
		var mk := Marker2D.new(); mk.name = m[0]; mk.position = m[1]; markers.add_child(mk); _own(mk, root)
	var ap := AnimationPlayer.new(); ap.name = "AnimationPlayer"; root.add_child(ap); _own(ap, root)
	ap.add_animation_library("", _beast_clips(b, rest))
	var ps := PackedScene.new(); ps.pack(root)
	var dir := BASE + "beasts/" + bid
	var err := ResourceSaver.save(ps, dir + "/" + bid + "__rig.tscn")
	print("saved ", bid, " err=", err)
	root.free()

func _val_track(anim: Animation, path: String, times: Array, values: Array) -> void:
	var t := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(t, NodePath(path))
	for i in times.size():
		anim.track_insert_key(t, times[i], values[i])

func _event_track(anim: Animation, time: float, event_name: String) -> void:
	var t := anim.add_track(Animation.TYPE_METHOD)
	anim.track_set_path(t, NodePath("."))
	anim.track_insert_key(t, time, {"method": &"anim_event", "args": [event_name]})

func _beast_clips(b: Dictionary, rest: Dictionary) -> AnimationLibrary:
	var h: float = b["height"]
	var main: String = b["main"]; var head: String = b["head"]
	var mp: Vector2 = rest[main]; var hp: Vector2 = rest[head]
	var mpath := "Skeleton2D/root/" + main; var hpath := "Skeleton2D/root/" + head
	var lib := AnimationLibrary.new()
	# RESET: every animated property at its rest value (Godot restores from it).
	var a := Animation.new(); a.length = 0.01
	_val_track(a, mpath + ":position", [0.0], [mp]); _val_track(a, mpath + ":rotation", [0.0], [0.0])
	_val_track(a, hpath + ":position", [0.0], [hp]); _val_track(a, hpath + ":rotation", [0.0], [0.0])
	_val_track(a, "Parts:modulate", [0.0], [Color.WHITE]); _val_track(a, "Parts:scale", [0.0], [Vector2.ONE])
	lib.add_animation("RESET", a)
	# idle: loop 2.4 s, gentle bob of the body and a head sway; first key == last key (seamless)
	a = Animation.new(); a.length = 2.4; a.loop_mode = Animation.LOOP_LINEAR
	_val_track(a, mpath + ":position", [0.0, 1.2, 2.4], [mp, mp + Vector2(0, -0.012 * h), mp])
	_val_track(a, hpath + ":rotation", [0.0, 1.2, 2.4], [0.0, 0.05, 0.0])
	lib.add_animation("idle", a)
	# attack: 0.8 s, bone-local lunge to the right, impact event at 0.3 s, ends in the idle pose
	a = Animation.new(); a.length = 0.8
	_val_track(a, mpath + ":position", [0.0, 0.25, 0.35, 0.8], [mp, mp + Vector2(0.1 * h, 0), mp + Vector2(0.12 * h, 0), mp])
	_val_track(a, hpath + ":position", [0.0, 0.25, 0.8], [hp, hp + Vector2(0.14 * h, 0), hp])
	_event_track(a, 0.3, "impact")
	lib.add_animation("attack", a)
	# cast: 1.0 s, head lifts, release event at 0.5 s, ends in the idle pose
	a = Animation.new(); a.length = 1.0
	_val_track(a, hpath + ":position", [0.0, 0.45, 1.0], [hp, hp + Vector2(0, -0.05 * h), hp])
	_val_track(a, hpath + ":rotation", [0.0, 0.45, 1.0], [0.0, -0.3, 0.0])
	_event_track(a, 0.5, "release")
	lib.add_animation("cast", a)
	# hit: 0.35 s recoil, ends in the idle pose
	a = Animation.new(); a.length = 0.35
	_val_track(a, mpath + ":position", [0.0, 0.1, 0.35], [mp, mp + Vector2(-0.05 * h, 0), mp])
	_val_track(a, hpath + ":rotation", [0.0, 0.1, 0.35], [0.0, -0.25, 0.0])
	lib.add_animation("hit", a)
	# faint: 1.0 s, body tips over and holds the last frame
	a = Animation.new(); a.length = 1.0
	_val_track(a, mpath + ":position", [0.0, 1.0], [mp, mp + Vector2(0, 0.1 * h)])
	_val_track(a, mpath + ":rotation", [0.0, 1.0], [0.0, 1.2])
	_val_track(a, hpath + ":rotation", [0.0, 1.0], [0.0, 0.8])
	lib.add_animation("faint", a)
	# capture: 1.0 s, dissolves toward the capsule, ends with modulate.a = 0 (asset_spec §3.2)
	a = Animation.new(); a.length = 1.0
	_val_track(a, "Parts:modulate", [0.0, 1.0], [Color.WHITE, Color(1, 1, 1, 0)])
	_val_track(a, "Parts:scale", [0.0, 1.0], [Vector2.ONE, Vector2(0.4, 0.4)])
	lib.add_animation("capture", a)
	return lib

func _build_tamer(t: Dictionary) -> void:
	var root := Node2D.new(); root.name = "tamer"
	var w: int = t["w"]; var hh: int = t["h"]
	var lib := AnimationLibrary.new()
	for dr in t["dirs"]:
		var grp := Node2D.new(); grp.name = "dir_" + dr; root.add_child(grp); _own(grp, root)
		for layer in t["layers"]:  # z-order back to front: body, outfit, hair (accessory layer is empty in VS-1)
			var sp := Sprite2D.new(); sp.name = layer
			sp.texture = load(BASE + "tamer/%s/%s_%s__%s.png" % [layer, layer, t["layer_id"], dr])
			sp.position = Vector2(0, -hh / 2.0)  # origin = feet centre
			grp.add_child(sp); _own(sp, root)
		grp.visible = (dr == "down")
	for dr in t["dirs"]:
		for clip in ["idle", "walk"]:
			var a := Animation.new()
			a.length = 2.0 if clip == "idle" else 0.6
			a.loop_mode = Animation.LOOP_LINEAR
			for d2 in t["dirs"]:
				_val_track(a, "dir_" + d2 + ":visible", [0.0], [d2 == dr])
			var amp := 1.0 if clip == "idle" else 4.0
			var half: float = a.length / 2.0
			_val_track(a, "dir_" + dr + ":position", [0.0, half, a.length], [Vector2.ZERO, Vector2(0, -amp), Vector2.ZERO])
			lib.add_animation(clip + "_" + dr, a)
	var ap := AnimationPlayer.new(); ap.name = "AnimationPlayer"; root.add_child(ap); _own(ap, root)
	ap.add_animation_library("", lib)
	var ps := PackedScene.new(); ps.pack(root)
	print("saved tamer err=", ResourceSaver.save(ps, BASE + "tamer/tamer__rig.tscn"))
	root.free()
