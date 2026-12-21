# VFX validation demo (director review: first visual validation milestone). Plays the recorded real-engine battles
# (test/fixtures/vfx_sequence.json: Mudhorn vs Sprigdeer; capture fail then success; a foe faints; statuses; capture with two wild Beasts) through the real BattleScreen,
# BattleFx and approved battler art. Press Space or Enter to replay, Esc to quit.
# Benchmark without screenshots: HIRAYA_VFX_BENCH=1 (prints VFX_DEMO_REPORT and quits).
# Capture for review:  HIRAYA_VFX_CAPTURE=<dir> godot --path client res://scenes/vfx_demo.tscn  (needs a display, e.g. xvfb-run)
extends Control

const FIXTURE := "res://test/fixtures/vfx_sequence.json"

var _screen: BattleScreen
var _running := false
var _capture_dir := ""
var _shots := 0
var _frames := 0
var _ms_sum := 0.0
var _ms_max := 0.0
var _frame_ms: Array[float] = []
var _fps_min := 9999.0
var _draw_calls_max := 0
var _report := ""
var _last_shot := {}
var _peak_nodes := 0
var _total_nodes := 0
var _log_path := ""
var _log := ""

func _ready() -> void:
	_capture_dir = OS.get_environment("HIRAYA_VFX_CAPTURE")
	_log_path = OS.get_environment("HIRAYA_VFX_LOG")
	if OS.get_environment("HIRAYA_VFX_LEGIBILITY") != "":
		await _legibility()
		return
	_play()

## Status strip legibility at the smallest row scale (DES Q-VFX-2/Q3): both Beasts in the BACK row (0.52), all six statuses on one of them.
## Prints the pixel sizes of the badge icon and text at the 1920x1080 canvas, and with HIRAYA_VFX_CAPTURE saves a screenshot.
func _legibility() -> void:
	var f := FileAccess.open(FIXTURE, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	var v: Dictionary = data.battles[3].first.duplicate(true)
	var mine := str(v.state.rows.player.front)
	var foe := str(v.state.rows.enemy.front)
	v.state.rows.player = {"front": null, "mid": null, "back": mine}
	v.state.rows.enemy = {"front": null, "mid": null, "back": foe}
	for id in ["status_guard", "status_empower", "status_poison", "status_burn", "status_slow", "status_stun"]:
		v.state.units[mine].statuses[id] = {"remaining": 3, "fresh": false}
	v.state.units[mine].defending = true
	_screen = BattleScreen.new()
	_screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_screen)
	await get_tree().process_frame
	_screen._on_state(v)
	await get_tree().create_timer(0.5).timeout
	var strip := _screen.find_child("Rig_%s" % mine, true, false).find_child("Strip", true, false) as Control
	var b := strip.get_child(0) as StatusBadge
	var spr := _screen.find_child("Rig_%s" % mine, true, false).find_child("Sprite", true, false) as Sprite2D
	print("LEGIBILITY canvas=%s back-row sprite scale=%.2f, sprite height=%.0f px; badge icon=%.0f px, badge text=%d px high, strip rows=%d, strip height=%.0f px" % [
		get_viewport().get_visible_rect().size, spr.scale.y if spr != null else 0.0, spr.texture.get_height() * spr.scale.y if spr != null else 0.0,
		StatusBadge.ICON, StatusBadge.FONT_SIZE, 1, strip.size.y])
	await _shoot("back_row_status_strip")
	get_tree().quit()

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not _running:
		if ev.keycode == KEY_SPACE or ev.keycode == KEY_ENTER:
			_play()
		elif ev.keycode == KEY_ESCAPE:
			get_tree().quit()

func _process(delta: float) -> void:
	if not _running:
		return
	_frames += 1
	_frame_ms.append(delta * 1000.0)
	_ms_sum += delta * 1000.0
	_ms_max = maxf(_ms_max, delta * 1000.0)
	_fps_min = minf(_fps_min, Engine.get_frames_per_second())
	_draw_calls_max = maxi(_draw_calls_max, int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)))

func _play() -> void:
	_running = true
	_peak_nodes = 0; _total_nodes = 0
	_frame_ms.clear()
	_frames = 0; _ms_sum = 0.0; _ms_max = 0.0; _fps_min = 9999.0; _draw_calls_max = 0
	var f := FileAccess.open(FIXTURE, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	for b in data.battles:
		if _screen != null:
			_peak_nodes = maxi(_peak_nodes, _screen.fx.peak_nodes)
			_total_nodes += _screen.fx.total_spawned
			_screen.queue_free()
			await get_tree().process_frame
		_screen = BattleScreen.new()
		_screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(_screen)
		await get_tree().process_frame
		_screen.fx.shake_enabled = true
		_last_shot = {}
		_screen.fx.shown.connect(_on_effect)
		_screen._on_state(b.first)
		_screen._set_status("%s" % b.name)
		_log += "\n## %s\n" % b.name
		await get_tree().create_timer(0.8).timeout
		await _shoot("%s_start" % b.name)
		for st in b.steps:
			# shots are taken at the moment of impact/effect: the screen's director runs while we sample
			var trace_before := _screen.fx.trace.size()
			var texts_before := _screen.fx.texts.size()
			await _screen._on_events(str(b.first.id), st.events, st.after)
			await get_tree().create_timer(0.3).timeout
			_log_step(st, trace_before, texts_before)
			await _shoot("%s_after_step_%d" % [b.name, b.steps.find(st) + 1])
	_peak_nodes = maxi(_peak_nodes, _screen.fx.peak_nodes)
	_total_nodes += _screen.fx.total_spawned
	_running = false
	_frame_ms.sort()
	var p95 := _frame_ms[int(_frame_ms.size() * 0.95)] if not _frame_ms.is_empty() else 0.0
	var p99 := _frame_ms[int(_frame_ms.size() * 0.99)] if not _frame_ms.is_empty() else 0.0
	# `device` says WHERE the numbers come from. A software rasterizer (llvmpipe, SwiftShader) is a container measurement, not a device one.
	_report = "device=%s | os=%s | gpu=%s | frames %d, avg %.2f ms, p95 %.2f ms, p99 %.2f ms, worst %.2f ms, max draw calls %d, peak fx nodes %d, total fx nodes %d" % [
		OS.get_model_name(), OS.get_name(), RenderingServer.get_video_adapter_name(), _frames, _ms_sum / maxf(1.0, _frames), p95, p99, _ms_max,
		_draw_calls_max, _peak_nodes, _total_nodes]
	var l := Label.new()          # visible on a device with no console
	l.text = "VFX_DEMO_REPORT " + _report
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(1700, 0)
	l.position = Vector2(20, 940)
	add_child(l)
	print("VFX_DEMO_REPORT ", _report)
	if _log_path != "":
		var lf := FileAccess.open(_log_path, FileAccess.WRITE)
		lf.store_string("# VFX corrections: event log\n\nGenerated by the Godot demo from the real combat engine (test/fixtures/vfx_sequence.json). Each block: the server events for one player command, the effects the screen presented, the text the player saw, and the authoritative snapshot afterwards.\n" + _log)
		lf.close()
	if _capture_dir != "" or OS.get_environment("HIRAYA_VFX_BENCH") != "":
		get_tree().quit()

## Event log for DES: what the server sent for one player command (as the gateway delivers it), what the screen presented, and the
## text the player saw. `roll`, `chance` and `variance` are in the stream (server logs) and appear in NO presented text.
static func _json(v: Variant) -> String:
	var r := RegEx.create_from_string("(\\d)\\.0([,}\\]])")
	return r.sub(JSON.stringify(v), "$1$2", true)

func _log_step(st: Dictionary, trace_before: int, texts_before: int) -> void:
	_log += "\n### Player command `%s`\n\nServer events (as sent):\n\n```\n" % _json(st.command)
	for e in st.events:
		_log += _json(e) + "\n"
	_log += "```\n\nPresented effects: `%s`\n\nText shown to the player: %s\n" % [
		", ".join(_screen.fx.trace.slice(trace_before)), " | ".join(_screen.fx.texts.slice(texts_before).map(func(t: String) -> String: return "\"%s\"" % t))]
	var after_units: Dictionary = st.after.state.units
	var parts: Array[String] = []
	for uid in after_units:
		var u: Dictionary = after_units[uid]
		var sts: Array[String] = []
		for id in u.statuses:
			sts.append("%s %d" % [id, int(u.statuses[id].remaining)])
		parts.append("%s hp %d/%d%s%s" % [uid, int(u.hp), int(u.maxHp), " FAINTED" if u.fainted else "", (" [" + ", ".join(sts) + "]") if not sts.is_empty() else ""])
	_log += "\nServer snapshot after: %s; capsules %d\n" % ["; ".join(parts), int(st.after.state.capsules)]

func _shoot(label: String) -> void:
	if _capture_dir == "":
		return
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	_shots += 1
	img.save_png("%s/%02d_%s.png" % [_capture_dir, _shots, label.replace(" ", "_")])

## Aim screenshots at the effects themselves: a moment after each effect starts (each kind at most a few times, to keep the set small).
func _on_effect(effect: String) -> void:
	if _capture_dir == "" or effect in ["windup", "streak", "dust", "ring", "hit_flash", "physical_attack", "elemental_attack"] or effect.begins_with("shake") or effect.begins_with("damage_number") or effect.begins_with("elemental_impact") or effect == "physical_impact":
		return
	var key := effect
	_last_shot[key] = int(_last_shot.get(key, 0)) + 1
	if int(_last_shot[key]) > 2:
		return
	await get_tree().create_timer(0.09).timeout
	await _shoot(effect)
