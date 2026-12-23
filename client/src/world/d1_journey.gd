# ENG D1 Godot journey driver (director, 2026-12-23). Review aid: plays the nine D1 steps, or one negative case, with the REAL Godot client (Boot, StarterScreen,
# WorldScene, the pre-battle confirmation, BattleScreen, ResultPanel, Collection and Tamer Center screens, the objective line) against a REAL local server
# (API + realtime + Postgres), started by tools/d1_godot_journey.sh. Nothing is mocked: every move, battle command, taming, party change and recovery goes
# through the client's own handlers and the server answers. It is a scripted player, NOT a human playthrough.
#
# What the driver itself decides (a scripted player's policy, ported from the server bot in server/tests/d1_full_loop.test.ts): which tiles to walk, which action
# to press, when to throw a capsule, when to flee, when to rest. What it calls directly instead of through a screen: equip cards and save a formation order
# (api.equip_cards / api.save_formation; no equipment screen exists yet), and the NPC / POI interact calls (the same functions the Interact buttons call).
# Env: HIRAYA_D1_MODE (journey | negative), HIRAYA_D1_LABEL, HIRAYA_D1_STARTER, HIRAYA_D1_EMAIL / HIRAYA_D1_PASSWORD, HIRAYA_D1_NEG (l10 | l4 | l5) and
# HIRAYA_D1_PERM (0-5, the formation order) for negatives, HIRAYA_D1_DATA (the repo data dir), HIRAYA_D1_OUT (report and frames), HIRAYA_API_URL / HIRAYA_WS_URL.
# Output: "J ..." lines on stdout, <OUT>/<label>.jsonl (one JSON object per event), <OUT>/<label>_frames/*.jpg (time-lapse frames), <OUT>/<label>_shots/*.png.
extends Control

const SPEED := 0.05                      # BattleScreen.speed_scale: playback of battle events is shortened; server timing (steps, recovery) is real time
const FRAME_EVERY_S := 3.0
const LANE_Y := 36
const CENTER_DOOR := Vector2i(45, 51)
const WARDEN_STAND := Vector2i(48, 27)
const HOLLOW := Vector2i(48, 4)
const MAX_FOREST_ENCOUNTERS := 140
const DIR_NAMES := {Vector2i(0, -1): "up", Vector2i(0, 1): "down", Vector2i(-1, 0): "left", Vector2i(1, 0): "right"}

var session: Node
var api: ApiClient
var boot: Control
var world: WorldScene
var label := "run"
var out_dir := ""
var data_dir := ""
var failures := 0
var blocked := ""                        # set when the journey cannot continue (a finding, not a driver crash)
var _log_file: FileAccess
var _frame_clock := 0.0
var _frames := 0
var _shots := 0
var region: Dictionary = {}
var npc_data: Dictionary = {}
var card_power: Dictionary = {}
var counters := {"steps": 0, "commands": 0, "battles": 0, "wild": 0, "capsules": 0, "recoveries": 0, "potions": 0}
var resolved: Array = []                 # {level, species, outcome} of each resolved wild encounter
var captured := 0
var guided_done := false
var resting := false
var t0_ms := Time.get_ticks_msec()
var panel_checks := 0
var caps := 99                           # Essence Capsules left, as the last battle snapshot reported (no client API lists inventory); the kit itself is checked from the database by the runner
var _last_handled := ""

# ---- entry --------------------------------------------------------------------------------------------------------------------------------

func _ready() -> void:
	label = OS.get_environment("HIRAYA_D1_LABEL") if OS.get_environment("HIRAYA_D1_LABEL") != "" else "run"
	out_dir = OS.get_environment("HIRAYA_D1_OUT")
	data_dir = OS.get_environment("HIRAYA_D1_DATA")
	DirAccess.make_dir_recursive_absolute("%s/%s_frames" % [out_dir, label])
	DirAccess.make_dir_recursive_absolute("%s/%s_shots" % [out_dir, label])
	_log_file = FileAccess.open("%s/%s.jsonl" % [out_dir, label], FileAccess.WRITE)
	_load_data()
	session = get_node("/root/Session")
	api = session.api
	var mode := OS.get_environment("HIRAYA_D1_MODE")
	_event("start", {"mode": mode, "godot": Engine.get_version_info().string, "starter": OS.get_environment("HIRAYA_D1_STARTER"), "neg": OS.get_environment("HIRAYA_D1_NEG"), "perm": OS.get_environment("HIRAYA_D1_PERM")})
	if mode == "negative":
		await _negative()
	else:
		await _journey()
	_event("end", {"failures": failures, "blocked": blocked, "totals": counters, "wall_seconds": (Time.get_ticks_msec() - t0_ms) / 1000})
	print("J RESULT label=%s failures=%d blocked='%s'" % [label, failures, blocked])
	_log_file.close()
	get_tree().quit(1 if failures > 0 else 0)

func _process(dt: float) -> void:
	_frame_clock += dt
	if _frame_clock >= FRAME_EVERY_S:
		_frame_clock = 0.0
		_frame()

func _frame() -> void:
	var img := get_viewport().get_texture().get_image()
	if img == null:
		return
	img.resize(640, 360, Image.INTERPOLATE_BILINEAR)
	_frames += 1
	img.save_jpg("%s/%s_frames/%05d.jpg" % [out_dir, label, _frames], 0.7)

func _shot(what: String) -> void:
	for i in 3:
		await get_tree().process_frame
	_shots += 1
	get_viewport().get_texture().get_image().save_png("%s/%s_shots/%02d_%s.png" % [out_dir, label, _shots, what])

func _event(kind: String, d: Dictionary) -> void:
	d["event"] = kind
	d["t"] = (Time.get_ticks_msec() - t0_ms) / 1000
	_log_file.store_line(JSON.stringify(d))
	_log_file.flush()
	print("J %s %s" % [kind, JSON.stringify(d)])

func _check(what: String, ok: bool, extra := "") -> void:
	_event("pass" if ok else "FAIL", {"check": what, "info": extra})
	if not ok:
		failures += 1

func _load_data() -> void:
	region = _json("%s/regions/region_ph_01.json" % data_dir)
	for id in ["npc_ph_01", "npc_ph_02", "npc_ph_03", "npc_ph_04"]:
		npc_data[id] = _json("%s/npcs/%s.json" % [data_dir, id])
	var d := DirAccess.open("%s/cards" % data_dir)
	for f in d.get_files():
		var c := _json("%s/cards/%s" % [data_dir, f])
		card_power[str(c.get("id", ""))] = int(c.get("power", 0))

func _json(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("cannot read " + path)
		return {}
	return JSON.parse_string(f.get_as_text())

func _wait(cond: Callable, seconds: float) -> bool:
	var t := 0.0
	while t < seconds:
		if cond.call():
			return true
		await get_tree().process_frame
		t += get_process_delta_time()
	return cond.call()

func _pause(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout

func _block(step: int, reason: String) -> void:
	blocked = "step %d: %s" % [step, reason]
	_event("BLOCKED", {"step": step, "reason": reason})

# ---- server reads (the client's own API) ----------------------------------------------------------------------------------------------

func _beasts() -> Array:
	var r: Dictionary = await api.beasts()
	return r.data.beasts if r.ok else []

func _tamed() -> Array:
	return (await _beasts()).filter(func(b: Dictionary) -> bool: return str(b.state) == "tamed")

func _items() -> Dictionary:
	var out := {}
	var r: Dictionary = await api.recovery_center()
	if r.ok:
		for it: Dictionary in r.data.center.items:
			out[str(it.itemId)] = int(it.qty)
	return out

func _flag_warden() -> bool:
	for n: Dictionary in world.snapshot.get("npcs", []):
		if str(n.id) == "npc_ph_04":
			return str(n.get("reason", "")) == "done"
	return false

func _equip_all() -> void:
	for b: Dictionary in await _tamed():
		var want: Array = (b.unlockedCards as Array).slice(0, 4)
		if want != b.equippedCards:
			var r: Dictionary = await api.equip_cards(str(b.id), want)
			if not r.ok:
				_event("equip_refused", {"beast": b.id, "code": r.get("code", "")})

# ---- routing (the region data decides what is walkable, like the server's step check) ----------------------------------------------------

static func _in_rect(r: Array, x: int, y: int) -> bool:
	return x >= int(r[0]) and y >= int(r[1]) and x < int(r[0]) + int(r[2]) and y < int(r[1]) + int(r[3])

func _walkable(x: int, y: int, gate_open: bool) -> bool:
	var size: Array = region.size
	if x < 0 or y < 0 or x >= int(size[0]) or y >= int(size[1]):
		return false
	for r: Array in region.blocked:
		if _in_rect(r, x, y):
			return false
	for g: Dictionary in region.gates:
		if not gate_open and _in_rect(g.rect, x, y):
			return false
	for n: Dictionary in world.snapshot.get("npcs", []):
		if int(n.x) == x and int(n.y) == y:
			return false
	return true

func _sight_tiles() -> Dictionary:
	var out := {}
	for id in npc_data:
		var n: Dictionary = npc_data[id]
		if not bool(n.get("challenges_on_sight", false)):
			continue
		var rng := int(n.get("sight_range", 5))
		var d: Vector2i = {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}[str(n.facing)]
		for k in range(1, rng + 2):
			for w in range(-(ceili(k / 2.0) + 1), ceili(k / 2.0) + 2):
				var t := Vector2i(int(n.pos[0]), int(n.pos[1])) + d * k + (Vector2i(w, 0) if d.x == 0 else Vector2i(0, w))
				out[t] = true
	return out

func _route(to: Vector2i, avoid_sight := true) -> Array:
	var here := world.pos
	var gate_open := _flag_warden()
	var avoid := _sight_tiles() if avoid_sight else {}
	if avoid.has(here):
		avoid = {}
	var prev := {here: null}
	var queue: Array[Vector2i] = [here]
	var head := 0
	while head < queue.size():
		var c := queue[head]
		head += 1
		if c == to:
			break
		for d: Vector2i in DIR_NAMES:
			var n := c + d
			if prev.has(n) or (avoid.has(n) and n != to) or not _walkable(n.x, n.y, gate_open):
				continue
			prev[n] = c
			queue.append(n)
	if not prev.has(to):
		return []
	var path: Array = []
	var cur: Variant = to
	while cur != null and cur != here:
		path.push_front(cur)
		cur = prev[cur]
	return path

## One real step through WorldScene.step, retried up to three times when the client ignored it (a screen still closing, a request in flight): a player presses the key again.
## Returns "moved" | "encounter" | "stalled".
func _step_to(t: Vector2i) -> String:
	var r := await _step_once(t)
	for attempt in 3:
		if r != "stalled":
			break
		_event("step_retry", {"to": str(t), "at": str(world.pos), "locked": world._locked(), "stepping": world._stepping, "battle": world._battle != null, "result": world._result != null, "collection": world._collection != null, "center": world._center != null, "flow_screen": world.flow != null and world.flow.screen != null})
		await _pause(1.0)
		r = await _step_once(t)
	return r

func _step_once(t: Vector2i) -> String:
	var dir: String = DIR_NAMES.get(t - world.pos, "")
	if dir == "":
		return "stalled"
	await _wait(func() -> bool: return Time.get_ticks_msec() - world._last_send_ms >= 300, 2.0)
	world.step(dir)
	counters.steps += 1
	var t_start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t_start < 5000:
		await get_tree().process_frame
		if world.flow.screen != null or world._battle != null or (world.flow.battle_id != "" and world.flow.battle_id != _last_handled):
			return "encounter"
		if world.pos == t and not world._stepping:
			return "moved"
		if not world._stepping and world.pos != t and Time.get_ticks_msec() - t_start > 600:
			return "stalled"
	return "stalled"

## Walks a route; an encounter on the way is fought, then the route is recomputed.
func _travel(to: Vector2i, avoid_sight := true) -> void:
	for guard in 400:
		var path := _route(to, avoid_sight)
		if world.pos == to:
			return
		if path.is_empty():
			_check("route to %s" % to, false, "no route from %s" % world.pos)
			return
		var interrupted := false
		for p: Vector2i in path:
			var r := await _step_to(p)
			if r == "moved":
				continue
			if r == "encounter":
				await _handle_encounter()
				if not resting:
					await _ensure_healthy()
				interrupted = true
				break
			_check("step to %s" % p, false, "result %s at %s status '%s'" % [r, world.pos, (world.find_child("Status", true, false) as Label).text])
			return
		if not interrupted:
			return

# ---- encounters and battles --------------------------------------------------------------------------------------------------------------

## The confirmation is open (or the battle already runs): press Fight, play the battle, press Continue on both result views. Returns the outcome.
func _handle_encounter(opts := {}) -> String:
	await _wait(func() -> bool: return world.flow.screen != null or world._battle != null, 8.0)
	var kind := str(world.flow.kind_last)
	_last_handled = world.flow.battle_id
	var preview := ""
	if world.flow.screen != null:
		var pv := world.flow.screen.find_child("EnemyPreview", true, false)
		if pv != null:
			for l in pv.find_children("*", "Label", true, false):
				preview += (l as Label).text + "|"
		var fight := world.flow.screen.find_child("Fight", true, false) as Button
		fight.pressed.emit()
	if not await _wait(func() -> bool: return world._battle != null, 10.0):
		_check("Fight starts the battle", false)
		return "none"
	var b: BattleScreen = world._battle
	b.speed_scale = SPEED
	await _wait(func() -> bool: return b.model.units.values().any(func(u: Dictionary) -> bool: return u.side == "enemy"), 5.0)
	var enemy_level := 0
	var enemy_species := ""
	for uid in b.model.units:
		if b.model.units[uid].side == "enemy":
			enemy_level = int(b.model.units[uid].level)
			enemy_species = str(b.model.units[uid].species)
	var before := await _beasts()
	if kind == "wild" and opts.is_empty():
		var owned_species := {}
		for ob: Dictionary in before:
			owned_species[str(ob.speciesId)] = true
		if guided_done:
			opts = {"flee_over": 2}                              # a scripted player does not fight a Beast two or more levels above its team
			if captured < 2 and not owned_species.has(enemy_species) and caps > 0:
				opts["capture"] = true
	var res := await _play(b, opts)
	counters.battles += 1
	var outcome := str(res.get("outcome", "none"))
	if is_instance_valid(b):
		caps = b.model.capsules                       # the capsule count the server reports in the battle snapshot
	# the battle screen's Continue, then the post-battle panel
	var cont := _find_button(b._actions, "Continue")
	if cont != null:
		cont.pressed.emit()
	var panel_ok := await _wait(func() -> bool: return world._result != null, 8.0)
	var lines: Array = []
	if panel_ok:
		for i in 12:
			var l := world._result.find_child("Line%d" % i, true, false)
			if l != null:
				lines.append((l as Label).text)
		var nxt := world._result.find_child("Next", true, false)
		var next_text: String = (nxt as Label).text if nxt != null else ""
		var after := await _beasts()
		var want_lines := ResultPanel.build(res, kind, str(world._last_npc), before, after)
		var rp: ResultPanel = world._result
		_event("panel_geometry", {"viewport": str(get_viewport().get_visible_rect().size), "panel": str(rp.size), "pos": str(rp.global_position), "box": str((rp.find_child("Panel", true, false) as Control).size), "box_pos": str((rp.find_child("Panel", true, false) as Control).global_position)})
		var box := rp.find_child("Panel", true, false) as Control
		_check("the post-battle panel box lies inside the screen", Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(Rect2(box.global_position, box.size)))
		_check("post-battle panel shows the server result (%s)" % outcome, lines == want_lines, "panel %s | server-derived %s" % [JSON.stringify(lines), JSON.stringify(want_lines)])
		_check("panel next-objective equals the objective rule on server state", next_text == "Next: %s" % Objective.text(after, world.snapshot.get("npcs", []), world.snapshot.get("pois", [])), next_text)
		panel_checks += 1
		if panel_checks <= 3 or outcome in ["captured", "defeat"] or kind != "wild":
			await _shot("result_%s_%s" % [kind, outcome])
		(world._result.find_child("Continue", true, false) as Button).pressed.emit()
		await _wait(func() -> bool: return world._result == null, 5.0)
	else:
		_check("post-battle panel appears", false)
	await _wait(func() -> bool: return world._battle == null, 5.0)
	await _pause(0.3)
	_event("battle", {"kind": kind, "enemy": enemy_species, "enemy_level": enemy_level, "outcome": outcome, "panel": lines, "preview": preview})
	if kind == "wild":
		counters.wild += 1
		resolved.append({"level": enemy_level, "species": enemy_species, "outcome": outcome})
		if outcome == "captured":
			captured += 1
		if not guided_done:
			guided_done = true
		await _equip_all()
	return outcome

func _find_button(parent: Node, text: String) -> Button:
	for c in parent.get_children():
		if c is Button and (c as Button).text == text and not c.is_queued_for_deletion():
			return c
	return null

func _power(id: String) -> int:
	return int(card_power.get(id, 0))

## Plays one battle by pressing the screen's own action handlers. opts: capture (wear down, then capsules), flee_over (flee a Beast this many levels above ours).
func _play(b: BattleScreen, opts: Dictionary) -> Dictionary:
	var commands := 0
	while is_instance_valid(b):
		await get_tree().process_frame
		if b._view.is_empty():
			continue
		if b._view.get("result", null) != null:
			if _find_button(b._actions, "Continue") != null:
				return b._view.result
			continue
		if b._busy or b._playing:
			continue
		var cur: String = b.model.current
		if cur == "" or not b.model.units.has(cur) or b.model.units[cur].side != "player" or b._actions.get_child_count() == 0:
			continue
		var legal: Array = b._view.legal
		var wild: Dictionary = {}
		var wild_uid := ""
		var mine := 0
		for uid in b.model.units:
			var u: Dictionary = b.model.units[uid]
			if u.side == "enemy" and not u.fainted and wild.is_empty():
				wild = u
				wild_uid = uid
			if u.side == "player":
				mine = maxi(mine, int(u.level))
		var act := _pick(legal, b, wild, wild_uid, mine, commands, opts)
		commands += 1
		counters.commands += 1
		if str(act.action.type) == "capsule":
			counters.capsules += 1
		b._choose(act.action)                          # the handler every action button calls
		if not b._pending_pick.is_empty():
			b._send(act.action, str(act.choice))         # the handler of the target button
		await _wait(func() -> bool: return not is_instance_valid(b) or b._busy or b._view.get("result", null) != null, 5.0)
		if commands > 900:
			_check("battle ended within 900 commands", false)
			return {"outcome": "none"}
	return {"outcome": "none"}

func _lowest_hp(targets: Array, b: BattleScreen) -> String:
	var best := ""
	var hp := 1 << 30
	for t in targets:
		var h := int(b.model.units[str(t)].hp)
		if h < hp:
			hp = h
			best = str(t)
	return best

## Returns {action, choice}. Policy ported from the server bot: strongest card, else basic attack, weakest target; capture below 40 % hp with gentle hits above.
func _pick(legal: Array, b: BattleScreen, wild: Dictionary, wild_uid: String, mine: int, commands: int, opts: Dictionary) -> Dictionary:
	var by_type := func(t: String) -> Dictionary:
		for a: Dictionary in legal:
			if str(a.type) == t:
				return a
		return {}
	var flee: Dictionary = by_type.call("flee")
	var capsule: Dictionary = by_type.call("capsule")
	var stalled := opts.has("flee_over") and commands >= 60
	if not flee.is_empty() and not wild.is_empty() and opts.has("flee_over") and (stalled or int(wild.level) >= mine + int(opts.flee_over)):
		return {"action": flee, "choice": ""}
	var want_capture: bool = bool(opts.get("capture", false)) and not capsule.is_empty() and not wild.is_empty()
	if want_capture:
		var pct := int(wild.hp) * 100
		if pct <= int(wild.max_hp) * 40:
			return {"action": capsule, "choice": wild_uid}
		if pct <= int(wild.max_hp) * 55:
			var ba: Dictionary = by_type.call("basic_attack")
			if not ba.is_empty():
				return {"action": ba, "choice": _first_target(ba, b)}
	var best: Dictionary = {}
	for a: Dictionary in legal:
		if str(a.type) == "card" and (best.is_empty() or _power(str(a.cardId)) > _power(str(best.cardId))):
			best = a
	if not best.is_empty():
		return {"action": best, "choice": _first_target(best, b)}
	var basic: Dictionary = by_type.call("basic_attack")
	return {"action": basic, "choice": _first_target(basic, b)}

func _first_target(a: Dictionary, b: BattleScreen) -> String:
	if a.has("targets") and a.targets is Array and not (a.targets as Array).is_empty():
		return _lowest_hp(a.targets, b)
	return ""

# ---- health, Tamer Center ------------------------------------------------------------------------------------------------------------

func _ensure_healthy() -> void:
	if resting:
		return
	for b: Dictionary in await _tamed():
		if int(b.hp) * 100 < int(b.maxHp) * 70:
			await _visit_center()
			return

## Walks to the Center door, opens the screen with the Interact button's function, presses Recover all, waits for the server's timers, closes.
func _visit_center(use_potion := false) -> void:
	resting = true
	await _travel(CENTER_DOOR)
	resting = false
	_check("Interact: Tamer Center is offered at the door", world.center_in_reach())
	world.open_center()
	await _wait(func() -> bool: return world._center != null and not world._center.center.is_empty(), 10.0)
	var c: TamerCenterScreen = world._center
	if c == null:
		_check("Tamer Center screen opens", false)
		return
	var potion_beast := ""
	if use_potion:
		for row in c.find_children("Row_*", "HBoxContainer", true, false):
			var pbtn := row.find_child("Potion", true, false) as Button
			if pbtn != null:
				potion_beast = str(row.name).trim_prefix("Row_")
				await _shot("center_with_potion")
				var hp_before := int((await _beasts()).filter(func(x: Dictionary) -> bool: return str(x.id) == potion_beast)[0].hp)
				# the screen redraws every second, so the button seen before the awaits above may be gone: find it again, as the player's finger would
				var prow := world._center.find_child("Row_%s" % potion_beast, true, false) if world._center != null else null
				pbtn = prow.find_child("Potion", true, false) as Button if prow != null else null
				if pbtn == null:
					_check("Potion button still offered after the redraw", false)
					break
				pbtn.pressed.emit()
				await _pause(1.0)
				var hp_after := int((await _beasts()).filter(func(x: Dictionary) -> bool: return str(x.id) == potion_beast)[0].hp)
				_check("Healing Potion raises HP on the server (%d -> %d)" % [hp_before, hp_after], hp_after > hp_before)
				counters.potions += 1
				await _wait(func() -> bool: return world._center != null and not world._center.center.is_empty(), 5.0)
				c = world._center
				break
	var all_btn := c.find_child("RecoverAll", true, false) as Button
	var needed := all_btn != null and not all_btn.disabled
	if needed:
		await _shot("center_before_recover")
		all_btn = world._center.find_child("RecoverAll", true, false) as Button if world._center != null else null      # redrawn during the screenshot wait: take the current button
		if all_btn == null or all_btn.disabled:
			needed = false                                  # the Beasts healed meanwhile (the screen shows "all healthy"): nothing to press, close below
	if needed:
		all_btn.pressed.emit()
		counters.recoveries += 1
		_event("recovery_started", {})
		# the screen counts down from the server's timers and reloads at zero; wait until every tamed Beast is back at full HP on the server
		var healed := await _wait_async(func() -> bool:
			for b: Dictionary in await _tamed():
				if int(b.hp) < int(b.maxHp):
					return false
			return true, 300.0)
		_check("recovery finished: all Beasts at full HP on the server", healed)
		await _shot("center_after_recover")
		if world._center != null and world._center.find_child("AllHealthy", true, false) == null:
			await _wait(func() -> bool: return world._center == null or world._center.find_child("AllHealthy", true, false) != null, 20.0)
		_check("the screen says the Beasts are healthy", world._center == null or world._center.find_child("AllHealthy", true, false) != null)
	# Close like a player: press it again if the screen was rebuilding (after a potion the rows are redrawn) and the first press hit a button that was going away.
	for _try in 5:
		if world._center == null:
			break
		var close_btn := world._center.find_child("Close", true, false) as Button
		if close_btn != null and not close_btn.is_queued_for_deletion():
			close_btn.pressed.emit()
		await _wait(func() -> bool: return world._center == null, 2.0)
	_check("the Tamer Center screen closes", world._center == null)

## Polls an async predicate every second until it is true or the time is up.
func _wait_async(cond: Callable, seconds: float) -> bool:
	var t := 0.0
	while t < seconds:
		if await cond.call():
			return true
		await _pause(1.0)
		t += 1.0
	return await cond.call()

# ---- hunting in the forest -----------------------------------------------------------------------------------------------------------------

func _hunt_until(target: Callable, step: int) -> bool:
	var dir := 1
	var guard := 0
	while not await target.call():
		guard += 1
		if guard > MAX_FOREST_ENCOUNTERS * 40:
			_block(step, "hunt did not finish")
			return false
		if captured < 2 and guided_done and caps == 0:
			_block(step, "no Essence Capsule left after %d of 2 captures (a thrown capsule is consumed whether or not it holds)" % captured)
			return false
		if resolved.size() >= MAX_FOREST_ENCOUNTERS:
			_block(step, "target not reached within %d encounters" % MAX_FOREST_ENCOUNTERS)
			return false
		if world.pos.y != LANE_Y or world.pos.x < 28 or world.pos.x > 36:
			await _travel(Vector2i(33, LANE_Y))
			continue
		if world.pos.x + dir > 36 or world.pos.x + dir < 28:
			dir = -dir
		var r := await _step_to(world.pos + Vector2i(dir, 0))
		if r == "encounter":
			await _handle_encounter()
			await _ensure_healthy()
		elif r == "stalled":
			_check("forest step", false, "stalled at %s" % world.pos)
			return false
	return true

# ---- journey -------------------------------------------------------------------------------------------------------------------------------------

func _journey() -> void:
	var starter := OS.get_environment("HIRAYA_D1_STARTER")
	var email := OS.get_environment("HIRAYA_D1_EMAIL")
	var pw := OS.get_environment("HIRAYA_D1_PASSWORD")
	# ===== step 1: account, Tamer, free starter through the real StarterScreen, kit =====
	var r: Dictionary = await api.register(email, pw)
	_check("register", r.ok)
	var t: Dictionary = await api.create_tamer("D1_%s" % label.substr(0, 10), {"body_type": "body_ph_01", "skin_tone": "skin_ph_01", "hair_style": "hair_ph_01", "hair_color": "color_ph_01", "outfit": "outfit_ph_01"})
	_check("Tamer created", t.ok, str(t.get("code", "")))
	_check("profile ready", await session.load_profile() == "ready")
	boot = (load("res://scenes/boot.tscn") as PackedScene).instantiate()          # the game's own main scene, full screen like the real app
	boot.session = session
	add_child(boot)
	await _pause(0.5)
	await boot._go("ready")
	var s := boot._current as StarterScreen
	await _wait(func() -> bool:
		s = boot._current as StarterScreen                  # re-read: on a loaded machine the screen can appear a few seconds after `_go` returns
		return s != null and s.stage == StarterScreen.Stage.PICK and not s.starters.is_empty(), 30.0)
	_check("a new Tamer lands on the starter pick", s != null and s.starters.size() == 3)
	await _shot("starter_pick")
	s.pick(starter)
	s._on_primary()
	s._on_primary()
	await _wait(func() -> bool: return s.stage == StarterScreen.Stage.DONE, 10.0)
	_check("the free starter is granted (screen says done)", s.stage == StarterScreen.Stage.DONE)
	var owned := await _beasts()
	_check("exactly one Beast: the starter, tamed", owned.size() == 1 and str(owned[0].speciesId) == starter and str(owned[0].state) == "tamed")
	var items := await _items()
	_event("kit", items)
	_check("kit: one Healing Potion listed by the Tamer Center (capsules are checked in the server database by the runner)", int(items.get("item_healing_potion", 0)) == 1, JSON.stringify(items))
	_check("payments flag off: no purchase happened", (await api.create_purchase("sku_starter_beast", starter, "d1-probe-" + label)).get("code", "") == "payments_disabled")
	s._on_primary()
	await _wait(func() -> bool: return boot._current is WorldScene, 10.0)
	world = boot._current as WorldScene
	await _wait(func() -> bool: return world.snapshot.has("x"), 10.0)
	await _equip_all()
	_check("the world fills the screen", world.size == get_viewport().get_visible_rect().size, "%s vs %s" % [world.size, get_viewport().get_visible_rect().size])
	await _shot("world_start")
	await _wait(func() -> bool: return world._objective != null and world._objective.text != "", 8.0)
	_check("objective line: head to the forest", world._objective.text == Objective.TEXT.start, world._objective.text)
	_event("step", {"n": 1, "name": "free starter with kit", "result": "pass"})

	# ===== step 2: guided first encounter (walk to the forest lane) =====
	await _travel(Vector2i(33, LANE_Y))
	if not await _hunt_until(func() -> bool: return guided_done, 2):
		return
	_event("step", {"n": 2, "name": "guided first encounter", "wild": resolved[0], "result": "pass"})

	# ===== steps 3 and 4: early band, capture two more =====
	if not await _hunt_until(func() -> bool: return captured >= 2 and resolved.size() >= 6, 4):
		return
	var first_six := resolved.slice(0, 6).map(func(x: Dictionary) -> int: return int(x.level))
	_event("step", {"n": 3, "name": "first six resolved wild encounters", "levels": first_six, "result": "pass" if first_six.all(func(l: int) -> bool: return l >= 2 and l <= 3) else "fail"})
	var caught := (await _beasts()).filter(func(b: Dictionary) -> bool: return str(b.state) == "captured")
	_event("step", {"n": 4, "name": "two more Beasts captured", "captured": caught.map(func(b: Dictionary) -> String: return str(b.speciesId)), "result": "pass" if caught.size() >= 2 else "fail"})

	# ===== step 5: demo taming and party through the Collection screen =====
	world.open_collection()
	await _wait(func() -> bool: return world._collection != null and world._collection.stage == CollectionScreen.Stage.LIST, 10.0)
	var col: CollectionScreen = world._collection
	_check("Collection screen lists every owned Beast the server lists", col.beasts.size() == (await _beasts()).size())
	await _shot("collection_list")
	for b: Dictionary in caught.slice(0, 2):
		col.select(str(b.id))
		await _pause(0.4)
		var tame := col.find_child("DemoTame", true, false) as Button
		_check("Tame (demo) is offered for a captured Beast", tame != null)
		if tame != null:
			await _shot("demo_tame_offered")
			tame.pressed.emit()
			await _wait(func() -> bool: return col.find_child("AddToParty", true, false) != null, 8.0)
			var now: Dictionary = (await _beasts()).filter(func(x: Dictionary) -> bool: return str(x.id) == str(b.id))[0]
			_check("server: the Beast is tamed, obtained via capture_demo", str(now.state) == "tamed" and str(now.obtainedVia) == "capture_demo")
		var add := col.find_child("AddToParty", true, false) as Button
		if add != null:
			add.pressed.emit()
			await _wait(func() -> bool: return col.find_child("Notice", true, false) != null, 15.0)        # the answer of the server decides the line (a real request, slow under load)
			var nl := col.find_child("Notice", true, false) as Label
			_check("Add to party: the screen shows the server's answer", nl != null and nl.text in ["Added to your party.", "Already in your party."], nl.text if nl != null else "no notice")
	await _shot("party_after_add")
	col.closed.emit()
	await _wait(func() -> bool: return world._collection == null, 3.0)
	var f: Dictionary = await api.formation()
	var in_party := 0
	if f.ok:
		for k in ["front", "mid", "back"]:
			if f.data.formation.positions.get(k, null) != null:
				in_party += 1
		in_party += (f.data.formation.reserve as Array).size()
	_check("server formation holds three Beasts after Add to party", in_party == 3, str(in_party))
	_check("objective line follows server state after taming", world._objective.text != "")
	await _equip_all()
	_event("step", {"n": 5, "name": "demo taming and party", "result": "pass"})

	# ===== step 6: levelled by field use =====
	if not await _hunt_until(func() -> bool: return await _team_min_level() >= 7, 6):
		return
	var team := await _tamed()
	_event("step", {"n": 6, "name": "team level 7+", "levels": team.map(func(b: Dictionary) -> int: return int(b.level)), "result": "pass"})
	await _wait(func() -> bool: return world._objective.text == Objective.TEXT.scout, 5.0)
	_check("objective line: the Scout", world._objective.text == Objective.TEXT.scout, world._objective.text)

	# ===== step 7: Tamer Center recovery (a Healing Potion if one Beast is damaged, then Recover all) =====
	await _visit_center_with_real_damage()
	_event("step", {"n": 7, "name": "Tamer Center recovery", "result": "pass", "potions_used": counters.potions})

	# ===== step 8: the Scout, then the Warden =====
	var seen := false
	for p: Vector2i in _route(Vector2i(28, 55), false):
		var rr := await _step_to(p)
		if rr == "encounter":
			seen = true
			break
	_check("the Scout's sight challenges the Tamer", seen and str(world.flow.kind_last) == "npc")
	if seen:
		var so := await _handle_encounter()
		_event("step", {"n": 8, "name": "Scout battle", "outcome": so, "result": "pass" if so == "victory" else "fail"})
	await _ensure_healthy_here()
	await _travel(WARDEN_STAND, false)
	await _wait(func() -> bool: return world._objective.text == Objective.TEXT.warden, 5.0)
	_check("objective line: the Warden", world._objective.text == Objective.TEXT.warden, world._objective.text)

	# ===== step 9: Warden attempts with all six formations, gate, Glimmer Hollow =====
	var won := false
	var attempts: Array = []
	var orders := _orders(await _tamed())
	for i in orders.size():
		if won:
			break
		await _set_formation(orders[i])
		await _equip_all()
		await _pause(3.2)
		world.interact_npc("npc_ph_04")
		var out := await _handle_encounter()
		attempts.append({"attempt": i + 1, "formation": orders[i].map(func(b: Dictionary) -> String: return str(b.speciesId)), "outcome": out})
		won = out == "victory"
		if not won:
			await _visit_center()
			await _travel(WARDEN_STAND, false)
	if not won:
		_event("step", {"n": 9, "name": "Warden", "attempts": attempts, "result": "BLOCKED"})
		_block(9, "the Warden won all %d attempts" % attempts.size())
		return
	await _pause(1.5)
	_check("snapshot: Warden is done and the gate objective shows", _flag_warden())
	await _wait(func() -> bool: return world._objective.text == Objective.TEXT.gate_open, 8.0)
	_check("objective line: the gate is open", world._objective.text == Objective.TEXT.gate_open, world._objective.text)
	await _shot("gate_open")
	await _ensure_healthy_here()
	await _travel(HOLLOW, false)
	await _ensure_healthy_here()
	await _travel(HOLLOW, false)
	var hollow_ok := false
	for p: Dictionary in world.snapshot.get("pois", []):
		if str(p.id) == "poi_ph_02":
			hollow_ok = bool(p.get("available", false))
	_check("Glimmer Hollow is available on the server snapshot", hollow_ok)
	world.interact_poi("poi_ph_02")
	await _wait(func() -> bool: return world.flow.screen != null or world._battle != null or str(world._objective.text) == Objective.TEXT.done, 10.0)
	if world.flow.screen != null or world._battle != null:
		await _handle_encounter()
	await _pause(1.5)
	await world.refresh_objective()
	await _shot("glimmer_hollow")
	_event("step", {"n": 9, "name": "Warden defeated within %d attempts, gate opened, Glimmer Hollow reached" % attempts.size(), "attempts": attempts, "within_three": attempts.size() <= 3, "objective": world._objective.text, "result": "pass"})

func _team_min_level() -> int:
	var lv := 99
	var t := await _tamed()
	if t.size() < 3:
		return 0
	for b: Dictionary in t:
		lv = mini(lv, int(b.level))
	return lv

## Step 7: the Center is visited with real damage if any exists; a Healing Potion is used on a damaged (not fainted) Beast when the Center offers one.
func _visit_center_with_real_damage() -> void:
	await _hunt_until(func() -> bool: return (await _tamed()).any(func(b: Dictionary) -> bool: return int(b.hp) < int(b.maxHp) and int(b.hp) > 0), 7)
	var damaged := (await _tamed()).filter(func(b: Dictionary) -> bool: return int(b.hp) < int(b.maxHp))
	_event("center_visit", {"damaged_before": damaged.size()})
	await _visit_center(true)
	if damaged.is_empty():
		_event("note", {"text": "no Beast was damaged at the step 7 visit; the Center screen showed the healthy state"})

func _ensure_healthy_here() -> void:
	for b: Dictionary in await _tamed():
		if int(b.hp) < int(b.maxHp):
			await _visit_center()
			return

func _orders(team: Array) -> Array:
	var sorted := team.duplicate()
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.maxHp) > int(b.maxHp))
	var rules: Array = [[sorted[0], sorted[1], sorted[2]], [sorted[0], sorted[2], sorted[1]], [sorted[1], sorted[0], sorted[2]]]
	var perms := [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]
	var out: Array = rules.duplicate()
	for p in perms:
		var o: Array = [team[p[0]], team[p[1]], team[p[2]]]
		var dup := false
		for e: Array in out:
			if e[0].id == o[0].id and e[1].id == o[1].id and e[2].id == o[2].id:
				dup = true
		if not dup:
			out.append(o)
	return out

func _set_formation(o: Array) -> void:
	var f: Dictionary = await api.formation()
	var r: Dictionary = await api.save_formation({"front": str(o[0].id), "mid": str(o[1].id), "back": str(o[2].id)}, [], int(f.data.formation.version))
	_check("formation saved on the server", r.ok, str(r.get("code", "")))

# ---- negative cases (Godot client against the Warden) ------------------------------------------------------------------------------------

func _negative() -> void:
	var r: Dictionary = await api.login(OS.get_environment("HIRAYA_D1_EMAIL"), OS.get_environment("HIRAYA_D1_PASSWORD"))
	_check("login", r.ok)
	world = WorldScene.new()
	world.api = api
	add_child(world)
	await _wait(func() -> bool: return world.snapshot.has("x"), 10.0)
	var team := await _tamed()
	var neg := OS.get_environment("HIRAYA_D1_NEG")
	team.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a.speciesId) < str(b.speciesId))
	if neg == "l10":
		var f: Dictionary = await api.formation()
		await api.save_formation({"front": str(team[0].id), "mid": null, "back": null}, [], int(f.data.formation.version))
	else:
		var perms := [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]
		var p: Array = perms[int(OS.get_environment("HIRAYA_D1_PERM"))]
		await _set_formation([team[p[0]], team[p[1]], team[p[2]]])
	await _equip_all()
	await _shot("negative_start_%s" % neg)
	await _pause(3.2)
	world.interact_npc("npc_ph_04")
	var out := await _handle_encounter()
	_event("negative", {"case": neg, "perm": OS.get_environment("HIRAYA_D1_PERM"), "levels": team.map(func(b: Dictionary) -> int: return int(b.level)), "outcome": out})
	await _shot("negative_result_%s_%s" % [neg, out])
