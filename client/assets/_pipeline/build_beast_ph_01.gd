extends SceneTree
## ART-004 builder for beast_ph_01 (PH_Sprigdeer). Run after slice_beast_ph_01.py and `godot --headless --path client --import`:
##   godot --headless --path client --script res://assets/_pipeline/build_beast_ph_01.gd
## Builds beasts/beast_ph_01/beast_ph_01__rig.tscn per asset_spec §3.1 / §3.2 with hand-authored (code-authored) clips.

const BID := "beast_ph_01"
const DIR := "res://assets/beasts/beast_ph_01/"
const RIG_SCRIPT := "res://assets/beasts/beast_rig.gd"

var P := {}   # part name -> dict from layout

func _init() -> void:
	var L = JSON.parse_string(FileAccess.get_file_as_string("res://assets/_pipeline/layout_beast_ph_01.json"))
	for p in L["parts"]: P[p["name"]] = p
	var root := Node2D.new(); root.name = BID; root.set_script(load(RIG_SCRIPT))
	var skel := Skeleton2D.new(); skel.name = "Skeleton2D"; root.add_child(skel); skel.owner = root
	var rb := Bone2D.new(); rb.name = "root"; rb.rest = Transform2D.IDENTITY; rb.set_autocalculate_length_and_angle(false)
	skel.add_child(rb); rb.owner = root
	var parts := Node2D.new(); parts.name = "Parts"; root.add_child(parts); parts.owner = root
	var atlas: Texture2D = load(L["atlas"])
	var bones := {"root": rb}
	# bones in hierarchy order (parents first); sprites are added in draw order (back to front) afterwards
	for n in ["torso", "head", "crest", "ears", "tail_fan", "front_legs", "hind_legs"]:
		var p: Dictionary = P[n]
		var parent_name: String = p["parent"]
		var pos := _pos(n); var parent_pos := Vector2.ZERO if parent_name == "root" else _pos(parent_name)
		var b := Bone2D.new(); b.name = n; b.position = pos - parent_pos; b.rest = Transform2D(0.0, pos - parent_pos)
		b.set_autocalculate_length_and_angle(false)
		bones[parent_name].add_child(b); b.owner = root; bones[n] = b
		var rt := RemoteTransform2D.new(); rt.name = "RemoteTransform2D"; b.add_child(rt); rt.owner = root
		var depth := String(root.get_path_to(rt)).count("/") + 1
		rt.remote_path = NodePath("../".repeat(depth) + "Parts/" + n)
	var order := ["tail_fan", "hind_legs", "front_legs", "torso", "head", "crest", "ears"]  # back to front
	for n in order:
		var p: Dictionary = P[n]
		var sp := Sprite2D.new(); sp.name = n; sp.texture = atlas; sp.centered = false
		sp.region_enabled = true; sp.region_rect = Rect2(p["ax"], p["ay"], p["w"], p["h"])
		sp.offset = -Vector2(p["pivot"][0], p["pivot"][1]); sp.position = _pos(n)
		parts.add_child(sp); sp.owner = root
	var markers := Node2D.new(); markers.name = "Markers"; root.add_child(markers); markers.owner = root
	for m in [["fx_hit", Vector2(60, -170)], ["fx_cast", _pos("crest") + Vector2(-20, -30)], ["fx_status", _pos("head") + Vector2(0, -75)]]:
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
	# RESET
	var a := Animation.new(); a.length = 0.01
	for n in P:
		_k(a, _path(n) + ":rotation", [0.0], [0.0]); _k(a, _path(n) + ":position", [0.0], [_local(n)]); _k(a, _path(n) + ":scale", [0.0], [Vector2.ONE])
	_k(a, "Parts:modulate", [0.0], [Color.WHITE]); _k(a, "Parts:scale", [0.0], [Vector2.ONE])
	lib.add_animation("RESET", a)
	# idle 2.4 s loop: breathing, weight shift, head sniff, ear flick at ~1.7 s, crest and tail sway
	a = Animation.new(); a.length = 2.4; a.loop_mode = Animation.LOOP_LINEAR
	_mv(a, "torso", [0, 1.2, 2.4], [Vector2.ZERO, Vector2(0, -2.5), Vector2.ZERO])
	_rot(a, "torso", [0, 0.9, 1.8, 2.4], [0.0, 0.012, -0.008, 0.0])
	_rot(a, "head", [0, 0.6, 1.2, 1.8, 2.4], [0.0, 0.04, 0.07, 0.02, 0.0])
	_rot(a, "ears", [0, 1.5, 1.65, 1.8, 2.4], [0.0, 0.0, -0.22, 0.0, 0.0])
	_rot(a, "crest", [0, 0.8, 1.6, 2.4], [0.0, 0.03, -0.025, 0.0])
	_rot(a, "tail_fan", [0, 1.0, 2.0, 2.4], [0.0, 0.05, -0.04, 0.0])
	lib.add_animation("idle", a)
	# attack 0.8 s: crouch, hop forward with a head-butt; "impact" at 0.35 s
	a = Animation.new(); a.length = 0.8
	_mv(a, "torso", [0, 0.2, 0.35, 0.5, 0.8], [Vector2.ZERO, Vector2(-7, 4), Vector2(28, -8), Vector2(12, -2), Vector2.ZERO])
	_rot(a, "torso", [0, 0.2, 0.35, 0.8], [0.0, -0.04, 0.05, 0.0])
	_rot(a, "head", [0, 0.2, 0.35, 0.55, 0.8], [0.0, -0.18, 0.32, 0.1, 0.0])
	_rot(a, "crest", [0, 0.2, 0.35, 0.6, 0.8], [0.0, -0.1, 0.18, -0.06, 0.0])
	_rot(a, "ears", [0, 0.35, 0.8], [0.0, 0.3, 0.0])
	_rot(a, "front_legs", [0, 0.2, 0.35, 0.8], [0.0, 0.12, -0.2, 0.0])
	_rot(a, "hind_legs", [0, 0.2, 0.35, 0.8], [0.0, -0.1, 0.18, 0.0])
	_rot(a, "tail_fan", [0, 0.2, 0.35, 0.8], [0.0, -0.12, 0.2, 0.0])
	_ev(a, 0.35, "impact")
	lib.add_animation("attack", a)
	# cast 1.0 s: head lifts, crest rises and swirls; "release" at 0.5 s
	a = Animation.new(); a.length = 1.0
	_mv(a, "torso", [0, 0.4, 1.0], [Vector2.ZERO, Vector2(0, -4), Vector2.ZERO])
	_rot(a, "head", [0, 0.45, 1.0], [0.0, -0.22, 0.0])
	_rot(a, "crest", [0, 0.2, 0.35, 0.5, 0.7, 1.0], [0.0, 0.08, -0.12, 0.14, -0.06, 0.0])
	_sc(a, "crest", [0, 0.5, 1.0], [Vector2.ONE, Vector2(1.1, 1.1), Vector2.ONE])
	_rot(a, "ears", [0, 0.45, 1.0], [0.0, -0.18, 0.0])
	_rot(a, "tail_fan", [0, 0.5, 1.0], [0.0, 0.12, 0.0])
	_ev(a, 0.5, "release")
	lib.add_animation("cast", a)
	# hit 0.35 s: flinch back, ears flat, crest recoil
	a = Animation.new(); a.length = 0.35
	_mv(a, "torso", [0, 0.1, 0.35], [Vector2.ZERO, Vector2(-9, 1), Vector2.ZERO])
	_rot(a, "torso", [0, 0.1, 0.35], [0.0, -0.05, 0.0])
	_rot(a, "head", [0, 0.1, 0.35], [0.0, -0.22, 0.0])
	_rot(a, "ears", [0, 0.1, 0.35], [0.0, 0.5, 0.0])
	_rot(a, "crest", [0, 0.1, 0.35], [0.0, -0.15, 0.0])
	_rot(a, "tail_fan", [0, 0.1, 0.35], [0.0, 0.18, 0.0])
	lib.add_animation("hit", a)
	# faint 1.0 s: legs fold (squash toward the hip), body lies down, head and leaves droop; holds the last frame
	a = Animation.new(); a.length = 1.0
	_mv(a, "torso", [0, 0.7, 1.0], [Vector2.ZERO, Vector2(-4, 62), Vector2(-4, 70)])
	_rot(a, "torso", [0, 1.0], [0.0, -0.05])
	_sc(a, "front_legs", [0, 1.0], [Vector2.ONE, Vector2(1.0, 0.42)])
	_sc(a, "hind_legs", [0, 1.0], [Vector2.ONE, Vector2(1.0, 0.42)])
	_mv(a, "front_legs", [0, 1.0], [Vector2.ZERO, Vector2(-2, 2)])
	_mv(a, "hind_legs", [0, 1.0], [Vector2.ZERO, Vector2(-4, 2)])
	_rot(a, "head", [0, 1.0], [0.0, 0.55])
	_rot(a, "crest", [0, 1.0], [0.0, 0.3])
	_rot(a, "ears", [0, 1.0], [0.0, 0.5])
	_rot(a, "tail_fan", [0, 1.0], [0.0, 0.35])
	lib.add_animation("faint", a)
	# capture 1.0 s: leaves unspin, whole creature shrinks and dissolves; ends with modulate.a = 0 (asset_spec §3.2)
	a = Animation.new(); a.length = 1.0
	_rot(a, "crest", [0, 0.5, 1.0], [0.0, -0.35, -0.7])
	_rot(a, "tail_fan", [0, 0.5, 1.0], [0.0, 0.2, 0.4])
	_k(a, "Parts:modulate", [0, 0.4, 1.0], [Color.WHITE, Color(1, 1, 1, 0.9), Color(1, 1, 1, 0)])
	_k(a, "Parts:scale", [0, 1.0], [Vector2.ONE, Vector2(0.35, 0.35)])
	lib.add_animation("capture", a)
	return lib
