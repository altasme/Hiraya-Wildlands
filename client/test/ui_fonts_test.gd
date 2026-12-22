extends GdUnitTestSuite
## KI-ENG-039: the symbol font is a fallback of the default UI font, so ▲ ▼ ▶ do not render as boxes on Web.

func test_symbol_font_covers_the_glyphs_the_ui_uses() -> void:
	for ch in ["▲", "▼", "▶", "−", "₱"]:
		assert_bool(UiFonts.SYMBOLS.has_char(ch.unicode_at(0))).is_true()

func test_the_default_font_falls_back_to_it_once() -> void:
	var f := FontFile.new()
	UiFonts.install(f)
	UiFonts.install(f)
	assert_int(f.fallbacks.size()).is_equal(1)
	assert_bool(ThemeDB.fallback_font.fallbacks.has(UiFonts.SYMBOLS)).is_true()
