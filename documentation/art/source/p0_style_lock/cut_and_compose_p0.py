#!/usr/bin/env python3
"""P0 cut + gameplay-scale composites (ART, 0 credits, deterministic). Reuses the Stage A keying functions (read, not modified). Outputs:
 cut/*.png (transparent sprites), ../../overworld/p0_style_lock/p0_gameplay_scale_1920x1080.png, p0_scale_lineup.png, p0_metrics.json.
STAND-INS used only for context: Stage A grass and road ground, and the placeholder Tamer frame (NOT painted, NOT final)."""
import os, sys, json, glob
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ns = {"__file__": ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py"}; exec(open(ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py").read().split("ITEMS = {")[0], ns); key_sprite, components, cut = ns["key_sprite"], ns["components"], ns["cut"]
OUT = ROOT + "/documentation/art/overworld/p0_style_lock"; CUTD = HERE + "/cut"; os.makedirs(OUT, exist_ok=True); os.makedirs(CUTD, exist_ok=True)
def raw(k): return glob.glob(f"{HERE}/raw_{k}_[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f].png")[0]
spr = {}
r = key_sprite(raw("P0_HOME_R2")); c = components(r, min_area=20000); b = max(c, key=lambda t: t[4]); spr["home"] = cut(r, b)
r = key_sprite(raw("P0_HOME_R1")); c = components(r, min_area=20000); b = max(c, key=lambda t: t[4]); spr["home_r1_previous"] = cut(r, b)
r = key_sprite(raw("P0_HOME")); c = components(r, min_area=20000); b = max(c, key=lambda t: t[4]); spr["home_rejected_isometric"] = cut(r, b)
r = key_sprite(raw("P0_VEG")); c = components(r, min_area=4000); tree = max(c, key=lambda t: t[4]); spr["tree"] = cut(r, tree); rest = sorted([t for t in c if t is not tree], key=lambda t: (0 if (t[1] + t[3]) / 2 < 400 else 1, t[0]))
for n, t in zip(["shrub_blossom", "bush_berry", "grass_clump", "wildflowers"], rest): spr[n] = cut(r, t)
r = key_sprite(raw("P0_PROPS")); c = sorted(components(r, min_area=8000), key=lambda t: t[0]); lamp, board = c[0], c[-1]; mid = sorted(c[1:-1], key=lambda t: t[1]); bench, planter = mid[0], mid[1]
for n, t in (("lamp_post", lamp), ("bench", bench), ("planter_box", planter), ("notice_board", board)): spr[n] = cut(r, t)
spr["home_alt"] = spr["home"]
for n, im in spr.items(): im.save(f"{CUTD}/p0_{n}.png")
print({n: im.size for n, im in spr.items()})
# ---- scale table (logical px at 64 px per tile; derived from the director's reference proportions relative to a 144 px Tamer frame, PROPOSED)
TILE = 64; TAMER_H = 144; K = 1920 / 1088          # 1088x576 logical gameplay view drawn at 1920x1080
TAMER_VIS = np.where(np.asarray(Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)))[..., 3].max(1) > 0)[0]; TAMER_VIS = float(TAMER_VIS.max() - TAMER_VIS.min() + 1)
DOOR_FRAC = 0.255          # measured by eye on the R2 sprite: door height / whole building height (approximate)
TARGET_H = {"home": 1.05 * TAMER_VIS / DOOR_FRAC, "home_alt": 2.7 * TAMER_H, "home_r1_previous": 1.05 * TAMER_VIS / DOOR_FRAC, "tree": 2.8 * TAMER_H, "lamp_post": 1.7 * TAMER_H, "notice_board": 0.95 * TAMER_H}
TARGET_W = {"bench": 0.85 * TAMER_H, "planter_box": 0.7 * TAMER_H, "shrub_blossom": 70, "bush_berry": 76, "grass_clump": 56, "wildflowers": 66}
def scaled(n, k=K):
    im = spr[n]; s = (TARGET_H[n] / im.height) if n in TARGET_H else (TARGET_W[n] / im.width); s *= k
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS), s / k
def shadow(w, h): 
    sh = Image.new("RGBA", (int(w * 1.4), int(h * 1.4)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w * .2, h * .55, w * 1.2, h * 1.25], fill=(20, 40, 25, 85)); return sh.filter(ImageFilter.GaussianBlur(max(2, w * .03)))
def tamer():
    sh = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA"); fr = sh.crop((0, 0, 96, 144)); return fr.resize((round(96 * K), round(144 * K)), Image.LANCZOS)
def tile_ground(path, size, period_px):
    t = Image.open(path).convert("RGB").resize((period_px, period_px), Image.LANCZOS); g = Image.new("RGB", size)
    for y in range(0, size[1], period_px):
        for x in range(0, size[0], period_px): g.paste(t, (x, y))
    return g
DY = 175
CUTG = ROOT + "/documentation/art/source/stage_a/cut"; per = round(8 * TILE * K)
canvas = tile_ground(CUTG + "/ground_forest_512.png", (1920, 1080), per).convert("RGBA")
road = tile_ground(CUTG + "/ground_road_512.png", (1920, 330), per).convert("RGBA"); canvas.alpha_composite(road, (0, 690 + DY))                       # a path band across the lower third
def put(n, cx, base, front=False):
    base = base + DY
    im, _ = scaled(n); canvas.alpha_composite(shadow(im.width, im.height // 4), (int(cx - im.width * .7), int(base - im.height // 4 * 1.0 - 4 * 0)))  # contact shadow near the base
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(base - im.height)))
for n, cx, base in (("tree", 1700, 560), ("shrub_blossom", 1160, 640), ("bush_berry", 1280, 636), ("home", 560, 700), ("bush_berry", 80, 710), ("shrub_blossom", 1000, 700), ("grass_clump", 960, 640), ("wildflowers", 1700, 700),
                    ("notice_board", 1240, 800), ("lamp_post", 1060, 800), ("bench", 1400, 830), ("planter_box", 1600, 840), ("wildflowers", 330, 770)): put(n, cx, base)
t = tamer()
for cx, base in ((560, 790 + DY), (1320, 905 + DY)):
    canvas.alpha_composite(shadow(t.width, t.height // 5), (int(cx - t.width * .7), base - t.height // 5 + 2)); canvas.alpha_composite(t, (cx - t.width // 2, base - t.height))
d = ImageDraw.Draw(canvas); f = ImageFont.load_default()
d.text((20, 14), "P0 style samples at GAMEPLAY SCALE (17x9-tile view drawn at 1920x1080). Ground = Stage A stand-in. Character = PLACEHOLDER Tamer frame (96x144), not painted, not final.", fill=(255, 255, 255, 255), font=f)
canvas.convert("RGB").save(f"{OUT}/p0_gameplay_scale_1920x1080.png", optimize=True)
# ---- line-up on a neutral board at LOGICAL 1:1 (1 tile = 64 px), 1-tile ruler
LU = Image.new("RGBA", (3300, 700), (214, 218, 210, 255)); d = ImageDraw.Draw(LU); base = 640
for x in range(0, 3300, TILE): d.line([(x, base), (x, base + 8)], fill=(80, 80, 80, 255))
d.line([(0, base), (3300, base)], fill=(80, 80, 80, 255), width=2)
x = 30; meta = {}
for n in ("home_r1_previous", "home", "home_alt", "tree", "lamp_post", "bench", "planter_box", "notice_board", "shrub_blossom", "bush_berry", "grass_clump", "wildflowers"):
    im, s_ = scaled(n, 1.0); LU.alpha_composite(im, (x, base - im.height)); d.text((x, base + 12), ({"home_alt": "home at the reference ratio 2.7x (door about 0.7x Tamer)", "home": "home R2, door = 1.05x Tamer figure", "home_r1_previous": "previous R1 (same scale)"}.get(n, n)), fill=(0, 0, 0, 255), font=f); meta[n] = {"logical_w_px": im.width, "logical_h_px": im.height, "scale_vs_cut": round(s_, 3)}; x += im.width + 24
t = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); LU.alpha_composite(t, (x, base - 144)); d.text((x, base + 12), "placeholder Tamer 96x144", fill=(0, 0, 0, 255), font=f)
d.text((20, 12), "Same logical scale for all, 1:1 (1 tick = 1 tile = 64 px). Home height = 2.7 x Tamer frame (reference ratio); alt home door about equals Tamer height.", fill=(0, 0, 0, 255), font=f)
LU.convert("RGB").save(f"{OUT}/p0_scale_lineup.png", optimize=True)
# door-to-Tamer relation on the accepted home
h = np.asarray(spr["home"]); json.dump({"cut_sizes_px": {n: list(im.size) for n, im in spr.items()}, "logical_sizes_at_gameplay_scale": meta, "tamer_frame_logical": [96, 144], "view_logical": [1088, 576], "draw_scale": round(K, 4)}, open(f"{OUT}/p0_metrics.json", "w"), indent=1)
print(json.dumps(meta))
