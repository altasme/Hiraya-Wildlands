#!/usr/bin/env python3
"""ART-011 slicer for beast_ph_02 (PH_Mudhorn), approved master M1 (D-ART-012). Same method as slice_beast_ph_01.py.
Parts (SIMPLIFIED to 6 on director direction; DES brief lists 8): head (horns painted in), ears, torso (hump and mud clumps painted in), front_legs, hind_legs, tail. Size class M = 420 px.
Hidden-area fills are AUTOMATIC nearest-colour extensions, not painted (proof quality).
Usage (repo root): python3 client/assets/_pipeline/slice_beast_ph_02.py [master.png] [card_bg.png]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "beasts", "beast_ph_02"))
MASTER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "documentation", "art", "masters", "beast_ph_02__master_m1.png")
CARD_BG = sys.argv[2] if len(sys.argv) > 2 else None
HEIGHT = 420; PAD = 4
img = Image.open(MASTER).convert("RGBA"); A = np.asarray(img).astype(np.uint8)
alpha = A[..., 3] > 40; H, W = alpha.shape
def poly(points):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(points, fill=255); return np.asarray(m) > 0
rgb = A[..., :3].astype(int); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
lum = (r + g + b) / 3.0; sat = (rgb.max(-1) - rgb.min(-1)) / np.maximum(rgb.max(-1), 1)
grey = sat < 0.30

HORN_AREA = poly([(760, 95), (940, 95), (940, 215), (760, 215)])
horns = alpha & HORN_AREA & (sat < 0.45)
ears = alpha & poly([(726, 238), (744, 214), (790, 203), (818, 214), (808, 252), (776, 270), (744, 264)]) & ~horns
HEAD_POLY = poly([(735, 150), (935, 150), (1000, 292), (985, 368), (900, 402), (830, 402), (782, 342), (735, 335)])
head = alpha & HEAD_POLY & ~horns & ~ears
HUMP_POLY = poly([(408, 215), (440, 125), (520, 70), (610, 48), (700, 58), (745, 125), (762, 200), (750, 262), (700, 300), (620, 372), (560, 372), (545, 312), (500, 275), (440, 252)])
hump = alpha & HUMP_POLY & ((lum < 112) | grey) & ~head & ~horns & ~ears
hump = ndi.binary_fill_holes(hump) & alpha
tail = alpha & poly([(30, 190), (166, 190), (150, 330), (152, 470), (112, 540), (112, 650), (30, 650)]) & ~head & ~horns & ~ears
front = alpha & poly([(560, 545), (792, 520), (792, 725), (560, 725)]) & ~head & ~horns & ~ears & ~hump
hind = alpha & poly([(105, 540), (260, 500), (400, 520), (420, 560), (402, 725), (105, 725)]) & ~tail & ~hump
torso = alpha & ~horns & ~ears & ~head & ~hump & ~tail & ~front & ~hind
def keep_main(m, frac=0.04):
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    if n < 2: return m
    sizes = ndi.sum(m, lab, range(1, n + 1)); return np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z >= frac * sizes.max()])
# SIMPLIFIED (director, 2026-12-21): horns are painted into the head and the hump into the torso -> 6 parts (asset_spec §3 minimum)
masks = {"tail": keep_main(tail), "hind_legs": keep_main(hind), "front_legs": keep_main(front),
         "torso": keep_main(torso | hump | (alpha & ~ears & ~head & ~tail & ~front & ~hind & ~horns)),
         "head": keep_main(head | horns), "ears": keep_main(ears)}
ORDER = ["tail", "hind_legs", "front_legs", "torso", "head", "ears"]   # back to front
JOINT = {"torso": (450, 380), "head": (800, 300), "ears": (770, 240),
         "front_legs": (650, 535), "hind_legs": (235, 500), "tail": (165, 262)}
PARENT = {"torso": "root", "head": "torso", "ears": "head", "tail": "torso", "front_legs": "root", "hind_legs": "root"}
FILL = {"tail": 12, "hind_legs": 46, "front_legs": 56, "torso": 0, "head": 8, "ears": 0}
ys, xs = np.where(alpha); top, bottom = ys.min(), ys.max(); S = HEIGHT / float(bottom - top)
hx = np.where(alpha[bottom - 25:bottom + 1].any(axis=0))[0]
# feet centre: midpoint of the four hoof columns near the ground
FEET = (float(xs.min() + xs.max()) / 2.0, float(bottom))
def fill_hidden(mask, k):
    if k <= 0 or not mask.any(): return mask, A
    dist, (iy, ix) = ndi.distance_transform_edt(~mask, return_indices=True)
    grow = (dist <= k) & alpha; out = A.copy(); fp = grow & ~mask; out[fp, :3] = A[iy[fp], ix[fp], :3]; return mask | grow, out
layout = {"id": "beast_ph_02", "size": "M", "height": HEIGHT, "scale": S, "feet_master": FEET, "parts": []}
sprites = {}
claimed = np.zeros_like(alpha)
for name in ORDER:
    m, pix = fill_hidden(masks[name], FILL[name])
    if name == "torso":   # hidden area under hump/head/legs: colour-extend torso under everything neighbouring (hump drawn above)
        m = m | (alpha & ~masks["torso"] & ndi.binary_dilation(masks["torso"], iterations=60) & ~masks["tail"] & ~masks["ears"] & ~masks["hind_legs"] & ~masks["front_legs"] & ~masks["head"])
        dist, (iy, ix) = ndi.distance_transform_edt(~masks["torso"], return_indices=True); pix = A.copy(); fp = m & ~masks["torso"]; pix[fp, :3] = A[iy[fp], ix[fp], :3]
    if name == "torso":   # feather the torso against the legs (joint seam), 14 px ramp from the cut edge
        legs = masks["front_legs"] | masks["hind_legs"]; dcut = ndi.distance_transform_edt(~legs); ramp = np.where(dcut < 14, np.clip(dcut / 14.0, 0, 1), 1.0)
        pix = pix.copy(); pix[..., 3] = (pix[..., 3] * np.where(legs & masks["torso"], ramp, 1.0)).astype(np.uint8)
    yy, xx = np.where(m); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    crop = pix[y0:y1, x0:x1].copy(); crop[..., 3] = np.where(m[y0:y1, x0:x1], A[y0:y1, x0:x1, 3], 0)
    im = Image.fromarray(crop, "RGBA"); w, h = max(2, round(im.width * S)), max(2, round(im.height * S))
    im = im.resize((w, h), Image.LANCZOS); jx, jy = JOINT[name]; sprites[name] = im
    layout["parts"].append(dict(name=name, parent=PARENT[name], w=w, h=h, pivot=[round((jx - x0) * S, 2), round((jy - y0) * S, 2)],
                                pos=[round((jx - FEET[0]) * S, 2), round((jy - FEET[1]) * S, 2)]))
order = sorted(range(len(layout["parts"])), key=lambda i: -layout["parts"][i]["h"]); aw = 1024; x = y = PAD; row = 0
for i in order:
    p = layout["parts"][i]
    if x + p["w"] + PAD > aw: x = PAD; y += row + PAD; row = 0
    p["ax"], p["ay"] = x, y; x += p["w"] + PAD; row = max(row, p["h"])
ah = y + row + PAD; atlas = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
for p in layout["parts"]: atlas.alpha_composite(sprites[p["name"]], (p["ax"], p["ay"]))
atlas.save(os.path.join(OUT, "beast_ph_02__parts.png"))
layout["atlas"] = "res://assets/beasts/beast_ph_02/beast_ph_02__parts.png"; layout["atlas_size"] = [aw, ah]
por = img.crop((450, 20, 1010, 580)).resize((512, 512), Image.LANCZOS); por.save(os.path.join(OUT, "beast_ph_02__portrait.png"))
card = Image.new("RGBA", (512, 720), (60, 90, 50, 255))
if CARD_BG and os.path.exists(CARD_BG):
    bg = Image.open(CARD_BG).convert("RGBA"); bw, bh = bg.size; cw = int(bh * 512 / 720); card = bg.crop(((bw - cw) // 2, 0, (bw - cw) // 2 + cw, bh)).resize((512, 720), Image.LANCZOS)
beast = img.crop((int(xs.min()), int(top), int(xs.max()) + 1, int(bottom) + 1)); sc = 480 / beast.width
beast = beast.resize((480, int(beast.height * sc)), Image.LANCZOS); card.alpha_composite(beast, (16, 120)); card.convert("RGB").save(os.path.join(OUT, "beast_ph_02__card.png"))
with open(os.path.join(HERE, "layout_beast_ph_02.json"), "w") as f: json.dump(layout, f, indent=1)
print("scale %.4f feet %s atlas %s" % (S, FEET, layout["atlas_size"]))
for p in layout["parts"]: print(" ", p["name"], p["w"], "x", p["h"], "pos", p["pos"])
lab = np.zeros((H, W, 3), np.uint8) + 40
for n, c in zip(ORDER, [(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,0,255),(0,255,255)]): lab[masks[n]] = c
Image.fromarray(lab).save(os.environ.get("SLICE_LABELS", "/tmp/labels_ph_02.png"))
