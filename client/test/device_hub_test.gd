# ENG-023: the device-capture hub opens every capture scene and returns to the menu (no server, no network).
extends GdUnitTestSuite

func test_hub_opens_each_scene_and_comes_back() -> void:
	var host := Control.new()
	host.size = Vector2(2460, 1080)
	auto_free(host)
	add_child(host)
	var hub: Control = (load("res://scenes/device_hub.tscn") as PackedScene).instantiate()
	host.add_child(hub)
	await get_tree().process_frame
	var back := hub.find_child("HubButton", true, false) as Button
	assert_bool(back.visible).is_false()
	for e in DeviceHub.ENTRIES:
		hub.open_scene(e[1])
		for i in 3:
			await get_tree().process_frame
		assert_bool(back.visible).is_true()
		assert_object(hub._open).is_not_null()
		hub.close_scene()
		await get_tree().process_frame
		assert_bool(hub._menu.visible).is_true()
		assert_bool(back.visible).is_false()
