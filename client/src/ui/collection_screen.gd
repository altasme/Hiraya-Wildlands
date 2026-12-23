# Journey step 1 of the player-journey plan (ENG, director-approved 2026-12-22): Collection list and Beast details.
# Presentation only. Every value comes from GET /beasts (server-authoritative ownership, species data and readiness); the screen computes nothing about
# combat, price, recovery or progression and offers NO action that needs a mechanic that is not built (taming, party, recovery, harvest, wallet).
# Texts: DES documentation/design/ux/taming_purchase.md ("Captured – can't battle yet"), trainer_center.md (Healthy / Damaged / Fainted / Recovering) and
# ux/README.md (offline line, Money is labelled). Texts marked ENG placeholder are not DES wording.
class_name CollectionScreen
extends Control

signal closed

const TITLE := "Your Beasts"
const T_LOADING := "Loading your Beasts..."
const T_EMPTY := "You have no Beasts yet."                      # ENG placeholder (DES gave no empty-state wording)
const T_OFFLINE := "Can't reach the game. Check your connection."   # DES ux/README.md shared error vocabulary
const T_ERROR := "Something went wrong. Try again."               # DES ux.err.generic
const T_CAPTURED := "Captured – can't battle yet"                # DES taming_purchase.md
const T_STARTER_LOCK := "Starter Beast: it can never be harvested."   # ENG placeholder; the server enforces it (director 2026-12-22)
const T_DEMO_TAME := "Tame (demo)"                              # ENG placeholder; only offered while the server's demo switch is on
const T_DEMO_NOTE := "Demo only: no payment, no reward."        # ENG placeholder
const T_DEMO_REFUSED := "Demo taming is not available."         # ENG placeholder
const T_ADD_PARTY := "Add to party"                              # ENG placeholder (DES party wording pending)
const T_PARTY_ADDED := "Added to your party."                    # ENG placeholder
const T_PARTY_ALREADY := "Already in your party."                # ENG placeholder
const T_PARTY_REFUSED := {"party_too_large": "Your party is full.", "beast_not_ready": "This Beast cannot join the party yet.", "formation_locked": "Finish your battle first."}   # ENG placeholders
const T_RETRY := "Try again"
const T_BACK := "Back"                                           # ENG placeholder
const T_SELECT := "Choose a Beast to see its details."           # ENG placeholder

enum Stage { LOADING, ERROR, EMPTY, LIST }

var api: Node                       # ApiClient
var stage := Stage.LOADING
var beasts: Array = []
var selected_id := ""
var demo_taming := false            # GET /beasts "demoTaming": the server's demo switch (D-DES-080 option B), never decided here
var notice := ""
var ui := UiScale.new()

var _root: VBoxContainer
var _body: Control
var _message: Label

## "elem_flora" -> "Flora". The data only has ids; this is formatting, not a new name.
const PORTRAIT_PATH := "res://assets/beasts/%s/%s__portrait.png"     # approved 512x512 portrait per species (ART)
const CARD_PATH := "res://assets/beasts/%s/%s__card.png"             # approved 512x720 Beast card

## The Beast's portrait or card for its species, or null when no art exists for it (the row then shows text only).
static func species_art(species_id: String, card := false) -> Texture2D:
	var p := (CARD_PATH if card else PORTRAIT_PATH) % [species_id, species_id]
	return load(p) as Texture2D if ResourceLoader.exists(p) else null

static func element_text(id: String) -> String:
	return id.trim_prefix("elem_").capitalize() if id != "" else "Unknown"

static func rarity_text(id: String) -> String:
	return id.capitalize() if id != "" else "Unknown"

## The state badge. Tamed Beasts use DES's Tamer Center words; the battle-readiness comes from the server (`ready`), not from this function.
static func status_text(b: Dictionary) -> String:
	if str(b.get("state", "")) == "captured":
		return T_CAPTURED
	if int(b.get("hp", 0)) <= 0:
		return "Fainted"
	if bool(b.get("recovering", false)):
		return "Recovering"
	if int(b.get("hp", 0)) < int(b.get("maxHp", 0)):
		return "Damaged"
	return "Healthy"

static func ready_text(b: Dictionary) -> String:
	if bool(b.get("ready", false)):
		return "Ready for battle"
	return "Not ready for battle"

static func display_name(b: Dictionary) -> String:
	var nick = b.get("nickname", null)
	return str(nick) if nick != null and str(nick) != "" else DisplayNames.of(str(b.get("speciesId", ""))) if b.has("speciesId") else DisplayNames.clean(str(b.get("name", "")))

static func exp_text(b: Dictionary) -> String:
	var nxt = b.get("expToNext", null)
	return "EXP %d / %d" % [int(b.get("exp", 0)), int(nxt)] if nxt != null else "EXP %d (max level)" % int(b.get("exp", 0))

## Price line for a captured Beast: server value only, ₱ labelled (ux/README.md rule 3). No button: taming is not part of this screen.
static func price_text(b: Dictionary) -> String:
	var c = b.get("tamingPriceCentavos", null)
	if c == null:
		return ""
	var cv := int(c)
	return "Taming price: ₱%d" % (cv / 100) if cv % 100 == 0 else "Taming price: ₱%d.%02d" % [cv / 100, cv % 100]

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui = UiScale.from_viewport(get_viewport())
	var bg := ColorRect.new()
	bg.color = Color("20262c")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	_root = VBoxContainer.new()
	_root.name = "Root"
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var safe := UiScale.safe_insets(get_viewport())
	_root.offset_left = safe.left + 16.0
	_root.offset_top = safe.top + 8.0
	_root.offset_right = -(safe.right + 16.0)
	_root.offset_bottom = -(safe.bottom + 8.0)
	_root.add_theme_constant_override("separation", 12)
	add_child(_root)
	await load_beasts()

func load_beasts() -> void:
	stage = Stage.LOADING
	_render()
	var r: Dictionary = await api.beasts()
	if not r.ok:
		print("[reason] collection: %s" % str(r.get("code", "")))
		stage = Stage.ERROR
		_render(T_OFFLINE if str(r.get("code", "")) == "network" else T_ERROR)
		return
	beasts = r.data.get("beasts", [])
	demo_taming = bool(r.data.get("demoTaming", false))
	stage = Stage.EMPTY if beasts.is_empty() else Stage.LIST
	if selected_id != "" and _find(selected_id).is_empty():
		selected_id = ""
	_render()

func _find(id: String) -> Dictionary:
	for b: Dictionary in beasts:
		if str(b.id) == id:
			return b
	return {}

## Adds a tamed Beast to the party through the server (first free position, else reserve); the answer decides the line shown.
func add_to_party(id: String) -> void:
	var r: Dictionary = await api.add_to_party(id)
	if r.ok:
		notice = T_PARTY_ADDED if bool(r.data.get("added", false)) else T_PARTY_ALREADY
	else:
		notice = str(T_PARTY_REFUSED.get(str(r.get("code", "")), T_ERROR))
	_render()

## Demo taming: asks the server; the screen then reloads the server's view (it never edits a Beast itself).
func demo_tame(id: String) -> void:
	var r: Dictionary = await api.demo_tame(id)
	notice = "" if r.ok else (T_DEMO_REFUSED if str(r.get("code", "")) == "demo_taming_disabled" else T_ERROR)
	await load_beasts()

func select(id: String) -> void:
	selected_id = id
	_render()

func _label(text: String, size: int, parent: Node, node_name := "") -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", size)
	if node_name != "":
		l.name = node_name
	parent.add_child(l)
	return l

func _render(error_text := "") -> void:
	for c in _root.get_children():
		_root.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	_root.add_child(head)
	var t := _label(TITLE, ui.text_px() + 8, head, "Title")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var back := Button.new()
	back.name = "Back"
	back.text = T_BACK
	back.custom_minimum_size = Vector2(ui.tap_px() * 2.5, ui.button_h())
	back.add_theme_font_size_override("font_size", ui.text_px())
	back.pressed.connect(func() -> void: closed.emit())
	head.add_child(back)
	match stage:
		Stage.LOADING:
			_label(T_LOADING, ui.text_px(), _root, "Loading")
		Stage.ERROR:
			_label(error_text, ui.text_px(), _root, "Error")
			var retry := Button.new()
			retry.name = "Retry"
			retry.text = T_RETRY
			retry.custom_minimum_size = Vector2(ui.tap_px() * 3.0, ui.button_h())
			retry.add_theme_font_size_override("font_size", ui.text_px())
			retry.pressed.connect(load_beasts)
			_root.add_child(retry)
		Stage.EMPTY:
			_label(T_EMPTY, ui.text_px(), _root, "Empty")
		Stage.LIST:
			_build_list()

func _build_list() -> void:
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	_root.add_child(split)
	var scroll := ScrollContainer.new()
	scroll.name = "ListScroll"
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_stretch_ratio = 1.0
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	split.add_child(scroll)
	var list := VBoxContainer.new()
	list.name = "List"
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 8)
	scroll.add_child(list)
	for b: Dictionary in beasts:
		var btn := Button.new()
		btn.name = "Beast_" + str(b.id)
		btn.text = "%s   L%d   %s\n%s · %s" % [display_name(b), int(b.level), rarity_text(str(b.rarity)), status_text(b), ready_text(b)]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(0, maxf(ui.button_h() * 1.6, ui.tap_px() * 1.4))
		btn.add_theme_font_size_override("font_size", ui.text_px())
		btn.toggle_mode = true
		var thumb := species_art(str(b.get("speciesId", "")))
		if thumb != null:
			btn.icon = thumb
			btn.expand_icon = true
			btn.add_theme_constant_override("icon_max_width", int(btn.custom_minimum_size.y * 0.9))
		btn.button_pressed = str(b.id) == selected_id
		btn.pressed.connect(select.bind(str(b.id)))
		list.add_child(btn)
	var detail := VBoxContainer.new()
	detail.name = "Details"
	detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail.add_theme_constant_override("separation", 6)
	split.add_child(detail)
	var b := _find(selected_id)
	if b.is_empty():
		_label(T_SELECT, ui.text_px(), detail, "Hint")
		return
	var art := HBoxContainer.new()                  # portrait and card side by side above the text; sized from the tap size so a phone keeps room for the stats
	art.name = "Art"
	art.add_theme_constant_override("separation", 8)
	for card in [false, true]:
		var tex := species_art(str(b.get("speciesId", "")), card)
		if tex != null:
			var tr := TextureRect.new()
			tr.name = "Card" if card else "Portrait"
			tr.texture = tex
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			var h := ui.tap_px() * 2.6
			tr.custom_minimum_size = Vector2(h * (0.711 if card else 1.0), h)
			art.add_child(tr)
	if art.get_child_count() > 0:
		detail.add_child(art)
	_label(display_name(b), ui.text_px() + 6, detail, "Name")
	if str(b.get("nickname", "") if b.get("nickname", null) != null else "") != "":
		_label("Species: %s" % str(b.name), ui.small_px(), detail, "Species")
	_label("%s · %s · Level %d" % [element_text(str(b.element)), rarity_text(str(b.rarity)), int(b.level)], ui.text_px(), detail, "Identity")
	_label(status_text(b), ui.text_px(), detail, "Status")
	_label(ready_text(b), ui.text_px(), detail, "Ready")
	_label(exp_text(b), ui.text_px(), detail, "Exp")
	_label("HP %d / %d   AP max %d" % [int(b.hp), int(b.maxHp), int(b.apMax)], ui.text_px(), detail, "Hp")
	_label("Attack %d   Defense %d   Speed %d" % [int(b.atk), int(b.def), int(b.spd)], ui.text_px(), detail, "Stats")
	_label("Cards: %d equipped, %d unlocked" % [(b.equippedCards as Array).size(), (b.unlockedCards as Array).size()], ui.text_px(), detail, "Cards")
	if str(b.get("obtainedVia", "")) == "starter":
		_label(T_STARTER_LOCK, ui.text_px(), detail, "StarterLock")
	if str(b.get("state", "")) == "tamed":
		var add := Button.new()
		add.name = "AddToParty"
		add.text = T_ADD_PARTY
		add.custom_minimum_size = Vector2(0, ui.tap_px())
		add.add_theme_font_size_override("font_size", ui.text_px())
		add.pressed.connect(func() -> void: add_to_party(str(b.id)))
		detail.add_child(add)
	if demo_taming and str(b.get("state", "")) == "captured":
		var tame := Button.new()
		tame.name = "DemoTame"
		tame.text = T_DEMO_TAME
		tame.custom_minimum_size = Vector2(0, ui.tap_px())
		tame.add_theme_font_size_override("font_size", ui.text_px())
		tame.pressed.connect(func() -> void: demo_tame(str(b.id)))
		detail.add_child(tame)
		_label(T_DEMO_NOTE, ui.small_px(), detail, "DemoNote")
	if notice != "":
		_label(notice, ui.text_px(), detail, "Notice")
	var price := price_text(b)
	if price != "":
		_label(price, ui.text_px(), detail, "Price")
