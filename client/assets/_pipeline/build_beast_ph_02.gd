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
	for n in ["torso", "head", "ears", "tail", "front_legs", "hind_legs"]:
		var p: Dictionary = P[n]
		var parent_name: String = p["parent"]
		var pos := _pos(n); var parent_pos := Vector2.ZERO if parent_name == "root" else _pos(parent_name)
		var b := Bone2D.new(); b.name = n; b.position = pos - parent_pos; b.rest = Transform2D(0.0, pos - parent_pos)
		b.set_autocalculate_length_and_angle(false)
		bones[parent_name].add_child(b); b.owner = root; bones[n] = b
		var rt := RemoteTransform2D.new(); rt.name = "RemoteTransform2D"; b.add_child(rt); rt.owner = root
		var depth := String(root.get_path_to(rt)).count("/") + 1
		rt.remote_path = NodePath("../".repeat(depth) + "Parts/" + n)
	var order := ["tail", "hind_legs", "front_legs", "torso", "head", "ears"]  # back to front
	for n in order:
		var p: Dictionary = P[n]
		var sp := Sprite2D.new(); sp.name = n; sp.texture = atlas; sp.centered = false
		sp.region_enabled = true; sp.region_rect = Rect2(p["ax"], p["ay"], p["w"], p["h"])
		sp.offset = -Vector2(p["pivot"][0], p["pivot"][1]); sp.position = _pos(n)
		parts.add_child(sp); sp.owner = root
	var markers := Node2D.new(); markers.name = "Markers"; root.add_child(markers); markers.owner = root
	for m in [["fx_hit", _pos("torso") + Vector2(150, -70)], ["fx_cast", Vector2(_pos("front_legs").x + 25, -8)], ["fx_status", _pos("head") + Vector2(0, -95)]]:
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
	var T := BeastClipTemplates.new(); T.P = P; T.local_fn = _local; T.path_fn = _path
	return T.make({"body": "torso", "head": "head", "ears": "ears", "tail": "tail", "front": "front_legs", "hind": "hind_legs", "unit": 1.0, "idle_stamp": true})
