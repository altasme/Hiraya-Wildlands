# DES prototype runner: `godot --path client res://scenes/recovery_demo.tscn -- mixed|healthy|defeat|empty`. Mock data only. Ticks the mock clock 1 s per second.
extends Control

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var mock := RecoveryMock.scenario(args[0] if args.size() > 0 else "mixed")
	var s := RecoverySummaryScreen.new()
	s.source = mock
	s.closed.connect(func() -> void: get_tree().quit())
	add_child(s)
	var t := Timer.new()
	t.wait_time = 1.0
	t.autostart = true
	t.timeout.connect(func() -> void: mock.advance(1))
	add_child(t)
	var shot := OS.get_environment("HIRAYA_SHOT")        # review aid: save one PNG after 1.5 s and quit (EMULATION in a container, layout only)
	if shot != "":
		get_tree().create_timer(1.5).timeout.connect(func() -> void:
			get_viewport().get_texture().get_image().save_png(shot)
			get_tree().quit())
