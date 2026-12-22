# Gate 0 loader MOCK (ART, H-ART-0146). NOT part of the game, NOT in client/. Run from a scratch project:
#   godot --path <scratch> --rendering-driver opengl3 --script chunk_loader_mock.gd -- <master.png> <chunks_dir_g4> <chunks_dir_g0> <out_dir>
# Draws the SAME camera view three ways at the real fractional screen scale (1920/(17*128) = 0.882): (a) one big master texture, (b) chunks with a gutter, (c) chunks without a gutter,
# and saves PNGs; compare_godot_render.py measures the difference. Shows why the gutter is needed and that chunk drawing reproduces the single-texture result.
extends SceneTree
const PPT := 128.0
class View extends Node2D:
	var mode := "single"
	var master: Texture2D
	var chunks: Array = []          # {tex, x_px, y_px, w, h, g}
	var cam := Vector2.ZERO         # world px (top-left of the view, in master px)
	var s := 1.0
	var clip_uv := true
	func _draw() -> void:
		if mode == "single":
			draw_texture_rect_region(master, Rect2(Vector2.ZERO, Vector2(1920, 1080)), Rect2(cam, Vector2(1920, 1080) / s))
			return
		for c in chunks:
			var r := Rect2(Vector2(c.x_px, c.y_px), Vector2(c.w, c.h))
			if not r.intersects(Rect2(cam, Vector2(1920, 1080) / s)):
				continue
			draw_texture_rect_region(c.tex, Rect2((r.position - cam) * s, r.size * s), Rect2(Vector2(c.g, c.g), r.size), Color.WHITE, false, clip_uv)   # clip_uv=false lets linear filtering read the gutter (real neighbour pixels); the default true clamps to the region and shows seams
func _load_chunks(dir: String) -> Array:
	var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/manifest.json"))
	var out: Array = []
	for c in m.chunks:
		var img := Image.load_from_file(dir + "/" + str(c.file))
		out.append({"tex": ImageTexture.create_from_image(img), "x_px": c.x_px, "y_px": c.y_px, "w": c.w, "h": c.h, "g": c.gutter_px})
	return out
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(1920, 1080)
	var v := View.new()
	v.s = 1920.0 / (17.0 * PPT)
	v.master = ImageTexture.create_from_image(Image.load_from_file(a[0]))
	var g4 := _load_chunks(a[1])
	var g0 := _load_chunks(a[2])
	print("max texture size: ", RenderingServer.get_rendering_device() if false else "n/a (compat renderer)", " master ", v.master.get_size())
	root.add_child(v)
	await process_frame
	var cams := [Vector2(1021.5, 300.25), Vector2(1900.3, 700.7), Vector2(2111.1, 200.9), Vector2(3000.77, 450.4), Vector2(1013.0, 512.0), Vector2(0, 0), Vector2(3072, 512)]
	var i := 0
	for cam in cams:
		v.cam = cam
		for m in ["single", "g4", "g0"]:
			v.mode = "single" if m == "single" else "chunks"
			v.chunks = g4 if m == "g4" else g0
			v.clip_uv = (m != "g4")
			v.queue_redraw()
			await process_frame
			await process_frame
			root.get_texture().get_image().save_png("%s/cam%d_%s.png" % [a[3], i, m])
		i += 1
	quit()
