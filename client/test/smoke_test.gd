# ENG-001c: proves the client suite runs headless on the pinned Godot + GdUnit4.
# Replace with real UI/event-player tests from ENG-011 on.
extends GdUnitTestSuite

func test_engine_is_pinned_version() -> void:
	var info := Engine.get_version_info()
	assert_int(info.major).is_equal(4)
	assert_int(info.minor).is_equal(8)
	assert_str(info.status).is_equal("stable")

func test_display_settings_follow_d19() -> void:
	assert_int(ProjectSettings.get_setting("display/window/size/viewport_width")).is_equal(1920)
	assert_int(ProjectSettings.get_setting("display/window/size/viewport_height")).is_equal(1080)
	assert_str(ProjectSettings.get_setting("display/window/stretch/mode")).is_equal("canvas_items")
	assert_str(ProjectSettings.get_setting("display/window/stretch/aspect")).is_equal("expand")
