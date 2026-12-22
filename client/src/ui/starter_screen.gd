# VS-1 new-player journey, step 1 (ENG, D-ENG-051): "Choose your first Beast". A new Tamer has no Beast, so without this screen the
# world answers `no_beasts` and no battle is reachable. Flow and texts: documentation/design/ux/tamer_creation.md (starter pick) and
# taming_purchase.md, both DES, PROPOSED (D-23, Q-B1); price from the server (CLIENT-APPROVED 300 PHP, never hardcoded here).
# Pick -> confirm -> waiting for payment -> tamed. Nothing shows "tamed" until the server says the purchase is fulfilled.
# NOT built yet (no data in the client): role text, card names, element ▲/▼ hints, Beast art; the starter kit (3 capsules + 1 potion) is DD-1, ON HOLD.
# DIRECTOR DECISION 2026-12-22: the starter is FREE. The player picks exactly one of the starter species and the server grants it directly (POST /starters/claim):
# already tamed and battle-ready, permanently unharvestable. The paid path below (`pay`, polling, sandbox button) is kept DORMANT and unreachable from the buttons
# (the purchase endpoints and SKU stay on the server); it is not part of the first-hour journey any more.
class_name StarterScreen
extends FormScreen

const BANNER := "Test build. Payments are simulated; no real money is used."                 # DES vs1_first_session.md §2 step 1 (PROPOSED)
const TITLE := "Choose your first Beast"
const CAN_NOT_CHANGE := "You can't change the choice later."
const T_PAYMENTS_OFF := "Purchases are not available yet."
const T_EMPTY := "Starter Beasts are not available yet."
const T_FREE := "Your first Beast is free."                                                          # ENG placeholder (director 2026-12-22)
const T_READY := "It is ready for battle."                                                       # ENG placeholder
const T_ALREADY := "You already have your first Beast."                                          # ENG placeholder
const T_FAILED := "Payment didn't go through. You were not charged."
const T_IN_PROGRESS := "You already have a payment in progress for this Beast."
const T_OFFLINE := "Can't reach the game"
const T_WAITING := "Waiting for payment"
const T_CONTINUE_NO_BEAST := "Buy your first Beast when purchases open"                          # DES: persistent notice when payments are disabled
const SANDBOX_BUTTON := "PH: Simulate payment (test build)"                                       # ENG placeholder, not DES wording
const POLL_SECONDS := 3.0
const POLL_MAX := 20                                                                             # 60 s, then "keeps checking when the screen is open"

enum Stage { LOADING, PICK, CONFIRM, WAITING, DONE }

var stage := Stage.LOADING
var starters: Array = []
var payments_off := false
var selected := ""                       # species id
var kit: Array = []                      # what the free-starter claim granted (server `kit`), told to the player on the Done screen (PT-05)
var purchase_id := ""
var _polls := 0
var _timer: Timer

## True when the Tamer owns no Beast yet and must pick a starter (reply of GET /beasts).
static func needed(beasts_reply: Dictionary) -> bool:
	return bool(beasts_reply.get("ok", false)) and beasts_reply.data.get("beasts", []).is_empty()

## The server wants a UUID as the idempotency key (found by the live-server test; a fake transport did not catch it). It is derived from the species so
## that a retry or a restart after closing the app resumes the SAME purchase instead of making a second one (the purchase key is unique per account).
static func idem_key(species: String) -> String:
	var h := ("hiraya-starter-" + species).sha256_text()
	return "%s-%s-4%s-8%s-%s" % [h.substr(0, 8), h.substr(8, 4), h.substr(13, 3), h.substr(17, 3), h.substr(20, 12)]

static func price_text(centavos: int) -> String:
	return "₱%d" % (centavos / 100) if centavos % 100 == 0 else "₱%d.%02d" % [centavos / 100, centavos % 100]

func _ready() -> void:
	super._ready()
	_timer = Timer.new()
	_timer.wait_time = POLL_SECONDS
	_timer.timeout.connect(poll_once)
	add_child(_timer)
	await load_starters()

func load_starters() -> void:
	stage = Stage.LOADING
	_render()
	var r: Dictionary = await session.api.starters()
	if not r.ok:
		stage = Stage.PICK
		_render()
		show_error(T_OFFLINE if r.code == "network" else _text_for(r.code))
		return
	starters = r.data.starters
	stage = Stage.PICK
	_render()
	if starters.is_empty():
		show_error(T_EMPTY)

func chosen() -> Dictionary:
	for s: Dictionary in starters:
		if str(s.speciesId) == selected:
			return s
	return {}

func _render() -> void:
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	_title(TITLE)
	var banner := Label.new()
	banner.name = "Banner"
	banner.text = BANNER
	banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_card.add_child(banner)
	match stage:
		Stage.LOADING:
			_footer("", "")
			_primary.visible = false
			_link.visible = false
		Stage.PICK:
			for s: Dictionary in starters:
				var b := Button.new()
				b.name = "Pick_" + str(s.speciesId)
				b.toggle_mode = true
				b.button_pressed = str(s.speciesId) == selected
				b.text = "%s · %s · HP %d · AP %d" % [FormationScreen.beast_name(str(s.speciesId)), str(s.element).capitalize(), int(s.maxHp), int(s.apMax)]
				b.custom_minimum_size = Vector2(0, 56)
				b.pressed.connect(func() -> void: pick(str(s.speciesId)))
				_card.add_child(b)
			var hint := Label.new()
			hint.text = CAN_NOT_CHANGE
			_card.add_child(hint)
			_footer("Choose this Beast", "Continue without a Beast")
			_primary.disabled = selected == ""
			_link.visible = payments_off
		Stage.CONFIRM:
			var q := Label.new()
			q.name = "Question"
			q.text = "Choose %s as your first Beast?" % FormationScreen.beast_name(selected)
			_card.add_child(q)
			var free := Label.new()
			free.name = "Free"
			free.text = T_FREE
			_card.add_child(free)
			var once := Label.new()
			once.text = CAN_NOT_CHANGE
			_card.add_child(once)
			_footer("Choose", "Cancel")
		Stage.WAITING:
			var w := Label.new()
			w.name = "Waiting"
			w.text = T_WAITING
			_card.add_child(w)
			var sim := Button.new()
			sim.name = "Simulate"
			sim.text = SANDBOX_BUTTON
			sim.pressed.connect(simulate_payment)
			_card.add_child(sim)
			_footer("", "Close")
			_primary.visible = false
		Stage.DONE:
			var d := Label.new()
			d.name = "Done"
			d.text = "%s is tamed!" % FormationScreen.beast_name(selected)
			_card.add_child(d)
			var n := Label.new()
			n.text = T_READY
			_card.add_child(n)
			if StarterNotice.text(kit) != "":
				var k := Label.new()
				k.name = "KitNote"
				k.text = StarterNotice.text(kit)
				k.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				_card.add_child(k)
			_footer("Done", "")
			_link.visible = false

func _price(s: Dictionary) -> String:
	return price_text(int(s.priceCentavos)) if s.get("priceCentavos") != null else "?"

func pick(species: String) -> void:
	selected = species
	if stage == Stage.PICK:
		_render()

func _on_primary() -> void:
	match stage:
		Stage.PICK:
			if selected == "":
				return
			stage = Stage.CONFIRM
			_render()
		Stage.CONFIRM:
			await claim()
		Stage.DONE:
			finished.emit("ready")

func _on_link() -> void:
	match stage:
		Stage.PICK:
			finished.emit("ready_without_beast")
		Stage.CONFIRM, Stage.WAITING:
			_timer.stop()
			stage = Stage.PICK
			_render()

## The free starter: asks the server to grant the chosen species. A double tap or a retry is safe (the server grants once and answers the same Beast).
func claim() -> void:
	if _busy or selected == "":
		return
	_set_busy(true)
	var r: Dictionary = await session.api.claim_starter(selected)
	_set_busy(false)
	if not r.ok:
		stage = Stage.PICK
		_render()
		var code := str(r.get("code", ""))
		if code == "starter_already_chosen" or code == "starter_already_purchased":
			show_error(T_ALREADY)
		else:
			show_error(T_OFFLINE if code == "network" else _text_for(code))
		return
	kit = (r.data as Dictionary).get("kit", []) if r.data is Dictionary else []
	stage = Stage.DONE
	_render()

## DORMANT paid path (not reachable from the buttons). Creates the purchase (same idempotency key for the same species, so a retry or a restart resumes it) and waits for the server.
func pay() -> void:
	if _busy:
		return
	_set_busy(true)
	var r: Dictionary = await session.api.create_purchase("sku_starter_beast", selected, idem_key(selected))
	_set_busy(false)
	if not r.ok:
		stage = Stage.PICK
		_render()
		if r.code == "payments_disabled":
			payments_off = true
			_link.visible = true
		show_error(T_OFFLINE if r.code == "network" else _text_for(str(r.code)))
		return
	purchase_id = str(r.data.purchase.id)
	if str(r.data.purchase.status) == "fulfilled":
		stage = Stage.DONE
		_render()
		return
	stage = Stage.WAITING
	_polls = 0
	_render()
	_timer.start()

func simulate_payment() -> void:
	var r: Dictionary = await session.api.sandbox_pay(purchase_id)
	if not r.ok:
		show_error(_text_for(str(r.code)))
		return
	await poll_once()

## Asks the server about the purchase. Success only when the server says `fulfilled`; no optimistic update.
func poll_once() -> void:
	if stage != Stage.WAITING:
		return
	_polls += 1
	var r: Dictionary = await session.api.purchase(purchase_id)
	if not r.ok:
		return
	match str(r.data.purchase.status):
		"fulfilled":
			_timer.stop()
			stage = Stage.DONE
			_render()
		"failed", "expired":
			_timer.stop()
			stage = Stage.CONFIRM
			_render()
			show_error(T_FAILED)

## Texts DES approved for these codes; everything else gets the neutral fallback and is logged, never shown raw (R-ENG-014/016).
static func _text_for(code: String) -> String:
	match code:
		"payments_disabled": return T_PAYMENTS_OFF
		"not_configured": return T_EMPTY
		"starter_already_purchased", "purchase_in_progress": return T_IN_PROGRESS
		"network": return T_OFFLINE
	print("[reason] starter flow: %s has no approved player text" % code)
	return FormationScreen.FALLBACK_TEXT
