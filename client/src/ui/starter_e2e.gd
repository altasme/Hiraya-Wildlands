# ENG D-ENG-052. Live-server driver for the starter flow (review aid, run by tools/starter_e2e.sh against a REAL local server and a throwaway
# database). Drives the real Boot routing and the real StarterScreen with the real ApiClient over HTTP. Env: HIRAYA_E2E_SCENARIO, HIRAYA_E2E_EMAIL,
# HIRAYA_E2E_PASSWORD, HIRAYA_API_URL / HIRAYA_WS_URL. Scenarios: payments_off | payments_on | pending_resume | returning. Prints "E2E ..." lines.
extends Control

var failures := 0
var session: Node
var boot: Control

func _ready() -> void:
	session = get_node("/root/Session")
	var sc := OS.get_environment("HIRAYA_E2E_SCENARIO")
	var email := OS.get_environment("HIRAYA_E2E_EMAIL")
	var pw := OS.get_environment("HIRAYA_E2E_PASSWORD")
	var r: Dictionary = await session.api.login(email, pw)
	_check("login", r.ok)
	if sc != "returning" and sc != "":
		var t: Dictionary = await session.api.create_tamer("E2E_%s" % sc.substr(0, 8), {"body_type": "body_ph_01", "skin_tone": "skin_ph_01", "hair_style": "hair_ph_01", "hair_color": "color_ph_01", "outfit": "outfit_ph_01"})
		_check("tamer created through the API", t.ok)
	_check("profile says ready", await session.load_profile() == "ready")
	boot = load("res://src/ui/boot.gd").new()
	boot.session = session
	add_child(boot)
	await _settle()
	await boot._go("ready")
	await _settle()
	match sc:
		"payments_off": await _payments_off()
		"free_starter": await _free_starter()
		"payments_on": await _payments_on()
		"pending_resume": await _pending_resume()
		"returning": await _returning()
	print("E2E RESULT scenario=%s failures=%d" % [sc, failures])
	get_tree().quit(1 if failures > 0 else 0)

func _check(what: String, ok: bool) -> void:
	print("E2E %s: %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		failures += 1

func _settle() -> void:
	for i in 12:
		await get_tree().process_frame

## The screen fetches its starters over HTTP after it appears: wait for that, as a player's eyes do, before acting.
func _starter() -> StarterScreen:
	var s := boot._current as StarterScreen
	var t := 0.0
	while s != null and (s.stage != StarterScreen.Stage.PICK or s.starters.is_empty()) and t < 10.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	return s

func _owned() -> Array:
	var r: Dictionary = await session.api.beasts()
	return r.data.beasts if r.ok else []

func _payments_off() -> void:
	var s := await _starter()
	_check("a new Tamer with no Beast lands on the starter pick (not the world)", s != null)
	_check("three starters listed from the server", s.starters.size() == 3)
	_check("server price is 30000 centavos on every starter", s.starters.all(func(x: Dictionary) -> bool: return int(x.priceCentavos) == 30000))
	s.pick("beast_ph_01")
	s._on_primary()
	await _settle()
	_check("confirm line is the free choice (the paid path is dormant)", (s.find_child("Question", true, false) as Label).text == "Choose Beast Ph 01 as your first Beast?")
	await s.pay()
	await _settle()
	_check("payments flag off: 'Purchases are not available yet.'", s.error_text() == "Purchases are not available yet.")
	_check("no Beast was created", (await _owned()).is_empty())
	_check("Continue without a Beast is offered", (s.find_child("Link", true, false) as Button).visible)
	s._on_link()
	await _settle()
	_check("the player enters the world only through that explicit choice", boot._current is WorldScene)

func _payments_on() -> void:
	var s := await _starter()
	_check("starter pick shown", s != null)
	s.pick("beast_ph_02")
	s._on_primary()
	await s.pay()
	await _settle()
	print("E2E info: stage=%d error='%s' purchase_id='%s'" % [s.stage, s.error_text(), s.purchase_id])
	_check("purchase created and PENDING: waiting, not tamed", s.stage == StarterScreen.Stage.WAITING)
	_check("still no Beast while pending", (await _owned()).is_empty())
	var pid: String = s.purchase_id
	await s.poll_once()
	_check("polling a pending purchase does not advance", s.stage == StarterScreen.Stage.WAITING)
	_check("the player is still on the starter screen, not the world", boot._current is StarterScreen)
	await s.simulate_payment()
	await _settle()
	_check("after the server fulfils it the screen says tamed", s.stage == StarterScreen.Stage.DONE)
	var owned: Array = await _owned()
	_check("exactly one tamed L1 Beast of the chosen species", owned.size() == 1 and owned[0].speciesId == "beast_ph_02" and owned[0].state == "tamed" and int(owned[0].level) == 1)
	var again: Dictionary = await session.api.create_purchase("sku_starter_beast", "beast_ph_02", StarterScreen.idem_key("beast_ph_02"))
	_check("a retry with the same key returns the same purchase (no second charge)", again.ok and str(again.data.purchase.id) == pid)
	var other: Dictionary = await session.api.create_purchase("sku_starter_beast", "beast_ph_01", StarterScreen.idem_key("beast_ph_01"))
	_check("a second starter is refused (one per account)", not other.ok and other.code == "starter_already_purchased")
	s._on_primary()
	await _settle()
	var center: Dictionary = await session.api.recovery_center()
	var potions := 0
	if center.ok:
		for it: Dictionary in center.data.center.items:
			if it.itemId == "item_healing_potion":
				potions = int(it.qty)
	_check("the server reports the 1 Healing Potion of the kit", potions == 1)
	_check("only now does the player enter the world", boot._current is WorldScene)
	_check("still exactly one Beast after entering", (await _owned()).size() == 1)

func _pending_resume() -> void:
	var s := await _starter()
	s.pick("beast_ph_03")
	s._on_primary()
	await s.pay()
	var pid: String = s.purchase_id
	_check("pending purchase created", s.stage == StarterScreen.Stage.WAITING)
	# the app is closed here: a fresh Boot (a new login) must come back to the starter pick, and paying again resumes the SAME purchase
	boot.queue_free()
	await _settle()
	boot = load("res://src/ui/boot.gd").new()
	boot.session = session
	add_child(boot)
	await _settle()
	await boot._go("ready")
	await _settle()
	var s2 := await _starter()
	_check("after a restart a Tamer with only a pending purchase returns to the starter pick", s2 != null)
	s2.pick("beast_ph_03")
	s2._on_primary()
	await s2.pay()
	_check("paying again resumes the same purchase", s2.purchase_id == pid)
	_check("and it is still pending: no Beast yet", (await _owned()).is_empty())

func _returning() -> void:
	_check("an account that already owns a Beast skips the starter pick", boot._current is WorldScene)
	_check("it still owns exactly its Beasts", (await _owned()).size() == 1)
	# Collection list and Beast details against the real server (director-approved journey step 1)
	var world := boot._current as WorldScene
	world.open_collection()
	var scr: CollectionScreen = world._collection
	var t := 0.0
	while scr != null and scr.stage == CollectionScreen.Stage.LOADING and t < 10.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	_check("the Collection screen lists the one owned Beast", scr != null and scr.stage == CollectionScreen.Stage.LIST and scr.beasts.size() == 1)
	var b: Dictionary = scr.beasts[0]
	scr.select(str(b.id))
	await _settle()
	var species: String = (scr.find_child("Identity", true, false) as Label).text
	_check("details show server data: name, element, rarity, level (%s)" % species, str(b.name) != "" and species.contains("Level %d" % int(b.level)) and not species.contains("Unknown"))
	var want := "Healthy" if int(b.hp) == int(b.maxHp) else "Damaged"      # the seeded Beast has hp %d of max %d: the screen must say what the server's numbers say
	_check("status matches the server numbers (hp %d / %d -> %s) and readiness is the server's" % [int(b.hp), int(b.maxHp), want],
		(scr.find_child("Status", true, false) as Label).text == want and (scr.find_child("Ready", true, false) as Label).text == ("Ready for battle" if bool(b.ready) else "Not ready for battle") and bool(b.ready))
	scr.closed.emit()
	await _settle()
	_check("closing returns to the world", world._collection == null)

## Director 2026-12-22: the starter is free. Payments stay OFF. The player picks one starter and gets it for free, once, tamed and unharvestable.
func _free_starter() -> void:
	var s := await _starter()
	_check("starter pick shown", s != null)
	s.pick("beast_ph_03")
	s._on_primary()
	_check("confirm says the starter is free", (s.find_child("Free", true, false) as Label).text == "Your first Beast is free.")
	s._on_primary()
	await _settle()
	_check("the free starter is granted: screen says done", s.stage == StarterScreen.Stage.DONE)
	var owned: Array = await _owned()
	_check("exactly one Beast, the chosen species, tamed, obtained as starter", owned.size() == 1 and str(owned[0].speciesId) == "beast_ph_03" and str(owned[0].state) == "tamed" and str(owned[0].obtainedVia) == "starter")
	var again: Dictionary = await session.api.claim_starter("beast_ph_03")
	_check("a repeat claim is a no-op (same Beast, granted false)", again.ok and not bool(again.data.granted) and str(again.data.beast.id) == str(owned[0].id))
	var other: Dictionary = await session.api.claim_starter("beast_ph_01")
	_check("a different species is refused", not other.ok and str(other.code) == "starter_already_chosen")
	_check("still exactly one Beast", (await _owned()).size() == 1)
	var pay: Dictionary = await session.api.create_purchase("sku_starter_beast", "beast_ph_01", StarterScreen.idem_key("beast_ph_01"))
	_check("payments are still off", not pay.ok and str(pay.code) == "payments_disabled")
	var h: Dictionary = await session.api.harvest(str(owned[0].id), "00000000-0000-4000-8000-000000000001", 1)
	_check("the starter cannot be harvested (server refuses)", not h.ok and str(h.code) == "starter_not_harvestable")
