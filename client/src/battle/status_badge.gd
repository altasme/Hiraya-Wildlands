# One persistent status marker: an icon whose SHAPE tells the status, its name and the turns left ("Guard 2"). DES review C1/C2/C3/C8:
# the cue never rests on colour alone. Turns come from the server (BattleEventPlayer.units[uid].status_turns); this node only draws them.
class_name StatusBadge
extends Control

const SHAPE_PAD := 2.0
const SHAPES := {
	"shield": [Vector2(0.1, 0.1), Vector2(0.9, 0.1), Vector2(0.9, 0.55), Vector2(0.5, 0.95), Vector2(0.1, 0.55)],
	"chevrons": [Vector2(0.5, 0.05), Vector2(0.95, 0.5), Vector2(0.7, 0.5), Vector2(0.7, 0.95), Vector2(0.3, 0.95), Vector2(0.3, 0.5), Vector2(0.05, 0.5)],
	"drop": [Vector2(0.5, 0.05), Vector2(0.85, 0.55), Vector2(0.7, 0.9), Vector2(0.3, 0.9), Vector2(0.15, 0.55)],
	"flame": [Vector2(0.5, 0.0), Vector2(0.95, 0.95), Vector2(0.05, 0.95)],
	"down": [Vector2(0.5, 0.95), Vector2(0.95, 0.5), Vector2(0.7, 0.5), Vector2(0.7, 0.05), Vector2(0.3, 0.05), Vector2(0.3, 0.5), Vector2(0.05, 0.5)],
	"star": [Vector2(0.5, 0.0), Vector2(0.62, 0.38), Vector2(1.0, 0.5), Vector2(0.62, 0.62), Vector2(0.5, 1.0), Vector2(0.38, 0.62), Vector2(0.0, 0.5), Vector2(0.38, 0.38)],
}

var id := ""                     # status id, or "defend"
var shape := "shield"
var text := ""
var color := Color.WHITE
var icon := 24.0                 # px on the canvas: at least 24 dp on a phone (UiScale)
var font_size := 18

## `turns` < 0 means "no turn count" (Defend lasts until the Beast's next turn, not a number of turns).
func setup(status_id: String, label: String, shape_name: String, tint: Color, turns: int, ui: UiScale = null) -> void:
	if ui != null:
		icon = ui.icon_px()
		font_size = ui.text_px()
	id = status_id
	shape = shape_name
	color = tint
	text = label if turns < 0 else "%s %d" % [label, turns]
	name = "Badge_%s" % status_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var f := ThemeDB.fallback_font
	custom_minimum_size = Vector2(icon + 6.0 + f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x, icon + 2.0)
	queue_redraw()

func _draw() -> void:
	var o := Vector2(1, 1)
	if shape == "brace":
		draw_rect(Rect2(o + Vector2(1, 1), Vector2(icon - 2, icon - 2)), color, false, maxf(3.0, icon / 8.0))        # hollow square: not a status, a stance
	elif SHAPES.has(shape):
		var pts := PackedVector2Array()
		for p in SHAPES[shape]:
			pts.append(o + p * icon)
		draw_colored_polygon(pts, color)
		pts.append(pts[0])
		draw_polyline(pts, Color("2b2118"), 1.5)
	var f := ThemeDB.fallback_font
	var base := Vector2(icon + 6.0, icon * 0.5 + font_size * 0.36)
	draw_string_outline(f, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 4, Color("2b2118"))
	draw_string(f, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("f3e7cf"))
