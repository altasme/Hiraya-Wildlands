# PT-03 / PT-05 (D-ENG-073): player-facing names come from the data, never the raw ids; the starter-kit message uses DES's approved sentence with the granted quantities.
extends GdUnitTestSuite

func test_names_come_from_the_data_without_the_placeholder_marker() -> void:
	assert_str(DisplayNames.of("beast_ph_01")).is_equal("Sprigdeer")
	assert_str(DisplayNames.of("card_leaf_dart")).is_equal("Leaf Dart")
	assert_str(DisplayNames.of("npc_ph_04")).is_equal("Gate Warden")
	assert_str(DisplayNames.of("poi_ph_01")).is_equal("Eel Pool")
	assert_str(DisplayNames.of("status_burn")).is_equal("Burn")
	assert_str(DisplayNames.of("item_essence_capsule")).is_equal("Essence Capsule")

func test_every_species_card_and_tamer_in_the_data_has_a_name_that_is_not_an_id() -> void:
	for id in ["beast_ph_01", "beast_ph_02", "beast_ph_03", "beast_ph_04", "beast_ph_05", "beast_ph_06", "beast_ph_07", "beast_ph_08", "card_basic_attack", "npc_ph_01", "npc_ph_02", "npc_ph_03", "npc_ph_04"]:
		var n := DisplayNames.of(id)
		assert_bool(n != "" and not n.contains("_") and not n.begins_with("PH")).is_true()

func test_an_unknown_id_falls_back_to_a_readable_word_never_the_raw_id() -> void:
	assert_str(DisplayNames.of("beast_zz_new")).is_equal("Zz New")

func test_battle_text_uses_names() -> void:
	var p := BattleEventPlayer.new()
	p.units = {"p0": {"species": "beast_ph_01", "side": "player"}}
	assert_str(p.name_of("p0")).is_equal("Sprigdeer (yours)")

func test_the_starter_kit_message_uses_the_approved_sentence_and_the_granted_quantities() -> void:
	var t := StarterNotice.text([{"itemId": "item_essence_capsule", "qty": 3}, {"itemId": "item_healing_potion", "qty": 1}])
	assert_str(t).is_equal("Your starter Beast is ready. Starter kit: 3 Essence Capsules and 1 Healing Potion.")
	assert_str(StarterNotice.text([])).is_equal("")                       # nothing granted this time (a repeat claim): no message
	assert_str(StarterNotice.text([{"itemId": "item_essence_capsule", "qty": 1}])).is_equal("Your starter Beast is ready. Starter kit: 1 Essence Capsule.")
