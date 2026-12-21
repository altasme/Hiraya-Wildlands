#!/usr/bin/env python3
"""ART-004 slicer for beast_ph_01 (PH_Sprigdeer), approved master M3.
Cuts the painted master into the 7 parts named in the DES brief, fills hidden areas, scales to the
S size class (360 px battle height) and writes the part atlas, portrait, card and layout JSON.

Usage (repo root):  python3 client/assets/_pipeline/slice_beast_ph_01.py [master.png] [card_background.png]
Needs: Pillow, numpy, scipy.
Hidden-area fills are AUTOMATIC nearest-colour extensions (about 20% past each joint), not painted. They are a proof-level
substitute for generative fill / manual paint-over (tracked as manual work in asset_tracker.md).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "beasts", "beast_ph_01"))
MASTER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "documentation", "art", "masters", "beast_ph_01__master_m3.png")
CARD_BG = sys.argv[2] if len(sys.argv) > 2 else None
HEIGHT = 360          # size class S, asset_spec §3
PAD = 4               # atlas padding, asset_spec §1

img = Image.open(MASTER).convert("RGBA")
A = np.asarray(img).astype(np.uint8)
alpha = A[..., 3] > 40
H, W = alpha.shape

def poly(points):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(points, fill=255); return np.asarray(m) > 0

rgb = A[..., :3].astype(int)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
greenish = (g >= r * 0.82) & (g > b + 4) & (b < 150)                     # leaf pixels (yellow-green to dark teal-green)
maroon = (r > g + 15) & (r < 140) & (g < 90)                  # twigs

# --- region polygons in master pixel coordinates (see documentation/art/masters grid review) ---
HEAD_POLY = poly([(628, 178), (700, 150), (800, 138), (885, 150), (885, 292), (800, 302), (722, 322), (650, 300), (618, 240)])
CREST_AREA = poly([(405, 0), (800, 0), (800, 330), (405, 330)])
EAR_POLY = poly([(628, 192), (668, 186), (712, 196), (712, 232), (690, 248), (655, 256), (626, 248)])
TAIL_POLY = poly([(60, 40), (400, 40), (400, 320), (428, 430), (392, 470), (372, 500), (355, 545), (60, 545)])
FRONT_POLY = poly([(628, 603), (792, 588), (792, 1012), (628, 1012)])
HIND_POLY = poly([(236, 652), (350, 642), (520, 600), (582, 598), (602, 720), (602, 1012), (236, 1012)])

twig = maroon & poly([(405, 0), (700, 0), (700, 190), (405, 330)])
leaf_crest = alpha & CREST_AREA & (greenish | twig)
ears = alpha & EAR_POLY & ~greenish
crest = leaf_crest & ~ears
head = alpha & HEAD_POLY & ~crest & ~ears
tail = alpha & TAIL_POLY & ~crest & ~ears & ~head
front = alpha & FRONT_POLY & ~crest & ~ears & ~head & ~tail
hind = alpha & HIND_POLY & ~crest & ~ears & ~head & ~tail & ~front
torso = alpha & ~crest & ~ears & ~head & ~tail & ~front & ~hind
def keep_main(m, frac=0.04):
    """Drop stray specks: keep connected components >= frac of the biggest one (debris is discarded, counted in DEBRIS)."""
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    if n < 2: return m
    sizes = ndi.sum(m, lab, range(1, n + 1)); keep = [i + 1 for i, z in enumerate(sizes) if z >= frac * sizes.max()]
    return np.isin(lab, keep)
tail, hind, torso, front, head, ears, crest = [keep_main(x) for x in (tail, hind, torso, front, head, ears, crest)]
parts_masks = {"tail_fan": tail, "hind_legs": hind, "torso": torso, "front_legs": front, "head": head, "ears": ears, "crest": crest}
ORDER = ["tail_fan", "hind_legs", "front_legs", "torso", "head", "crest", "ears"]   # draw order, back to front

# rig joints (master px): where each bone's pivot sits
JOINT = {"torso": (560, 505), "head": (745, 275), "crest": (735, 175), "ears": (668, 232),
         "front_legs": (705, 610), "hind_legs": (445, 640), "tail_fan": (385, 495)}
PARENT = {"torso": "root", "head": "torso", "crest": "head", "ears": "head", "tail_fan": "torso", "front_legs": "root", "hind_legs": "root"}

# scale: silhouette height (top of crest to hoof) -> 360 px
ys, xs = np.where(alpha)
top, bottom = ys.min(), ys.max()
S = HEIGHT / float(bottom - top)
# feet centre: midpoint of the hoof span at ground contact
hoof_band = alpha[bottom - 25:bottom + 1]
hx = np.where(hoof_band.any(axis=0))[0]
FEET = (float(hx.min() + hx.max()) / 2.0, float(bottom))

def fill_hidden(mask, k):
    """Extend a part by k px into neighbouring painted areas using the nearest colour of the part itself."""
    if k <= 0 or not mask.any(): return mask, A
    dist, (iy, ix) = ndi.distance_transform_edt(~mask, return_indices=True)
    grow = (dist <= k) & alpha
    out = A.copy(); fillpx = grow & ~mask
    out[fillpx, :3] = A[iy[fillpx], ix[fillpx], :3]
    return mask | grow, out

FILL = {"tail_fan": 14, "hind_legs": 45, "torso": 0, "front_legs": 45, "head": 40, "ears": 10, "crest": 0}  # master px
layout = {"id": "beast_ph_01", "size": "S", "height": HEIGHT, "scale": S, "feet_master": FEET, "parts": []}
sprites = {}
for name in ORDER:
    m, pix = fill_hidden(parts_masks[name], FILL[name])
    yy, xx = np.where(m)
    x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    crop = pix[y0:y1, x0:x1].copy()
    crop[..., 3] = np.where(m[y0:y1, x0:x1], A[y0:y1, x0:x1, 3], 0)
    if name == "torso":   # feather the cut against the legs (joint seam) with a 14 px ramp measured from the cut edge
        inner = ndi.distance_transform_edt(m)
        other = alpha & ~m
        d_cut = ndi.distance_transform_edt(~other)          # distance to any other part's pixels
        ramp = np.clip((d_cut - 0) / 14.0, 0, 1)
        ramp = np.where(other.any() & (d_cut < 14), ramp, 1.0)[y0:y1, x0:x1]
        crop[..., 3] = (crop[..., 3] * ramp).astype(np.uint8)
    im = Image.fromarray(crop, "RGBA")
    w, h = max(2, round(im.width * S)), max(2, round(im.height * S))
    im = im.resize((w, h), Image.LANCZOS)
    jx, jy = JOINT[name]
    sprites[name] = im
    layout["parts"].append(dict(name=name, parent=PARENT[name], w=w, h=h,
                                pivot=[round((jx - x0) * S, 2), round((jy - y0) * S, 2)],     # joint inside the part image, px
                                pos=[round((jx - FEET[0]) * S, 2), round((jy - FEET[1]) * S, 2)]))  # joint relative to feet centre, px

# pack into an atlas (shelf packing, 4 px padding)
order = sorted(range(len(layout["parts"])), key=lambda i: -layout["parts"][i]["h"])
aw = 1024; x = y = PAD; row = 0
for i in order:
    p = layout["parts"][i]
    if x + p["w"] + PAD > aw: x = PAD; y += row + PAD; row = 0
    p["ax"], p["ay"] = x, y; x += p["w"] + PAD; row = max(row, p["h"])
ah = y + row + PAD
atlas = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
for p in layout["parts"]: atlas.alpha_composite(sprites[p["name"]], (p["ax"], p["ay"]))
atlas.save(os.path.join(OUT, "beast_ph_01__parts.png"))
layout["atlas"] = "res://assets/beasts/beast_ph_01/beast_ph_01__parts.png"; layout["atlas_size"] = [aw, ah]

# portrait 512x512: head and upper body, facing right, transparent
crop_box = (410, 0, 930, 520)
por = img.crop(crop_box).resize((512, 512), Image.LANCZOS); por.save(os.path.join(OUT, "beast_ph_01__portrait.png"))

# card 512x720: subject in the top 512x520 (asset_spec §4); background = a forest reference crop (proof composite, not final)
card = Image.new("RGBA", (512, 720), (60, 90, 50, 255))
if CARD_BG and os.path.exists(CARD_BG):
    bg = Image.open(CARD_BG).convert("RGBA"); bw, bh = bg.size
    cw = int(bh * 512 / 720); bg = bg.crop(((bw - cw) // 2 + 60, 0, (bw - cw) // 2 + 60 + cw, bh)).resize((512, 720), Image.LANCZOS)
    card = bg
beast = img.crop((int(xs.min()), int(top), int(xs.max()) + 1, int(bottom) + 1))
sc = 470 / beast.height; beast = beast.resize((int(beast.width * sc), 470), Image.LANCZOS)
card.alpha_composite(beast, ((512 - beast.width) // 2, 30)); card.convert("RGB").save(os.path.join(OUT, "beast_ph_01__card.png"))

with open(os.path.join(HERE, "layout_beast_ph_01.json"), "w") as f: json.dump(layout, f, indent=1)
print("scale %.4f feet %s atlas %s parts %d" % (S, FEET, layout["atlas_size"], len(layout["parts"])))
for p in layout["parts"]: print(" ", p["name"], p["w"], "x", p["h"], "pos", p["pos"])
