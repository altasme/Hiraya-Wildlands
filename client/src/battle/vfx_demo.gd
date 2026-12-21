# VFX validation demo (director review: first visual validation milestone). Plays the recorded real-engine battles
# (test/fixtures/vfx_sequence.json: Mudhorn vs Sprigdeer; capture fail then success; defeat) through the real BattleScreen,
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

func _ready() -> void:
	_capture_dir = OS.get_environment("HIRAYA_VFX_CAPTURE")
	_play()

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
		_screen.fx.shown.connect(_on_effect)
		_screen._on_state(b.first)
		_screen._set_status("%s" % b.name)
		await get_tree().create_timer(0.8).timeout
		await _shoot("%s_start" % b.name)
		for st in b.steps:
			# shots are taken at the moment of impact/effect: the screen's director runs while we sample
			await _screen._on_events(str(b.first.id), st.events, st.after)
			await get_tree().create_timer(0.3).timeout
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
	if _capture_dir != "" or OS.get_environment("HIRAYA_VFX_BENCH") != "":
		get_tree().quit()

func _shoot(label: String) -> void:
	if _capture_dir == "":
		return
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	_shots += 1
	img.save_png("%s/%02d_%s.png" % [_capture_dir, _shots, label.replace(" ", "_")])

## Aim screenshots at the effects themselves: a moment after each effect starts (each kind at most a few times, to keep the set small).
func _on_effect(effect: String) -> void:
	if _capture_dir == "" or effect in ["windup", "streak", "dust", "dot_tick"]:
		return
	var key := effect.split(":")[0]
	_last_shot[key] = int(_last_shot.get(key, 0)) + 1
	if int(_last_shot[key]) > 2:
		return
	await get_tree().create_timer(0.09).timeout
	await _shoot(effect)
