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

## On a phone, set this scene as the main scene (or use scenes/device_capture.tscn): it first shows the layout scenarios DES asked for, then
## plays the recorded battles, then shows and saves a report. See documentation/runbooks/android_device_capture.md.
@export var device_mode := false
var _caption: Label

func _ready() -> void:
	_capture_dir = OS.get_environment("HIRAYA_VFX_CAPTURE")
	_log_path = OS.get_environment("HIRAYA_VFX_LOG")
	if OS.get_environment("HIRAYA_VFX_LEGIBILITY") != "":
		await _legibility()
		return
	if device_mode or OS.get_environment("HIRAYA_DEVICE_CAPTURE") != "":
		await _device_scenarios()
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
	var b := strip.get_child(0) as Control
	var spr := _screen.find_child("Rig_%s" % mine, true, false).find_child("Sprite", true, false) as Sprite2D
	print("LEGIBILITY canvas=%s density=%.3f back-row sprite scale=%.2f; strip child=%s, icon=%.0f px (%.1f dp), text=%d px (%.1f sp), tap target=%.0f px (%.0f dp)" % [
		get_viewport().get_visible_rect().size, UiScale.density(), spr.scale.y if spr != null else 0.0, b.name,
		_screen.ui.icon_px(), _screen.ui.to_dp(_screen.ui.icon_px()), _screen.ui.text_px(), _screen.ui.to_dp(_screen.ui.text_px()), _screen.ui.tap_px(), _screen.ui.to_dp(_screen.ui.tap_px())])
	await _shoot("back_row_status_strip")
	get_tree().quit()

## The three layout scenarios of the device capture. They use recorded engine battles with two extra Beasts copied in so that Front, Mid and Back are
## all occupied on both sides (the engine fixtures have at most two per side): a LAYOUT test, not combat evidence.
func _device_scenarios() -> void:
	var f := FileAccess.open(FIXTURE, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	var v: Dictionary = data.battles[3].first.duplicate(true)
	var units: Dictionary = v.state.units
	units["spr3"] = units.spr.duplicate(true)
	units["spr3"].uid = "spr3"
	units["wild_c"] = units.wild_a.duplicate(true)
	units["wild_c"].uid = "wild_c"
	v.state.rows.player = {"front": "mud", "mid": "spr", "back": "spr3"}
	v.state.rows.enemy = {"front": "wild_a", "mid": "wild_b", "back": "wild_c"}
	units.spr.hp = 14
	for uid in ["mud", "spr", "spr3", "wild_a", "wild_b", "wild_c"]:
		units[uid].fainted = false
	units.mud.statuses = {"status_guard": {"remaining": 2, "fresh": false}}
	units.mud.defending = true
	units.spr.statuses = {"status_poison": {"remaining": 3, "fresh": false}}
	units.spr3.statuses = {"status_empower": {"remaining": 2, "fresh": false}, "status_slow": {"remaining": 2, "fresh": false}, "status_stun": {"remaining": 1, "fresh": false}}
	units.wild_c.statuses = {"status_guard": {"remaining": 2, "fresh": false}, "status_poison": {"remaining": 3, "fresh": false}, "status_burn": {"remaining": 3, "fresh": false}}
	v.state.order = ["wild_a", "mud", "wild_b", "spr", "wild_c", "spr3"]
	_screen = BattleScreen.new()
	_screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_screen)
	_caption = Label.new()
	_caption.add_theme_font_size_override("font_size", 28)
	_caption.add_theme_color_override("font_color", Color("ffd86a"))
	_caption.add_theme_color_override("font_outline_color", Color.BLACK)
	_caption.add_theme_constant_override("outline_size", 6)
	_caption.position = Vector2(20, get_viewport().get_visible_rect().size.y - 70.0)
	add_child(_caption)
	await get_tree().process_frame
	_draw_safe_area_frame()
	var mine_back := "spr3"
	v.state.current = "wild_a"                      # a foe acts: the back-row Beasts are neither acting nor targeted -> chips
	_screen._on_state(v)
	await _hold("1 ROWS: Front, Mid, Back; back-row Beasts with several statuses show a chip (fallback)", 5.0, "rows_chips")
	v.state.current = mine_back                    # the back-row Beast acts: its full strip is shown
	_screen._on_state(v)
	await _hold("2 ACTING Beast (back row) shows its full strip; the default target is marked", 5.0, "acting_strip")
	_screen._inspect(mine_back)
	await _hold("3 INSPECTION panel (tap a Beast): every status with turns left", 6.0, "inspection_panel")
	_screen._close_inspect()
	_caption.queue_free()
	_screen.queue_free()
	_screen = null
	await get_tree().process_frame

func _hold(text: String, seconds: float, shot: String) -> void:
	_caption.text = text
	await get_tree().create_timer(seconds * 0.5).timeout
	await _shoot(shot)
	await get_tree().create_timer(seconds * 0.5).timeout

## A thin frame at the display's safe area: anything outside it can be hidden by a notch or rounded corner.
func _draw_safe_area_frame() -> void:
	var win := DisplayServer.window_get_size()
	var to_canvas := get_viewport().get_visible_rect().size.x / maxf(1.0, float(win.x))
	var m := UiScale.safe_margins(DisplayServer.get_display_safe_area(), DisplayServer.screen_get_size(), to_canvas)
	var size := get_viewport().get_visible_rect().size
	var r := ReferenceRect.new()
	r.border_color = Color("4cc9f0")
	r.border_width = 3.0
	r.editor_only = false
	r.position = Vector2(m.left, m.top)
	r.size = size - Vector2(m.left + m.right, m.top + m.bottom)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)

## Everything needed to read the numbers: where they come from, the screen, and the real size of the badges in dp and sp.
func _device_info() -> String:
	var ui := UiScale.from_viewport(get_viewport())
	var m := UiScale.safe_margins(DisplayServer.get_display_safe_area(), DisplayServer.screen_get_size(), 1.0)
	var kind := "DEVICE MEASUREMENT (Android)" if OS.has_feature("android") else "NOT A DEVICE RESULT (%s%s)" % [OS.get_name(), ", density forced" if OS.get_environment("HIRAYA_UI_DENSITY") != "" else ""]
	return "%s | screen %s px, window %s px, canvas %s, dpi %d, density %.3f, safe-area margins L%.0f T%.0f R%.0f B%.0f px | canvas px per dp %.3f: status icon %.0f px = %.1f dp, text %d px = %.1f sp, tap target %.0f px = %.0f dp" % [
		kind, DisplayServer.screen_get_size(), DisplayServer.window_get_size(), get_viewport().get_visible_rect().size, DisplayServer.screen_get_dpi(),
		UiScale.density(), m.left, m.top, m.right, m.bottom, ui.canvas_per_dp, ui.icon_px(), ui.to_dp(ui.icon_px()), ui.text_px(), ui.to_dp(float(ui.text_px())), ui.tap_px(), ui.to_dp(ui.tap_px())]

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
	_report += " || " + _device_info()
	var l := Label.new()          # visible on a device with no console
	l.text = "VFX_DEMO_REPORT " + _report
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(1700, 0)
	l.position = Vector2(20, 940)
	add_child(l)
	print("VFX_DEMO_REPORT ", _report)
	var rf := FileAccess.open("user://device_capture_report.txt", FileAccess.WRITE)
	if rf != null:
		rf.store_string(_report + "\n")
		rf.close()
	if _log_path != "" and not may_write(_log_path):
		print("[review] refused to overwrite existing review evidence: ", _log_path, " (use a new directory, D-ENG-049)")
	elif _log_path != "":
		var lf := FileAccess.open(_log_path, FileAccess.WRITE)
		lf.store_string("# VFX corrections: event log\n\n" + provenance() + "\nGenerated by the Godot demo from the real combat engine (test/fixtures/vfx_sequence.json). Each block: the server events for one player command, the effects the screen presented, the text the player saw, and the authoritative snapshot afterwards.\n" + _log)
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

## Review evidence is never overwritten (D-ENG-049): a target that already exists is refused, so output goes to a NEW directory/file.
static func may_write(path: String) -> bool:
	return not FileAccess.file_exists(path)

## Provenance line for generated review outputs: which fixture was replayed (the FROZEN historical file, not necessarily current engine/data).
static func provenance() -> String:
	return "Provenance: replayed fixture %s, SHA-256 %s (frozen historical VFX fixture, D-ENG-048; not necessarily the current engine or data). Generated %s." % [FIXTURE, FileAccess.get_sha256(FIXTURE), Time.get_datetime_string_from_system(true)]

func _shoot(label: String) -> void:
	if _capture_dir == "" and not (device_mode and OS.has_feature("android")):
		return
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	_shots += 1
	var shot := "%s/%02d_%s.png" % [_capture_dir if _capture_dir != "" else "user:/", _shots, label.replace(" ", "_")]
	if not may_write(shot):
		print("[review] refused to overwrite existing review evidence: ", shot, " (use a new directory, D-ENG-049)")
		return
	img.save_png(shot)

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
