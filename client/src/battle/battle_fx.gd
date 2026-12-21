# Combat presentation for the static-battler prototype (director review: first visual validation milestone).
# Presentation only. It is handed the server's events one at a time, picks effects from the card data (FxCatalog) and the numbers the
# server sent (amount, elementMod), and plays them over the battle screen. It never changes the display model and never computes
# damage, effectiveness or outcomes. Timings and sizes are ART's PROPOSED starting values (documentation/art/combat_vfx_spec.md).
# `speed` multiplies every duration; 0 skips all drawing and only records `trace` (used by tests).
class_name BattleFx
extends RefCounted

const TEX_DIR := "res://assets/vfx/textures/"
const FLASH_SHADER := preload("res://src/battle/hit_flash.gdshader")

var host: Node                    # any node in the tree: owns tweens and timers
var layer: Control                # effects are drawn here (above the stage, inside the shaking root)
var shake_root: Control           # moved for screen shake
var rig_of: Callable              # (uid: String) -> Control or null
var model: BattleEventPlayer
var catalog: FxCatalog
var speed := 1.0
var shake_enabled := true         # accessibility switch (ART/DES open point)
var trace: Array[String] = []     # what was shown, in order: tests assert on this
var live_nodes := 0               # effect nodes alive now
var peak_nodes := 0               # most effect nodes alive at once (performance observation)
var total_spawned := 0
var texts: Array[String] = []     # every text shown to the player, in order (tests check nothing secret ever appears: roll, chance, variance)

signal shown(effect: String)          # emitted as each effect starts (the demo uses it to aim screenshots)

var _ctx: Dictionary = {}         # the card being played: {plan, uid, targets, power}
var _shaking := false
var _tweens: Array[Tween] = []
var _textures: Dictionary = {}

# --- entry point -------------------------------------------------------------------------------

## Shows one event. Call BEFORE the display model applies it (a fainting Beast must still be on screen). Returns when finished.
func play(events: Array, i: int) -> void:
	var e: Dictionary = events[i]
	match e.type:
		"card_used": await _card_used(events, i)
		"damage": await _damage(e)
		"dot": await _dot(e)
		"heal": await _heal(e)
		"status_applied": await _status(e)
		"turn_skipped": await _skipped(e)
		"defend": await _defend(str(e.uid))
		"faint": await _faint(str(e.uid))
		"capture_attempt": await _capture(e)
		"turn_start": _ctx = {}

# --- card use ----------------------------------------------------------------------------------

func _card_used(events: Array, i: int) -> void:
	var e: Dictionary = events[i]
	var uid := str(e.uid)
	var plan := catalog.plan(str(e.cardId))
	var targets: Array[String] = []
	for j in range(i + 1, events.size()):
		var n: Dictionary = events[j]
		if n.type == "damage" and str(n.source) == uid:
			targets.append(str(n.uid))
		elif n.type in ["card_used", "turn_start", "round_start"]:
			break
	var power: int = int(catalog.cards.get(str(e.cardId), {}).get("power", 0))
	_ctx = {"plan": plan, "uid": uid, "targets": targets, "power": power}
	var rig := _rig(uid)
	if rig == null or targets.is_empty():
		return        # support and defensive cards show their effect on the result events
	var accent := FxCatalog.accent(str(plan.element))
	match plan.kind:
		"physical":
			_note("physical_attack")
			await _physical_attack(rig, _rig(targets[0]))
		"elemental":
			_note("elemental_attack:%s%s" % [plan.element, "" if plan.designed else ":generic"])
			if plan.area:
				await _area(rig, targets, str(plan.element), accent)
			elif plan.shape == "swirl" and plan.designed:
				await _swirl_projectile(rig, _rig(targets[0]), accent)
			else:
				await _generic_windup(rig, accent)

func _physical_attack(attacker: Control, target: Control) -> void:
	var dir := _dir(attacker, target)
	var from := _center(attacker)
	var spr := _sprite(attacker)
	_streak(from, _center(target) if target != null else from + Vector2(dir * 200, 0))
	if spr == null or speed <= 0.0:
		return
	var tw := _tween()
	tw.tween_property(spr, "position:x", spr.position.x + dir * 32.0, 0.30 * speed).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(spr, "position:x", spr.position.x, 0.25 * speed).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	await tw.finished

func _generic_windup(attacker: Control, accent: Color) -> void:
	_glow(_center(attacker), accent, 1.0, 0.25)
	await _wait(0.25)

## Flora: a leaf swirl travels from the attacker to the target (ART §3: shape swirl, textures leaf + glow, pollen motes).
func _swirl_projectile(attacker: Control, target: Control, accent: Color) -> void:
	var from := _center(attacker)
	var to := _center(target) if target != null else from + Vector2(300, 0)
	_glow(from, accent, 0.9, 0.25)
	await _wait(0.25)
	if speed <= 0.0 or layer == null:
		return
	var pivot := Node2D.new()
	layer.add_child(pivot)
	_track(pivot)
	pivot.position = _to_layer(from)
	var leaves: Array[Sprite2D] = []
	for k in 4:
		var leaf := _image("vfx_leaf", Vector2.ZERO, accent.lightened(0.15), false, 0.5)
		layer.remove_child(leaf)
		pivot.add_child(leaf)
		leaves.append(leaf)
	var glow := _image("vfx_glow", Vector2.ZERO, accent, true, 0.7)
	layer.remove_child(glow)
	pivot.add_child(glow)
	var tw := _tween().set_parallel(true)
	tw.tween_property(pivot, "position", _to_layer(to), 0.35 * speed).set_ease(Tween.EASE_IN)
	tw.tween_method(func(t: float) -> void:
		for k in leaves.size():
			var a := t * TAU * 1.5 + k * TAU / leaves.size()
			leaves[k].position = Vector2(cos(a), sin(a)) * 22.0
			leaves[k].rotation = a + PI / 2.0, 0.0, 1.0, 0.35 * speed)
	await tw.finished
	_free(pivot)

## Terra / any area card: a ground ring spreads under every target, plus dust (ART §3 Terra, §2 area attack).
func _area(attacker: Control, targets: Array[String], element: String, accent: Color) -> void:
	_glow(_center(attacker), accent, 1.0, 0.25)
	await _wait(0.25)
	var n := 0
	for t in targets:
		var r := _rig(t)
		if r == null:
			continue
		_ground_ring(_feet(r), accent.lightened(0.15) if element == "elem_terra" else accent, 1.0, true, element == "elem_terra")
		if element == "elem_terra":
			_dust(_feet(r), accent.darkened(0.2), 1.0)
		if n < targets.size() - 1:
			await _wait(0.06)
		n += 1
	await _wait(0.2)

# --- results -----------------------------------------------------------------------------------

func _damage(e: Dictionary) -> void:
	var target := _rig(str(e.uid))
	if target == null:
		return
	var mod := int(e.get("elementMod", 100))
	var plan: Dictionary = _ctx.get("plan", {})
	var source := _rig(str(e.get("source", "")))
	var scale := FxCatalog.scale_for(mod)
	var kind := str(plan.get("kind", ""))
	var accent := FxCatalog.accent(str(plan.get("element", "none")))
	var point := _center(target)
	if kind == "elemental" and not bool(plan.get("area", false)):
		_burst(point, accent, _capped(scale * 1.1, target), true)
		_note("elemental_impact:%s" % plan.element)
	elif kind == "elemental":
		_note("elemental_impact:%s:area" % plan.element)
		_burst(point, accent, _capped(scale * 0.8, target), true)
	else:
		_phys_impact(point, scale, int(_ctx.get("power", 0)), _feet(target))
		_note("physical_impact")
	_hit_reaction(target, source, mod)
	var shake := FxCatalog.shake_for(mod, false)
	_shake(shake)
	# The server names the reductions in effect (`guarded`, `defending`). An older server that does not is covered by the target's displayed state.
	var u: Dictionary = model.units.get(str(e.uid), {}) if model != null else {}
	var guarded: bool = bool(e.guarded) if e.has("guarded") else u.get("statuses", []).has("status_guard")
	var defending: bool = bool(e.defending) if e.has("defending") else bool(u.get("defending", false))
	_damage_number(target, int(e.amount), mod, FxCatalog.reduction_note(guarded, defending))
	await _wait(0.28)

## A poison or burn tick. It must not look like an attack (DES C8): no strength tag, a smaller "Name -N" text in the status colour rather
## than a big plain number, and the status's own motes. `damage` is the server's number.
func _dot(e: Dictionary) -> void:
	var target := _rig(str(e.uid))
	if target == null:
		return
	var id := str(e.status)
	var col := FxCatalog.status_color(id)
	_flash(target, col, 0.5)
	_note("dot_tick:%s" % id)
	var c := _center(target)
	for k in 5:
		_mote(c + Vector2(randf_range(-50, 50), randf_range(0, 60)), col, "vfx_speck", 0.7, 0.45, -70.0)
	_float_text(target, "%s −%d" % [FxCatalog.status_label(id), int(e.damage)], FxCatalog.status_text_color(id), 30, 0.9, 0.0, true)
	await _wait(0.3)

func _heal(e: Dictionary) -> void:
	var target := _rig(str(e.uid))
	if target == null:
		return
	_note("heal")
	var c := _center(target)
	for k in 7:
		var p := c + Vector2(randf_range(-60, 60), randf_range(0, 60))
		_mote(p, Color("b9f0c2"), "vfx_spark", 0.8, randf_range(0.2, 0.35), -90.0)
	_float_text(target, "+%d" % int(e.amount), Color("b9f0c2"), 40, 0.8)
	await _wait(0.4)

## A status was applied. The lasting cue is the badge with its turns (BattleScreen); this is the moment of application only.
func _status(e: Dictionary) -> void:
	match str(e.status):
		"status_guard": await _guard(str(e.uid))
		"status_empower": await _empower(str(e.uid))
		_: await _affliction(str(e.uid), str(e.status))

## Poison, Burn, Slow, Stun taking hold: coloured motes plus the status name (text, not colour alone).
func _affliction(uid: String, id: String) -> void:
	var rig := _rig(uid)
	if rig == null:
		return
	_note("status:%s" % id)
	var col := FxCatalog.status_color(id)
	var c := _center(rig)
	for k in 6:
		var up := id != "status_slow"                       # Slow sinks, the others rise
		_mote(c + Vector2(randf_range(-60, 60), randf_range(-30, 50)), col, "vfx_spark" if id == "status_stun" else "vfx_glow", 0.7, 0.25, -90.0 if up else 90.0)
	_float_text(rig, FxCatalog.status_past(id), FxCatalog.status_text_color(id), 26, 0.9, 40.0, true)
	await _wait(0.35)

## The Beast loses its turn (Stun). Shown on its turn as text, so it cannot be missed or mistaken for lag.
func _skipped(e: Dictionary) -> void:
	var rig := _rig(str(e.uid))
	if rig == null:
		return
	_note("turn_skipped:%s" % e.status)
	_float_text(rig, "%s: turn skipped" % FxCatalog.status_past(str(e.status)), FxCatalog.status_text_color(str(e.status)), 32, 1.0, 0.0, true)
	_flash(rig, FxCatalog.status_color(str(e.status)), 0.4)
	await _wait(0.6)

## Defend (CR-12): the Beast braces until its next turn. A low flat ring at its feet and the word, NOT the shield used by Guard.
func _defend(uid: String) -> void:
	var rig := _rig(uid)
	if rig == null:
		return
	_note("defend")
	_ground_ring(_feet(rig), Color("c9d6e0"), 0.9)
	_float_text(rig, "Defend", Color("c9d6e0"), 28, 0.9, 30.0)
	await _wait(0.4)

func _guard(uid: String) -> void:
	var rig := _rig(uid)
	if rig == null:
		return
	_note("guard")
	_float_text(rig, "Guard", Color("f3d98a"), 28, 0.9, 30.0)
	var s := _image("vfx_shield", _center(rig), Color("f3d98a"), false, 1.6)
	if s != null:
		s.modulate.a = 0.0
		var tw := _tween()
		tw.tween_property(s, "modulate:a", 0.85, 0.15 * speed)
		tw.tween_interval(0.5 * speed)
		tw.tween_property(s, "modulate:a", 0.0, 0.15 * speed)
		tw.finished.connect(func() -> void: _free(s))
	await _wait(0.4)

func _empower(uid: String) -> void:
	var rig := _rig(uid)
	if rig == null:
		return
	_note("empower")
	_float_text(rig, "Empower", Color("f6a85a"), 28, 0.9, 30.0)      # the lasting cue is the badge with its turns, not this flash
	var c := _feet(rig)
	for k in 5:
		_mote(c + Vector2(randf_range(-70, 70), -randf_range(0, 80)), Color("f6dc8a"), "vfx_glow", 0.8, 0.25, -120.0)
	await _wait(0.4)

## A Beast faints (DES C6/C7). "Defeat" is only for the Tamer losing. A foe or wild Beast fades out; one of the player's Beasts sinks and
## greys but stays visible (the party panel keeps it, dimmed): it is not lost, only at 0 HP until recovered.
func _faint(uid: String) -> void:
	var rig := _rig(uid)
	var spr := _sprite(rig)
	_note("faint")
	if rig == null:
		return
	var mine: bool = model != null and model.units.has(uid) and model.units[uid].side == "player"
	_shake(FxCatalog.shake_for(100, true))
	_float_text(rig, "Fainted", Color("d8d8d8"), 30, 1.0)
	if not mine:
		_dust(_feet(rig), Color("a58a6a"), 1.3)
	if spr != null and speed > 0.0:
		var tw := _tween().set_parallel(true)
		tw.tween_property(spr, "modulate", Color(0.45, 0.45, 0.5, 0.85 if mine else 0.0), 0.8 * speed).set_ease(Tween.EASE_IN)
		tw.tween_property(spr, "position:y", spr.position.y + (14.0 if mine else 26.0), 0.8 * speed)
		await tw.finished
		spr.modulate = Color.WHITE
		spr.position.y -= 14.0 if mine else 26.0
	await _wait(0.0)

## Capture. NO capture device is drawn (Q-V1 is open; DES: "Capsule activated"). One beat for both outcomes (CR-16.3, single roll): the
## same constant build-up of light motes converging on the target, THEN the reveal. Nothing before the reveal hints at the result and
## nothing is counted or wobbled. Failure: a ring and "It broke free!". Success: the Beast is drawn in and "Captured!"; the other wild
## Beasts leave (CR-16.4), never as a faint.
func _capture(e: Dictionary) -> void:
	var rig := _rig(str(e.target))
	if rig == null:
		return
	var spr := _sprite(rig)
	var c := _center(rig)
	_note("capture:activate")
	_float_text(rig, "Capsule activated", Color("f3e7cf"), 24, 1.0, -40.0)
	for k in 10:
		var a := randf() * TAU
		var start := c + Vector2(cos(a), sin(a)) * randf_range(70, 130)
		_mote_to(start, c, Color("f6dc8a") if k % 2 == 0 else Color.WHITE, "vfx_glow" if k % 2 == 0 else "vfx_spark", 0.6, 0.22)
	await _wait(0.65)                       # constant build-up: the same for success and failure
	if bool(e.success):
		_note("capture:success")
		_float_text(rig, "Captured!", Color("f6dc8a"), 40, 1.1)
		var leavers := _wild_others(str(e.target))
		for l in leavers:
			_note("wild_leaves:%s" % l)
		if spr != null and speed > 0.0:
			var base := spr.scale
			var tw := _tween().set_parallel(true)
			tw.tween_property(spr, "scale", base * 0.4, 0.8 * speed).set_ease(Tween.EASE_IN)
			tw.tween_property(spr, "position:y", spr.position.y - float(_height(spr)) * 0.3, 0.8 * speed)
			tw.tween_property(spr, "modulate:a", 0.0, 0.8 * speed).set_delay(0.2 * speed)
			var back: Array = []
			for l in leavers:
				var ls := _sprite(_rig(l))
				if ls == null:
					continue
				back.append([ls, ls.position.x])
				tw.tween_property(ls, "position:x", ls.position.x + 160.0, 0.9 * speed).set_ease(Tween.EASE_IN)      # they retreat away from the player
				tw.tween_property(ls, "modulate:a", 0.0, 0.7 * speed).set_delay(0.2 * speed)
			await tw.finished
			spr.scale = base
			spr.position.y += float(_height(spr)) * 0.3
			spr.modulate.a = 1.0
			for b in back:
				b[0].position.x = b[1]
				b[0].modulate.a = 1.0
		await _wait(0.0)
	else:
		_note("capture:fail")
		_ground_ring(c, Color("f3e7cf"), 0.8, false)
		_float_text(rig, "It broke free!", Color("f3e7cf"), 34, 1.0)
		await _wait(0.5)

## Other Beasts of the target's side still on the field: they leave when a capture succeeds (they are not fainted and give no EXP).
func _wild_others(target_uid: String) -> Array[String]:
	var out: Array[String] = []
	if model == null or not model.units.has(target_uid):
		return out
	var side: String = model.units[target_uid].side
	for r in BattleEventPlayer.ROWS:
		var uid: String = model.rows[side][r]
		if uid != "" and uid != target_uid and not bool(model.units[uid].fainted):
			out.append(uid)
	return out

# --- building blocks -----------------------------------------------------------------------------

func _phys_impact(point: Vector2, scale: float, power: int, feet: Vector2) -> void:
	var band := 0 if power < 8 else (1 if power < 12 else 2)
	_burst(point, FxCatalog.PHYSICAL_TINT, scale * (0.7 + 0.15 * band), true)
	for k in 3 + band:
		_mote(point, Color("d9c7a0"), "vfx_speck", 0.35, 0.5, 0.0, Vector2(randf_range(-110, 110), randf_range(-120, -20)))
	if band == 2:
		_dust(feet, Color("c9b79a"), scale)

func _hit_reaction(target: Control, source: Control, mod: int) -> void:
	_flash(target, Color.WHITE, 0.4 + 0.3 * float(FxCatalog.strength(mod) == "strong"))
	var spr := _sprite(target)
	if spr == null or speed <= 0.0:
		return
	var away := -_dir(target, source) if source != null else 1.0
	var tw := _tween()
	tw.tween_property(spr, "position:x", spr.position.x + away * 8.0, 0.06 * speed)
	tw.tween_property(spr, "position:x", spr.position.x, 0.12 * speed)

func _flash(rig: Control, color: Color, _length: float) -> void:
	_note("hit_flash")
	var spr := _sprite(rig)
	if spr == null or speed <= 0.0:
		return
	var m := spr.material as ShaderMaterial
	if m == null:
		return
	m.set_shader_parameter("flash_color", color)
	var tw := _tween()
	tw.tween_method(func(v: float) -> void: m.set_shader_parameter("flash", v), 0.9, 0.0, 0.10 * speed)

func _shake(p: Dictionary) -> void:
	_note("shake:%s" % p.label)
	if not shake_enabled or speed <= 0.0 or _shaking or shake_root == null:
		return
	_shaking = true
	var amp: float = p.amp
	var tw := _tween()
	var steps := 6
	for k in steps:
		var f := 1.0 - float(k) / steps
		tw.tween_property(shake_root, "position", Vector2(randf_range(-1, 1), randf_range(-1, 1)) * amp * f, float(p.time) * speed / steps)
	tw.tween_property(shake_root, "position", Vector2.ZERO, 0.01)
	tw.finished.connect(func() -> void: _shaking = false)

func _damage_number(rig: Control, amount: int, mod: int, reduction := "") -> void:
	_note("damage_number:%d:%d" % [amount, mod])
	var strength := FxCatalog.strength(mod)
	var size := 56 if strength == "strong" else (34 if strength == "resisted" else 44)
	var color := Color("fff0b0") if strength == "strong" else (Color("c8c8c8") if strength == "resisted" else Color("f3e7cf"))
	_float_text(rig, str(amount), color, size, 0.7)
	var y := 78.0
	var tag := FxCatalog.strength_tag(mod)
	if tag != "":
		_float_text(rig, tag, color, 22, 0.9, y)
		y += 26.0
	if reduction != "":
		_note("reduction_note:%s" % reduction)
		_float_text(rig, reduction, Color("c9d6e0"), 20, 0.9, y)

func _float_text(rig: Control, text: String, color: Color, size: int, life: float, y_off := 0.0, plate := false) -> void:
	texts.append(text)
	if speed <= 0.0 or layer == null:
		return
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color("2b2118"))
	l.add_theme_constant_override("outline_size", 8)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if plate:                                   # dark plate behind status text: readable on brown or pale fur alike
		var box := StyleBoxFlat.new()
		box.bg_color = FxCatalog.TEXT_PLATE
		box.set_corner_radius_all(8)
		box.content_margin_left = 10
		box.content_margin_right = 10
		box.content_margin_top = 2
		box.content_margin_bottom = 2
		l.add_theme_stylebox_override("normal", box)
	layer.add_child(l)
	_track(l)
	l.reset_size()
	var p := _to_layer(_center(rig)) - Vector2(l.size.x / 2.0, 70.0 - y_off)
	l.position = p
	var tw := _tween().set_parallel(true)
	tw.tween_property(l, "position:y", p.y - 40.0, life * speed).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, 0.3 * speed).set_delay(maxf(0.0, life - 0.3) * speed)
	tw.finished.connect(func() -> void: _free(l))

func _burst(at: Vector2, tint: Color, scale: float, additive: bool) -> void:
	var s := _image("vfx_burst", at, tint, additive, scale * 0.9)
	if s == null:
		return
	s.modulate.a = 0.0
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "scale", s.scale * 1.5, 0.20 * speed).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "modulate:a", 0.95, 0.04 * speed)
	tw.tween_property(s, "modulate:a", 0.0, 0.16 * speed).set_delay(0.04 * speed)
	tw.finished.connect(func() -> void: _free(s))

func _glow(at: Vector2, tint: Color, scale: float, life: float) -> void:
	_note("windup")
	var s := _image("vfx_glow", at, tint, true, scale * 0.3)
	if s == null:
		return
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "scale", Vector2.ONE * scale * 1.1, life * speed)
	tw.tween_property(s, "modulate:a", 0.0, life * speed).set_delay(life * 0.5 * speed)
	tw.finished.connect(func() -> void: _free(s))

func _streak(from: Vector2, to: Vector2) -> void:
	_note("streak")
	var mid := (from + to) / 2.0
	var s := _image("vfx_streak", mid, FxCatalog.PHYSICAL_TINT, true, 1.0)
	if s == null:
		return
	s.rotation = (to - from).angle()
	s.scale = Vector2(maxf(0.5, from.distance_to(to) / 256.0), 1.0)
	var tw := _tween()
	tw.tween_property(s, "modulate:a", 0.0, 0.25 * speed).from(0.9)
	tw.finished.connect(func() -> void: _free(s))

## ART R-ART-012(e): an elemental burst never grows past about 70% of the target's height at its biggest, so a Strong hit stays readable
## around the Beast instead of hiding it. Presentation only; `scale` came from the server's `elementMod`.
func _capped(scale: float, target: Control) -> float:
	var spr := _sprite(target)
	var tex := _tex("vfx_burst")
	if spr == null or tex == null:
		return scale
	return minf(scale, 0.7 * _height(spr) / (float(tex.get_height()) * 0.9 * 1.5))

## `ground` = ART's Terra ring (`vfx_ringground`, R-ART-012a): normal blend, with its own dark outline and bright rim so it reads on dark and
## light ground. Other rings (Defend, capture failure) keep the soft additive `vfx_ring`.
func _ground_ring(at: Vector2, tint: Color, scale: float, flat := true, ground := false) -> void:
	_note("ring:ground" if ground else "ring")
	var s := _image("vfx_ringground" if ground else "vfx_ring", at, tint if ground else tint.lightened(0.25), not ground, (0.4 if ground else 0.3) * scale)
	if s == null:
		return
	if flat:
		s.scale.y *= 0.45 if ground else 0.35        # seen on the ground, not facing the camera
	var end := Vector2(1.3 * scale, 0.5 * scale) if ground else Vector2(2.1 * scale, (0.7 if flat else 1.6) * scale)
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "scale", end, 0.5 * speed).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "modulate:a", 0.0, 0.5 * speed).from(1.0)
	tw.finished.connect(func() -> void: _free(s))

func _dust(at: Vector2, tint: Color, scale: float) -> void:
	_note("dust")
	var s := _image("vfx_dust", at - Vector2(0, 14), tint, false, 0.5 * scale)
	if s == null:
		return
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "scale", s.scale * 1.8, 0.6 * speed).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "position:y", s.position.y - 26.0, 0.6 * speed)
	tw.tween_property(s, "modulate:a", 0.0, 0.6 * speed).from(0.8)
	tw.finished.connect(func() -> void: _free(s))

## A small sprite that drifts (px/s `drift_y`, or a free `velocity`) and fades.
func _mote(at: Vector2, tint: Color, tex: String, life: float, scale: float, drift_y := 0.0, velocity := Vector2.ZERO) -> void:
	var s := _image(tex, at, tint, tex != "vfx_speck", scale)
	if s == null:
		return
	var v := velocity if velocity != Vector2.ZERO else Vector2(0, drift_y)
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "position", s.position + v * life * speed, life * speed)
	tw.tween_property(s, "modulate:a", 0.0, life * speed).from(0.9)
	tw.finished.connect(func() -> void: _free(s))

func _mote_to(from: Vector2, to: Vector2, tint: Color, tex: String, life: float, scale: float) -> void:
	var s := _image(tex, from, tint, true, scale)
	if s == null:
		return
	var tw := _tween().set_parallel(true)
	tw.tween_property(s, "position", _to_layer(to), life * speed).set_ease(Tween.EASE_IN)
	tw.tween_property(s, "modulate:a", 0.0, 0.2 * speed).set_delay(maxf(0.0, life - 0.2) * speed)
	tw.finished.connect(func() -> void: _free(s))

func _note(what: String) -> void:
	trace.append(what)
	shown.emit(what)

func _tween() -> Tween:
	_tweens = _tweens.filter(func(t: Tween) -> bool: return t.is_valid())
	var t := host.create_tween()
	_tweens.append(t)
	return t

## Stops everything now (a server snapshot arrived, or the screen is leaving): running tweens jump to their end so their waiters resume,
## effect nodes are removed, and every Beast sprite and the shake root go back to rest.
func finish_all() -> void:
	for t in _tweens:
		if t.is_valid() and t.is_running():
			t.custom_step(100.0)
	_tweens.clear()
	if layer != null and is_instance_valid(layer):
		for c in layer.get_children():
			layer.remove_child(c)
			c.queue_free()
	live_nodes = 0
	_shaking = false
	_ctx = {}
	if shake_root != null and is_instance_valid(shake_root):
		shake_root.position = Vector2.ZERO
	if rig_of.is_valid() and model != null:
		for uid in model.units:
			var spr := _sprite(_rig(uid))
			if spr != null:
				spr.position = Vector2.ZERO
				spr.modulate = Color.WHITE
				var m := spr.material as ShaderMaterial
				if m != null:
					m.set_shader_parameter("flash", 0.0)

# --- plumbing ----------------------------------------------------------------------------------

func _tex(name: String) -> Texture2D:
	if not _textures.has(name):
		var path := TEX_DIR + name + ".png"
		_textures[name] = load(path) if ResourceLoader.exists(path) else null
	return _textures[name]

## Creates one effect sprite in the layer at a GLOBAL position. Returns null when drawing is off.
func _image(tex_name: String, global_pos: Vector2, tint: Color, additive: bool, scale: float) -> Sprite2D:
	if speed <= 0.0 or layer == null or not is_instance_valid(layer):
		return null
	var t := _tex(tex_name)
	if t == null:
		return null
	var s := Sprite2D.new()
	s.texture = t
	s.modulate = tint
	s.scale = Vector2.ONE * scale
	s.position = _to_layer(global_pos)
	if additive:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		s.material = m
	layer.add_child(s)
	_track(s)
	return s

func _track(n: Node) -> void:
	live_nodes += 1
	total_spawned += 1
	peak_nodes = maxi(peak_nodes, live_nodes)

func _free(n: Node) -> void:
	var count := 1
	if is_instance_valid(n):
		count += n.get_child_count()        # a pivot carries its children (the swirl's leaves)
		n.queue_free()
	live_nodes = maxi(0, live_nodes - count)

func _wait(sec: float) -> void:
	if speed <= 0.0 or sec <= 0.0 or host == null or not host.is_inside_tree():
		return
	await host.get_tree().create_timer(sec * speed).timeout

func _rig(uid: String) -> Control:
	if uid == "" or not rig_of.is_valid():
		return null
	var r: Variant = rig_of.call(uid)
	return r if r is Control and is_instance_valid(r) else null

func _sprite(rig: Control) -> Sprite2D:
	return rig.find_child("Sprite", true, false) as Sprite2D if rig != null else null

func _height(spr: Sprite2D) -> float:
	return spr.texture.get_height() * absf(spr.scale.y) if spr != null and spr.texture != null else 0.0

func _feet(rig: Control) -> Vector2:
	var a := rig.find_child("Anchor", true, false) as Node2D
	if a != null:
		return a.global_position
	return rig.global_position + Vector2(rig.size.x / 2.0, rig.size.y)

func _center(rig: Control) -> Vector2:
	if rig == null:
		return Vector2.ZERO
	var spr := _sprite(rig)
	var h := _height(spr) if spr != null else rig.size.y * 0.5
	return _feet(rig) - Vector2(0, h / 2.0)

## +1 when the other Beast is to the right, -1 to the left.
func _dir(from: Control, to: Control) -> float:
	if from == null or to == null:
		return 1.0
	return 1.0 if _feet(to).x >= _feet(from).x else -1.0

func _to_layer(global_pos: Vector2) -> Vector2:
	if layer == null:
		return global_pos
	return layer.get_global_transform().affine_inverse() * global_pos
