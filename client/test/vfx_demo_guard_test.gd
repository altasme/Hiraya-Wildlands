extends GdUnitTestSuite
# D-ENG-049: the VFX demo may produce new review outputs but never overwrites existing review evidence.

const Demo := preload("res://src/battle/vfx_demo.gd")

func test_an_existing_review_file_is_not_writable_and_a_new_one_is() -> void:
	assert_bool(Demo.may_write("res://test/fixtures/vfx_sequence.json")).is_false()
	assert_bool(Demo.may_write("res://test/fixtures/does_not_exist_%d.png" % Time.get_ticks_usec())).is_true()

func test_provenance_names_the_frozen_fixture_and_its_hash() -> void:
	var p: String = Demo.provenance()
	assert_str(p).contains("vfx_sequence.json")
	assert_str(p).contains("b38874f582f86e449aef99f0901ca596fa327644949c68ac1d293ea88180979d")
	assert_str(p).contains("frozen")
