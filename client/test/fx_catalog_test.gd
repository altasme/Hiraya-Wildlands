# VFX prototype: effect selection comes from card DATA and server event numbers, nothing else (FxCatalog is pure).
extends GdUnitTestSuite

var cat: FxCatalog

func before_test() -> void:
	cat = FxCatalog.load_default()

func test_the_exported_card_data_loads() -> void:
	assert_bool(cat.cards.size() >= 25).is_true()
	assert_bool(cat.cards.has("card_basic_attack")).is_true()

func test_basic_attack_is_the_physical_set() -> void:
	var p := cat.plan("card_basic_attack")
	assert_str(p.kind).is_equal("physical")
	assert_bool(p.area).is_false()

func test_ground_stomp_is_a_terra_area_effect() -> void:
	var p := cat.plan("card_ground_stomp")
	assert_str(p.kind).is_equal("elemental")
	assert_str(p.element).is_equal("elem_terra")
	assert_bool(p.area).is_true()
	assert_bool(p.designed).is_true()

func test_leaf_dart_is_the_flora_swirl() -> void:
	var p := cat.plan("card_leaf_dart")
	assert_str(p.kind).is_equal("elemental")
	assert_str(p.shape).is_equal("swirl")
	assert_bool(p.designed).is_true()

func test_other_elements_are_reported_as_not_designed_yet() -> void:
	var p := cat.plan("card_shock_coil")      # Volt: no recipe in this prototype
	assert_str(p.kind).is_equal("elemental")
	assert_bool(p.designed).is_false()

func test_support_and_defensive_cards_are_chosen_by_their_effects() -> void:
	assert_str(cat.plan("card_iron_guard").kind).is_equal("guard")
	assert_str(cat.plan("card_soft_bloom").kind).is_equal("heal")
	assert_str(cat.plan("card_rune_boon").kind).is_equal("empower")
	assert_bool(cat.plan("card_bloom_haze").area).is_true()

func test_an_unknown_card_shows_nothing() -> void:
	var p := cat.plan("card_does_not_exist")
	assert_str(p.kind).is_equal("none")
	assert_bool(p.known).is_false()

func test_effectiveness_only_changes_intensity_and_wording() -> void:
	assert_float(FxCatalog.scale_for(125)).is_equal(1.2)
	assert_float(FxCatalog.scale_for(80)).is_equal(0.8)
	assert_float(FxCatalog.scale_for(100)).is_equal(1.0)
	assert_str(FxCatalog.strength_tag(125)).is_equal("▲ Strong hit +25%")
	assert_str(FxCatalog.strength_tag(80)).is_equal("▼ Resisted −20%")
	assert_str(FxCatalog.strength_tag(100)).is_equal("")
	assert_str(FxCatalog.shake_for(100, false).label).is_equal("small")
	assert_str(FxCatalog.shake_for(125, false).label).is_equal("large")
	assert_str(FxCatalog.shake_for(100, true).label).is_equal("large")

func test_every_element_has_an_accent() -> void:
	for e in ["elem_pyro", "elem_aqua", "elem_terra", "elem_volt", "elem_aero", "elem_cryo", "elem_umbra", "elem_lux", "elem_arcane", "elem_venom", "elem_flora", "elem_mecha"]:
		assert_bool(FxCatalog.ACCENTS.has(e)).is_true()
