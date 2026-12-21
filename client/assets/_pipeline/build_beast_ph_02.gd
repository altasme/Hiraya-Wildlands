extends SceneTree
## ART-004 builder for beast_ph_02 (PH_Sprigdeer). Run after slice_beast_ph_02.py and `godot --headless --path client --import`:
##   godot --headless --path client --script res://assets/_pipeline/build_beast_ph_02.gd
## Builds beasts/beast_ph_02/beast_ph_02__rig.tscn per asset_spec §3.1 / §3.2 with hand-authored (code-authored) clips.

const BID := "beast_ph_02"
const DIR := "res://assets/beasts/beast_ph_02/"
const RIG_SCRIPT := "res://assets/beasts/beast_rig.gd"

var P := {}   # part name -> dict from layout

func _init() -> void:
	var L = JSON.parse_string(FileAccess.get_file_as_string("res://assets/_pipeline/layout_beast_ph_02.json"))
	for p in L["parts"]: P[p["name"]] = p
	var root := Node2D.new(); root.name = BID; root.set_script(load(RIG_SCRIPT))
	var skel := Skeleton2D.new(); skel.name = "Skeleton2D"; root.add_child(skel); skel.owner = root
	var rb := Bone2D.new(); rb.name = "root"; rb.rest = Transform2D.IDENTITY; rb.set_autocalculate_length_and_angle(false)
	skel.add_child(rb); rb.owner = root
	var parts := Node2D.new(); parts.name = "Parts"; root.add_child(parts); parts.owner = root
	var atlas: Texture2D = load(L["atlas"])
	var bones := {"root": rb}
	# bones in hierarchy order (parents first); sprites are added in draw order (back to front) afterwards
	for n in ["torso", "head", "horns", "ears", "shoulder_hump", "tail", "front_legs", "hind_legs"]:
		var p: Dictionary = P[n]
		var parent_name: String = p["parent"]
		var pos := _pos(n); var parent_pos := Vector2.ZERO if parent_name == "root" else _pos(parent_name)
		var b := Bone2D.new(); b.name = n; b.position = pos - parent_pos; b.rest = Transform2D(0.0, pos - parent_pos)
		b.set_autocalculate_length_and_angle(false)
		bones[parent_name].add_child(b); b.owner = root; bones[n] = b
		var rt := RemoteTransform2D.new(); rt.name = "RemoteTransform2D"; b.add_child(rt); rt.owner = root
		var depth := String(root.get_path_to(rt)).count("/") + 1
		rt.remote_path = NodePath("../".repeat(depth) + "Parts/" + n)
	var order := ["tail", "hind_legs", "torso", "front_legs", "shoulder_hump", "head", "ears", "horns"]  # back to front
	for n in order:
		var p: Dictionary = P[n]
		var sp := Sprite2D.new(); sp.name = n; sp.texture = atlas; sp.centered = false
		sp.region_enabled = true; sp.region_rect = Rect2(p["ax"], p["ay"], p["w"], p["h"])
		sp.offset = -Vector2(p["pivot"][0], p["pivot"][1]); sp.position = _pos(n)
		parts.add_child(sp); sp.owner = root
	var markers := Node2D.new(); markers.name = "Markers"; root.add_child(markers); markers.owner = root
	for m in [["fx_hit", _pos("shoulder_hump") + Vector2(10, 30)], ["fx_cast", Vector2(_pos("front_legs").x + 25, -8)], ["fx_status", _pos("head") + Vector2(0, -95)]]:
		var mk := Marker2D.new(); mk.name = m[0]; mk.position = m[1]; markers.add_child(mk); mk.owner = root
	var ap := AnimationPlayer.new(); ap.name = "AnimationPlayer"; root.add_child(ap); ap.owner = root
	ap.add_animation_library("", _clips())
	var ps := PackedScene.new(); ps.pack(root)
	print("saved rig err=", ResourceSaver.save(ps, DIR + BID + "__rig.tscn"))
	root.free()
	quit()

func _pos(n: String) -> Vector2:
	return Vector2(P[n]["pos"][0], P[n]["pos"][1])

func _local(n: String) -> Vector2:
	var par: String = P[n]["parent"]
	return _pos(n) - (Vector2.ZERO if par == "root" else _pos(par))

func _path(n: String) -> String:
	var chain := [n]; var cur: String = n
	while P[cur]["parent"] != "root":
		cur = P[cur]["parent"]; chain.push_front(cur)
	return "Skeleton2D/root/" + "/".join(chain)

func _k(a: Animation, path: String, times: Array, values: Array) -> void:
	var t := a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath(path))
	for i in times.size(): a.track_insert_key(t, times[i], values[i])

func _ev(a: Animation, time: float, name: String) -> void:
	var t := a.add_track(Animation.TYPE_METHOD); a.track_set_path(t, NodePath("."))
	a.track_insert_key(t, time, {"method": &"anim_event", "args": [name]})

# rotation / position / scale helpers (all bone-local; the rig root never moves)
func _rot(a: Animation, n: String, times: Array, vals: Array) -> void: _k(a, _path(n) + ":rotation", times, vals)
func _mv(a: Animation, n: String, times: Array, offs: Array) -> void:
	_k(a, _path(n) + ":position", times, offs.map(func(o): return _local(n) + o))
func _sc(a: Animation, n: String, times: Array, vals: Array) -> void: _k(a, _path(n) + ":scale", times, vals)

func _clips() -> AnimationLibrary:
	var lib := AnimationLibrary.new()
	var a := Animation.new(); a.length = 0.01
	for n in P:
		_k(a, _path(n) + ":rotation", [0.0], [0.0]); _k(a, _path(n) + ":position", [0.0], [_local(n)]); _k(a, _path(n) + ":scale", [0.0], [Vector2.ONE])
	_k(a, "Parts:modulate", [0.0], [Color.WHITE]); _k(a, "Parts:scale", [0.0], [Vector2.ONE])
	lib.add_animation("RESET", a)
	var one := Vector2.ONE
	# idle 2.8 s loop: slow breathing, head and hump settle, tail sway, one hoof stamp at about 2.0 s
	a = Animation.new(); a.length = 2.8; a.loop_mode = Animation.LOOP_LINEAR
	_mv(a, "torso", [0, 1.4, 2.8], [Vector2.ZERO, Vector2(0, -3), Vector2.ZERO])
	_sc(a, "shoulder_hump", [0, 1.4, 2.8], [one, Vector2(1.012, 1.02), one])
	_rot(a, "head", [0, 1.4, 2.8], [0.0, 0.025, 0.0])
	_rot(a, "ears", [0, 1.0, 1.1, 1.2, 2.8], [0.0, 0.0, -0.12, 0.0, 0.0])
	_rot(a, "tail", [0, 0.9, 1.9, 2.8], [0.0, 0.07, -0.05, 0.0])
	_rot(a, "front_legs", [0, 1.8, 1.95, 2.1, 2.8], [0.0, 0.0, -0.09, 0.0, 0.0])
	lib.add_animation("idle", a)
	# attack 0.8 s: head down, short charge (bone-local lunge), "impact" at the horn strike 0.35 s
	a = Animation.new(); a.length = 0.8
	_mv(a, "torso", [0, 0.2, 0.35, 0.55, 0.8], [Vector2.ZERO, Vector2(-14, 4), Vector2(44, 0), Vector2(18, 0), Vector2.ZERO])
	_rot(a, "torso", [0, 0.2, 0.35, 0.8], [0.0, -0.03, 0.04, 0.0])
	_rot(a, "head", [0, 0.2, 0.35, 0.6, 0.8], [0.0, -0.08, 0.34, 0.12, 0.0])
	_rot(a, "front_legs", [0, 0.2, 0.35, 0.8], [0.0, 0.1, -0.12, 0.0])
	_rot(a, "hind_legs", [0, 0.2, 0.35, 0.8], [0.0, -0.08, 0.1, 0.0])
	_rot(a, "tail", [0, 0.35, 0.8], [0.0, 0.2, 0.0])
	_ev(a, 0.35, "impact")
	lib.add_animation("attack", a)
	# cast 1.0 s: rear and stomp; "release" on the stomp at 0.5 s (dust ring is an ENG VFX at fx_cast)
	a = Animation.new(); a.length = 1.0
	_mv(a, "torso", [0, 0.3, 0.5, 1.0], [Vector2.ZERO, Vector2(0, -8), Vector2(0, 5), Vector2.ZERO])
	_rot(a, "front_legs", [0, 0.3, 0.5, 0.65, 1.0], [0.0, -0.2, 0.06, 0.0, 0.0])
	_rot(a, "head", [0, 0.3, 0.5, 1.0], [0.0, -0.1, 0.12, 0.0])
	_sc(a, "shoulder_hump", [0, 0.5, 0.65, 1.0], [one, Vector2(1.0, 0.96), Vector2(1.03, 1.03), one])
	_ev(a, 0.5, "release")
	lib.add_animation("cast", a)
	# hit 0.35 s: shudder, shake mud off
	a = Animation.new(); a.length = 0.35
	_mv(a, "torso", [0, 0.06, 0.12, 0.18, 0.24, 0.35], [Vector2.ZERO, Vector2(-7, 0), Vector2(5, 0), Vector2(-4, 0), Vector2(2, 0), Vector2.ZERO])
	_rot(a, "shoulder_hump", [0, 0.08, 0.16, 0.24, 0.35], [0.0, -0.05, 0.04, -0.02, 0.0])
	_rot(a, "head", [0, 0.1, 0.35], [0.0, -0.1, 0.0])
	_rot(a, "ears", [0, 0.1, 0.35], [0.0, 0.4, 0.0])
	_rot(a, "tail", [0, 0.1, 0.35], [0.0, 0.15, 0.0])
	lib.add_animation("hit", a)
	# faint 1.0 s: kneels, then tips onto its side and stays (last frame held)
	a = Animation.new(); a.length = 1.0
	_sc(a, "front_legs", [0, 0.5, 1.0], [one, Vector2(1.0, 0.55), Vector2(1.0, 0.35)])
	_sc(a, "hind_legs", [0, 0.7, 1.0], [one, Vector2(1.0, 0.75), Vector2(1.0, 0.4)])
	_mv(a, "torso", [0, 0.5, 1.0], [Vector2.ZERO, Vector2(0, 46), Vector2(-6, 92)])
	_rot(a, "torso", [0, 0.5, 1.0], [0.0, 0.0, -0.1])
	_rot(a, "head", [0, 0.5, 1.0], [0.0, 0.2, 0.4])
	_rot(a, "ears", [0, 1.0], [0.0, 0.45])
	_rot(a, "tail", [0, 1.0], [0.0, 0.3])
	lib.add_animation("faint", a)
	# capture 1.0 s: the body crumbles to dust and fades; ends with modulate.a = 0 (asset_spec §3.2)
	a = Animation.new(); a.length = 1.0
	_sc(a, "shoulder_hump", [0, 1.0], [one, Vector2(0.5, 0.5)])
	_rot(a, "head", [0, 1.0], [0.0, 0.3])
	_rot(a, "tail", [0, 1.0], [0.0, 0.5])
	_mv(a, "torso", [0, 1.0], [Vector2.ZERO, Vector2(0, 30)])
	_k(a, "Parts:modulate", [0, 0.4, 1.0], [Color.WHITE, Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)])
	_k(a, "Parts:scale", [0, 1.0], [one, Vector2(0.5, 0.35)])
	lib.add_animation("capture", a)
	return lib
