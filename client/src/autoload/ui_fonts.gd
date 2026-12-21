extends Node
## Registers the bundled symbol font as a fallback of the default UI font (KI-ENG-039).
## Browsers give Godot no system-font fallback, so glyphs the built-in font lacks (▲ ▼ ▶ −) rendered
## as empty boxes on Web. The subset in assets/fonts/ui_symbols.ttf covers exactly those glyphs.

const SYMBOLS := preload("res://assets/fonts/ui_symbols.ttf")

func _init() -> void:
	install(ThemeDB.fallback_font)

## Idempotent: adds SYMBOLS to `font`'s fallbacks once.
static func install(font: Font) -> void:
	if font == null or font.fallbacks.has(SYMBOLS):
		return
	var list: Array[Font] = font.fallbacks.duplicate()
	list.append(SYMBOLS)
	font.fallbacks = list
