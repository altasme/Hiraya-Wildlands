#!/usr/bin/env python3
"""P1a review images (ART, zero credit, deterministic). Keys the 3 variants (Stage A keyer, read-only), scales each to Option B (6 tiles wide = 384 logical px) and
renders (a) one 1920x1080 gameplay-scale scene per variant with the existing tree/lamp and the placeholder Tamer, (b) a 100%-crop detail sheet vs R2, (c) texture metrics.
The finish is NOT modified by any filter here."""
import os, glob, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ns = {"__file__": ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py"}; exec(open(ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py").read().split("ITEMS = {")[0], ns); key_sprite, components, cut = ns["key_sprite"], ns["components"], ns["cut"]
OUT = ROOT + "/documentation/art/overworld/p1a_finish_calibration"; os.makedirs(OUT, exist_ok=True); CUTD = HERE + "/cut"; os.makedirs(CUTD, exist_ok=True)
K = 1920 / 1088; TILE = 64; f = ImageFont.load_default(); P0 = ROOT + "/documentation/art/source/p0_style_lock/cut"; SA = ROOT + "/documentation/art/source/stage_a/cut"
spr = {}
for v in ("V1", "V2", "V3"):
    r = key_sprite(glob.glob(f"{HERE}/raw_P1A_{v}_*.png")[0]); b = max(components(r, min_area=20000), key=lambda t: t[4]); spr[v] = cut(r, b); spr[v].save(f"{CUTD}/p1a_{v}.png")
spr["R2"] = Image.open(P0 + "/p0_home.png").convert("RGBA")
tam = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); TAMER_VIS = 120.0
def at_width(im, tiles): s = tiles * TILE * K / im.width; return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w * 1.5), int(h * 1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w * .15, h * .5, w * 1.25, h * 1.4], fill=(20, 45, 25, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w * .035)))
def tile(path, size, per):
    t = Image.open(path).convert("RGB").resize((per, per), Image.LANCZOS); g = Image.new("RGB", size)
    for y in range(0, size[1], per):
        for x in range(0, size[0], per): g.paste(t, (x, y))
    return g.convert("RGBA")
def door_ratio(v):   # door height / Tamer visible, door fraction measured by eye per sprite (approx 0.375 of building height for V1-V3)
    im = at_width(spr[v], 6); h_log = im.height / K; return 0.375 * h_log / TAMER_VIS, h_log
metrics = {}
for v, mode in [(x, "w6") for x in ("V1", "V2", "V3")] + [(x, "door") for x in ("V1", "V2", "V3")]:
    per = round(8 * TILE * K); cv = tile(SA + "/ground_forest_512.png", (1920, 1080), per); pave = tile(SA + "/ground_hub_512.png", (1920, 1080), per)
    base = 760; m = Image.new("L", (1920, 1080), 0); md = ImageDraw.Draw(m); md.rectangle([0, base - 6, 1920, 1080], fill=255); md.rectangle([0, base - 20, 1920, base - 6], fill=140); cv.paste(pave, (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
    def put(im, cx, b, sh=True):
        if sh: cv.alpha_composite(shadow(im.width, max(14, im.height // 6)), (int(cx - im.width * .75), int(b - max(14, im.height // 6) * 1.15)))
        cv.alpha_composite(im, (int(cx - im.width / 2), int(b - im.height)))
    tree = Image.open(P0 + "/p0_tree.png").convert("RGBA"); tree = tree.resize((round(tree.width * 403 * K / tree.height), round(403 * K)), Image.LANCZOS); put(tree, 1560 if mode == "w6" else 1640, base - 70)
    lamp = Image.open(P0 + "/p0_lamp_post.png").convert("RGBA"); lamp = lamp.resize((round(lamp.width * 245 * K / lamp.height), round(245 * K)), Image.LANCZOS); put(lamp, 1000 if mode == "w6" else 1260, base + 110)
    if mode == "door": tw = (1.1 * TAMER_VIS / 0.375) * spr[v].width / spr[v].height / TILE
    else: tw = 6
    h = at_width(spr[v], tw); put(h, 560 if mode == "w6" else 620, base, sh=False)
    t = tam.resize((round(96 * K), round(144 * K)), Image.LANCZOS); put(t, 560 if mode == "w6" else 620, base + 95)
    dr, hl = door_ratio(v)
    if mode == "w6": metrics[v] = {"logical_w_px": 384, "logical_h_px": round(hl), "tiles_h": round(hl / 64, 2), "door_vs_tamer_visible_est": round(dr, 2)}
    d = ImageDraw.Draw(cv); d.rectangle([0, 0, 1920, 26], fill=(0, 0, 0, 150)); d.text((14, 8), f"P1a {v} ({'6 tiles wide as ordered: door only about 0.77x Tamer' if mode == 'w6' else 'DOOR-RULE SCALE: door 1.1x Tamer, home about ' + str(round(tw, 1)) + ' tiles wide'}), 1920x1080 = 17x9 tiles. Ground, tree and lamp are existing stand-ins (not part of the test). Tamer = grey placeholder.", fill=(255, 255, 255, 255), font=f)
    cv.convert("RGB").save(f"{OUT}/p1a_{v}_{mode}_gameplay_scale_1920x1080.png", optimize=True)
# 100% detail crops (door + window + wall), R2 vs V1-V3, same scale (6 tiles wide)
tiles_ = []
for v in ("R2", "V1", "V2", "V3"):
    im = at_width(spr[v], 6); w, h = im.size; box = (int(w * .30), int(h * .38), int(w * .30) + 520, int(h * .38) + 400); bg = Image.new("RGBA", (520, 420), (205, 214, 190, 255)); bg.alpha_composite(im.crop(box), (0, 20))
    ImageDraw.Draw(bg).text((4, 4), f"{v} at 100% of the gameplay-scale view" + (" (previous, smooth-digital)" if v == "R2" else ""), fill=(0, 0, 0, 255), font=f); tiles_.append(bg.convert("RGB"))
sheet = Image.new("RGB", (1040, 840)); [sheet.paste(t, ((k % 2) * 520, (k // 2) * 420)) for k, t in enumerate(tiles_)]; sheet.save(f"{OUT}/p1a_detail_100pct_vs_R2.png", optimize=True)
# texture proxies on the facade crop (greyscale): mid-frequency energy (std of band-passed), specular fraction (very bright, low-saturation pixels)
for v in ("R2", "V1", "V2", "V3"):
    im = np.asarray(at_width(spr[v], 6)); rgb = im[..., :3].astype(np.float32); a = im[..., 3] > 200; g = rgb.mean(2)
    bp = cv2.GaussianBlur(g, (0, 0), 1.0) - cv2.GaussianBlur(g, (0, 0), 4.0); mx = rgb.max(2); mn = rgb.min(2); spec = (mx > 235) & ((mx - mn) < 25)
    metrics.setdefault(v, {}).update({"midfreq_texture_std": round(float(bp[a].std()), 2), "specular_fraction_pct": round(float(spec[a].mean() * 100), 2)})
json.dump(metrics, open(f"{OUT}/p1a_metrics.json", "w"), indent=1); print(json.dumps(metrics))
