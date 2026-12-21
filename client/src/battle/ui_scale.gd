# Size rules for the battle UI on a phone (DES D-DES-032, PROPOSED, to be confirmed on a physical device): status icon >= 24 dp, text and turn
# digit >= 12 sp, tap target >= 48 dp. The canvas is 1920x1080 (stretch canvas_items, expand), so "canvas px per dp" depends on the screen:
#   canvas_per_dp = canvas_width / (window_width_px / density)      density = dpi / 160 on Android
# On a 1080-tall phone the canvas is as wide as the screen in pixels, so canvas_per_dp equals the density (e.g. 2.625 at 420 dpi).
# Desktop (density 1) keeps floors so it never gets smaller than the approved desktop sizes.
# HIRAYA_UI_DEVICE_DENSITY=<n> emulates a phone's reported density but keeps the real formula (use with a small window such as 1640x720); EMULATION too.
# HIRAYA_UI_DENSITY=<n> forces the density (an EMULATION used for screenshots in the container; it proves layout, not device legibility).
class_name UiScale
extends RefCounted

const ICON_DP := 28.0        # at least 24 dp required
const TEXT_SP := 14.0        # at least 12 sp required
const SMALL_SP := 12.0       # names, HP, AP, party panel, turn order, log: exactly the 12 sp minimum
const TAP_DP := 48.0
const MIN_ICON_PX := 24.0
const MIN_TEXT_PX := 16.0
const MIN_BUTTON_H := 64.0

var canvas_per_dp := 1.0

static func density() -> float:
	var forced := OS.get_environment("HIRAYA_UI_DENSITY")
	if forced != "":
		return maxf(0.5, forced.to_float())
	var dev := OS.get_environment("HIRAYA_UI_DEVICE_DENSITY")
	if dev != "":
		return maxf(0.5, dev.to_float())
	var web := WebConfig.get_value("HIRAYA_UI_DENSITY")    # browser preview only; scales like a real phone (compute), not like a forced 1080-tall one
	if web != "":
		return maxf(0.5, web.to_float())
	if OS.has_feature("android"):
		return maxf(0.5, float(DisplayServer.screen_get_dpi()) / 160.0)
	return 1.0

## `forced` is true when the density was set by HIRAYA_UI_DENSITY: one canvas pixel is then one device pixel (a 1080-tall phone).
static func from_viewport(vp: Viewport) -> UiScale:
	var u := UiScale.new()
	var d := density()
	if OS.get_environment("HIRAYA_UI_DENSITY") != "":
		u.canvas_per_dp = d
	else:
		u.canvas_per_dp = compute(vp.get_visible_rect().size.x, float(DisplayServer.window_get_size().x), d)
	return u

static func compute(canvas_w: float, window_w: float, dens: float) -> float:
	if window_w <= 0.0 or dens <= 0.0:
		return 1.0
	return canvas_w / (window_w / dens)

func icon_px() -> float:
	return maxf(MIN_ICON_PX, roundf(ICON_DP * canvas_per_dp))

func text_px() -> int:
	return int(maxf(MIN_TEXT_PX, roundf(TEXT_SP * canvas_per_dp)))

func small_px() -> int:
	return int(maxf(14.0, roundf(SMALL_SP * canvas_per_dp)))

func tap_px() -> float:
	return roundf(TAP_DP * canvas_per_dp)

func button_h() -> float:
	return maxf(MIN_BUTTON_H, tap_px())

## What a size is in dp on this screen (used by the report: the real measurement on a device).
func to_dp(px: float) -> float:
	return px / canvas_per_dp

## Margins (canvas px) that keep the HUD inside the display's safe area (notch, rounded corners, gesture bars).
## `safe` and `screen` are in screen pixels, `to_canvas` converts screen px to canvas px.
static func safe_margins(safe: Rect2i, screen: Vector2i, to_canvas: float) -> Dictionary:
	if safe.size.x <= 0 or safe.size.y <= 0:
		return {"left": 0.0, "top": 0.0, "right": 0.0, "bottom": 0.0}
	return {
		"left": maxf(0.0, float(safe.position.x)) * to_canvas,
		"top": maxf(0.0, float(safe.position.y)) * to_canvas,
		"right": maxf(0.0, float(screen.x - safe.end.x)) * to_canvas,
		"bottom": maxf(0.0, float(screen.y - safe.end.y)) * to_canvas,
	}

## Safe-area insets in canvas px for the running window (zeros on a desktop window or when the platform reports none).
static func safe_insets(vp: Viewport) -> Dictionary:
	var win := DisplayServer.window_get_size()
	var to_canvas := vp.get_visible_rect().size.x / maxf(1.0, float(win.x))
	return safe_margins(DisplayServer.get_display_safe_area(), DisplayServer.screen_get_size(), to_canvas)
