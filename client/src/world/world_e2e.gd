# ENG-021. End-to-end driver for the integrated encounter flow (review aid, run by tools/world_e2e.sh against a real local server).
# It signs in, hosts the real WorldScene, drives it through its own buttons and checks what the real server answers. Env: HIRAYA_E2E_SCENARIO
# (wild | npc | poi), HIRAYA_E2E_EMAIL, HIRAYA_E2E_PASSWORD, HIRAYA_SHOT_DIR (screenshots), HIRAYA_API_URL / HIRAYA_WS_URL. Prints "E2E ..." lines.
extends Control

var api: ApiClient
var world: WorldScene
var failures := 0
var shots := 0

func _ready() -> void:
	api = ApiClient.new()
	add_child(api)
	var r: Dictionary = await api.login(OS.get_environment("HIRAYA_E2E_EMAIL"), OS.get_environment("HIRAYA_E2E_PASSWORD"))
	_check("login", r.ok)
	world = WorldScene.new()
	world.api = api
	add_child(world)
	_check("world state received", await _wait(func() -> bool: return world.snapshot.has("x"), 10.0))
	await _shot("world")
	match OS.get_environment("HIRAYA_E2E_SCENARIO"):
		"wild": await _wild()
		"npc": await _npc()
		"poi": await _poi()
	print("E2E RESULT scenario=%s failures=%d" % [OS.get_environment("HIRAYA_E2E_SCENARIO"), failures])
	get_tree().quit(1 if failures > 0 else 0)

func _check(what: String, ok: bool) -> void:
	print("E2E %s: %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		failures += 1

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

func _shot(label: String) -> void:
	for i in 4:
		await get_tree().process_frame
	var dir := OS.get_environment("HIRAYA_SHOT_DIR")
	if dir == "":
		return
	shots += 1
	get_viewport().get_texture().get_image().save_png("%s/%s_%02d_%s.png" % [dir, OS.get_environment("HIRAYA_E2E_SCENARIO"), shots, label])

func _screen() -> FormationScreen:
	return world.flow.screen

func _preview_text() -> String:
	var n := _screen().find_child("EnemyPreview", true, false)
	var out := ""
	for l in n.find_children("*", "Label", true, false):
		out += (l as Label).text + "|"
	return out

func _press(node_name: String) -> void:
	(_screen().find_child(node_name, true, false) as Button).pressed.emit()

func _status() -> String:
	return (world.find_child("Status", true, false) as Label).text

# ---- wild: walk until the server starts an encounter, cancel, resume the same one, confirm -----------------------------------------------------------

func _wild() -> void:
	var dir := "right"
	var found := false
	for i in 500:
		await _pause(0.3)
		if world.flow.battle_id != "":
			found = true
			break
		if world.pos.x >= 37:
			dir = "left"
		elif world.pos.x <= 12:
			dir = "right"
		world.step(dir)
	_check("a wild encounter started by walking", found)
	if not found:
		return
	_check("confirmation opened from Pending", await _wait(func() -> bool: return _screen() != null, 6.0))
	var id1 := world.flow.battle_id
	var preview1 := _preview_text()
	_check("the confirmation fills the screen and covers the world", _screen().size == get_viewport().get_visible_rect().size and world.size == _screen().size)
	_check("preview names species and level only", preview1.contains("Lv ") and not preview1.contains("HP") and not preview1.to_lower().contains("rarity"))
	print("E2E info: encounter %s preview %s" % [id1, preview1])
	await _shot("confirm_wild")
	_press("NotNow")
	_check("cancel closes the confirmation", await _wait(func() -> bool: return _screen() == null, 4.0))
	_check("encounter is waiting (Pending) after cancel", await _wait(func() -> bool: return (world.find_child("ResumeEncounter", true, false) as Button).visible, 4.0))
	await _shot("pending_after_cancel")
	var before := world.pos
	for i in 2:
		await _pause(0.4)
		world.step("right" if world.pos.x < 37 else "left")
	await _pause(0.8)
	_check("walking while Pending moves and starts nothing new", world.pos != before and _screen() == null and world.flow.battle_id == "")
	(world.find_child("ResumeEncounter", true, false) as Button).pressed.emit()
	_check("resume reopens the confirmation", await _wait(func() -> bool: return _screen() != null, 6.0))
	_check("same encounter id", world.flow.battle_id == id1)
	_check("same Beast and level", _preview_text() == preview1)
	await _shot("reopened_same_encounter")
	_press("Edit")
	await _pause(0.5)
	await _shot("formation_editor")
	_press("Edit")
	await _pause(0.3)
	_press("Fight")
	_check("Fight starts the battle", await _wait(func() -> bool: return world._battle != null and world._battle._battle_id == id1, 8.0))
	await _pause(1.5)
	await _shot("battle_started")
	var b: BattleScreen = world._battle
	var first_foe := ""
	for uid in b.model.units:
		if b.model.units[uid].side == "enemy":
			first_foe = uid
	print("E2E info: viewport %s battle %s hud %s stage %s window %s safe %s screen %s ui_per_dp %.2f art_k %.3f" % [get_viewport().get_visible_rect().size, b.size, b._root.size, b._stage.size, DisplayServer.window_get_size(), DisplayServer.get_display_safe_area(), DisplayServer.screen_get_size(), b.ui.canvas_per_dp, b._art_k])
	b._inspect(first_foe)
	await _pause(0.6)
	await _shot("battle_inspect")
	b._close_inspect()

# ---- npc: stepping into sight opens the confirmation; cancel leaves it available ---------------------------------------------------------------------

func _npc() -> void:
	world.step("left")
	_check("NPC sight opens the confirmation", await _wait(func() -> bool: return _screen() != null, 8.0))
	_check("NPC preview shows the NPC", _preview_text().contains("Trail Scout"))
	_check("no wild line for an NPC", not _screen().find_child("StaysNote", true, false))
	await _shot("confirm_npc")
	_press("NotNow")
	_check("cancel closes it", await _wait(func() -> bool: return _screen() == null, 4.0))
	_check("not a waiting encounter", not (world.find_child("ResumeEncounter", true, false) as Button).visible and _status() == "Cancelled.")
	await _shot("cancelled")
	await _pause(0.4)
	world.step("left")
	var again := await _wait(func() -> bool: return _screen() != null, 8.0)
	print("E2E info: after the second step: %s at %s" % [_status(), world.pos])
	_check("the NPC challenges again (nothing consumed)", again)
	if not again:
		return
	_press("NotNow")
	_check("cancel again", await _wait(func() -> bool: return _screen() == null, 4.0))

# ---- poi: interact opens the confirmation; cancel does not use the point up --------------------------------------------------------------------------

func _poi() -> void:
	var b := world.find_child("Poi_poi_ph_01", true, false)
	_check("the discovery point is listed", b != null)
	world.interact_poi("poi_ph_01")
	_check("interact opens the confirmation", await _wait(func() -> bool: return _screen() != null, 8.0))
	await _shot("confirm_poi")
	_press("NotNow")
	_check("cancel closes it", await _wait(func() -> bool: return _screen() == null, 4.0))
	_check("not a waiting encounter", not (world.find_child("ResumeEncounter", true, false) as Button).visible)
	await _pause(0.5)
	world.interact_poi("poi_ph_01")
	_check("still available after cancel", await _wait(func() -> bool: return _screen() != null, 8.0))
	await _shot("confirm_poi_again")
	_press("NotNow")
