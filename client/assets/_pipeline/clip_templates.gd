class_name BeastClipTemplates
extends RefCounted
## Shared clip templates for cutout Beasts (ART simplified pipeline, director 2026-12-21; PROPOSED until ENG review).
## One generic implementation of the six asset_spec §3.2 clips, driven by a small per-Beast config so Beasts reuse timing and
## effects without sharing a rig. Config keys (bone names, all optional except body):
##   body, head, ears, tail, front, hind          bone names
##   unit      px scale of motion for the size class (S 360 -> 0.86, M 420 -> 1.0, L 480 -> 1.14)
##   attack    "charge" (body lunges, head dips) | "lunge" ; cast "stomp" | "lift"
##   idle_stamp true to add a front-leg stamp in idle
## Per-Beast hand-tuned tracks go in cfg["extra"]: Callable(anim_name, anim, helpers) -> void, called after the template.
var P: Dictionary
var local_fn: Callable
var path_fn: Callable

func _k(a: Animation, path: String, times: Array, values: Array) -> void:
	var t := a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath(path))
	for i in times.size(): a.track_insert_key(t, times[i], values[i])
func _ev(a: Animation, time: float, name: String) -> void:
	var t := a.add_track(Animation.TYPE_METHOD); a.track_set_path(t, NodePath("."))
	a.track_insert_key(t, time, {"method": &"anim_event", "args": [name]})
func _rot(a: Animation, n: String, ts: Array, vs: Array) -> void:
	if n != "": _k(a, path_fn.call(n) + ":rotation", ts, vs)
func _mv(a: Animation, n: String, ts: Array, offs: Array) -> void:
	if n != "": _k(a, path_fn.call(n) + ":position", ts, offs.map(func(o): return local_fn.call(n) + o))
func _sc(a: Animation, n: String, ts: Array, vs: Array) -> void:
	if n != "": _k(a, path_fn.call(n) + ":scale", ts, vs)

func make(cfg: Dictionary) -> AnimationLibrary:
	var lib := AnimationLibrary.new()
	var u: float = cfg.get("unit", 1.0)
	var b: String = cfg["body"]; var h: String = cfg.get("head", ""); var e: String = cfg.get("ears", ""); var t: String = cfg.get("tail", "")
	var f: String = cfg.get("front", ""); var hi: String = cfg.get("hind", "")
	var one := Vector2.ONE
	var a := Animation.new(); a.length = 0.01
	for n in P:
		_k(a, path_fn.call(n) + ":rotation", [0.0], [0.0]); _k(a, path_fn.call(n) + ":position", [0.0], [local_fn.call(n)]); _k(a, path_fn.call(n) + ":scale", [0.0], [one])
	_k(a, "Parts:modulate", [0.0], [Color.WHITE]); _k(a, "Parts:scale", [0.0], [one])
	lib.add_animation("RESET", a)
	# idle 2.8 s loop: breathing, head settle, tail sway, ear flick, optional stamp
	a = Animation.new(); a.length = 2.8; a.loop_mode = Animation.LOOP_LINEAR
	_mv(a, b, [0, 1.4, 2.8], [Vector2.ZERO, Vector2(0, -3 * u), Vector2.ZERO])
	_rot(a, h, [0, 1.4, 2.8], [0.0, 0.025, 0.0]); _rot(a, e, [0, 1.0, 1.1, 1.2, 2.8], [0.0, 0.0, -0.12, 0.0, 0.0]); _rot(a, t, [0, 0.9, 1.9, 2.8], [0.0, 0.07, -0.05, 0.0])
	if cfg.get("idle_stamp", false): _rot(a, f, [0, 1.8, 1.95, 2.1, 2.8], [0.0, 0.0, -0.09, 0.0, 0.0])
	lib.add_animation("idle", a)
	# attack 0.8 s: windup, lunge, impact at 0.35 s, recover
	a = Animation.new(); a.length = 0.8
	_mv(a, b, [0, 0.2, 0.35, 0.55, 0.8], [Vector2.ZERO, Vector2(-14 * u, 4 * u), Vector2(44 * u, 0), Vector2(18 * u, 0), Vector2.ZERO])
	_rot(a, h, [0, 0.2, 0.35, 0.6, 0.8], [0.0, -0.08, 0.34, 0.12, 0.0]); _rot(a, f, [0, 0.2, 0.35, 0.8], [0.0, 0.1, -0.12, 0.0])
	_rot(a, hi, [0, 0.2, 0.35, 0.8], [0.0, -0.08, 0.1, 0.0]); _rot(a, t, [0, 0.35, 0.8], [0.0, 0.2, 0.0])
	_ev(a, 0.35, "impact"); lib.add_animation("attack", a)
	# cast 1.0 s: rear and stomp, release at 0.5 s
	a = Animation.new(); a.length = 1.0
	_mv(a, b, [0, 0.3, 0.5, 1.0], [Vector2.ZERO, Vector2(0, -8 * u), Vector2(0, 5 * u), Vector2.ZERO])
	_rot(a, f, [0, 0.3, 0.5, 0.65, 1.0], [0.0, -0.2, 0.06, 0.0, 0.0]); _rot(a, h, [0, 0.3, 0.5, 1.0], [0.0, -0.1, 0.12, 0.0])
	_ev(a, 0.5, "release"); lib.add_animation("cast", a)
	# hit 0.35 s: shudder
	a = Animation.new(); a.length = 0.35
	_mv(a, b, [0, 0.06, 0.12, 0.18, 0.24, 0.35], [Vector2.ZERO, Vector2(-7 * u, 0), Vector2(5 * u, 0), Vector2(-4 * u, 0), Vector2(2 * u, 0), Vector2.ZERO])
	_rot(a, h, [0, 0.1, 0.35], [0.0, -0.1, 0.0]); _rot(a, e, [0, 0.1, 0.35], [0.0, 0.4, 0.0]); _rot(a, t, [0, 0.1, 0.35], [0.0, 0.15, 0.0])
	lib.add_animation("hit", a)
	# faint 1.0 s: settle low, droop, hold last frame
	a = Animation.new(); a.length = 1.0
	_mv(a, b, [0, 0.5, 1.0], [Vector2.ZERO, Vector2(0, 40 * u), Vector2(-4 * u, 76 * u)]); _rot(a, b, [0, 1.0], [0.0, -0.08])
	_sc(a, f, [0, 1.0], [one, Vector2(1.0, 0.45)]); _sc(a, hi, [0, 1.0], [one, Vector2(1.0, 0.5)])
	_rot(a, h, [0, 0.5, 1.0], [0.0, 0.2, 0.4]); _rot(a, e, [0, 1.0], [0.0, 0.45]); _rot(a, t, [0, 1.0], [0.0, 0.3])
	lib.add_animation("faint", a)
	# capture 1.0 s: shrink and fade, ends alpha 0
	a = Animation.new(); a.length = 1.0
	_rot(a, h, [0, 1.0], [0.0, 0.3]); _rot(a, t, [0, 1.0], [0.0, 0.5]); _mv(a, b, [0, 1.0], [Vector2.ZERO, Vector2(0, 30 * u)])
	_k(a, "Parts:modulate", [0, 0.4, 1.0], [Color.WHITE, Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)]); _k(a, "Parts:scale", [0, 1.0], [one, Vector2(0.5, 0.35)])
	lib.add_animation("capture", a)
	return lib
