#!/usr/bin/env python3
"""Gate 0 task 1+2: 128 px/tile paint guide and gameplay-rule overlays for the VS-1 slice, from the DES map. 0 credits, deterministic."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from gate0_common import *
A = load_map(); Z = load_zones(); x0, y0, x1, y1 = SLICE; W, H = x1 - x0, y1 - y0; P = PPT; S = slice_grid(A)
COL = {"rock": (92, 92, 104), "tree_cluster": (44, 112, 56), "water": (64, 132, 212), "bridge": (160, 108, 66), "forest_ground": (150, 212, 122), "river_ground": (212, 222, 152), "hub_ground": (238, 224, 184), "road": (232, 172, 94),
       "tamer_center": (200, 84, 74), "entrance": (238, 224, 184), "spawn": (238, 224, 184), "sign": (232, 172, 94), "cave_floor": (122, 112, 142), "cave_gate": (82, 82, 160), "ground": (200, 200, 200)}
def tiles(fn):
    im = Image.new("RGBA", (W * P, H * P), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(H):
        for x in range(W):
            c = fn(S[y, x], x + x0, y + y0)
            if c: d.rectangle([x * P, y * P, (x + 1) * P - 1, (y + 1) * P - 1], fill=c)
    return im
guide = tiles(lambda ch, x, y: COL[tile_class(ch)] + (255,))
guide.convert("RGB").save(OUTD + "/guide_01_blockout_clean_128ppt.png", optimize=True)
def grid(im, labels):
    im = im.convert("RGB"); d = ImageDraw.Draw(im, "RGBA"); f = ImageFont.load_default()
    for x in range(W + 1): d.line([(x * P, 0), (x * P, H * P)], fill=(0, 0, 0, 90 if (x + x0) % 8 else 200), width=1 if (x + x0) % 8 else 3)
    for y in range(H + 1): d.line([(0, y * P), (W * P, y * P)], fill=(0, 0, 0, 90 if (y + y0) % 8 else 200), width=1 if (y + y0) % 8 else 3)
    if labels:
        for x in range(W): d.text((x * P + 4, 3), str(x + x0), fill=(0, 0, 0, 255), font=f)
        for y in range(H): d.text((3, y * P + 3), str(y + y0), fill=(0, 0, 0, 255), font=f)
    return im
grid(guide, True).save(OUTD + "/guide_02_blockout_grid_labelled_128ppt.png", optimize=True)
# --- masks (L, 0/255) at 128 px/tile
def mask(fn):
    m = np.zeros((H * P, W * P), np.uint8)
    for y in range(H):
        for x in range(W):
            if fn(S[y, x], x + x0, y + y0): m[y * P:(y + 1) * P, x * P:(x + 1) * P] = 255
    return Image.fromarray(m, "L")
MASKS = {"blocked": lambda c, x, y: is_blocked(c), "walkable": lambda c, x, y: not is_blocked(c), "water": lambda c, x, y: c == "~", "bridge": lambda c, x, y: c in "Ba",
         "encounter_dense_forest": lambda c, x, y: zone_of(x, y, Z) == "hab_dense_forest" and not is_blocked(c), "encounter_river_lake": lambda c, x, y: zone_of(x, y, Z) == "hab_river_lake" and not is_blocked(c),
         "no_opaque_art_road_lanes": lambda c, x, y: 47 <= x <= 49 and y <= 46 and c == "="}   # D-DES-062: no opaque Tamer Center art over the road lanes x47-49 above y46
for k, fn in MASKS.items(): mask(fn).save(OUTD + f"/mask_{k}_128ppt.png", optimize=True)
# --- RGBA overlays
ov_col = tiles(lambda c, x, y: (230, 40, 40, 110) if is_blocked(c) else None); ov_col.save(OUTD + "/overlay_collision.png", optimize=True)
ov_walk = tiles(lambda c, x, y: None if is_blocked(c) else ((40, 200, 220, 110) if c in "Ba" else (60, 200, 80, 90))); ov_walk.save(OUTD + "/overlay_walkable.png", optimize=True)
def enc(c, x, y):
    z = zone_of(x, y, Z); return (255, 150, 0, 95) if z == "hab_dense_forest" else ((40, 90, 255, 95) if z == "hab_river_lake" else None)
ov_enc = tiles(enc); ov_enc.save(OUTD + "/overlay_encounter_zones.png", optimize=True)
ov_mark = Image.new("RGBA", (W * P, H * P), (0, 0, 0, 0)); d = ImageDraw.Draw(ov_mark); f = ImageFont.load_default()
def tbox(x, y, w=1, h=1): return [(x - x0) * P, (y - y0) * P, (x - x0 + w) * P - 1, (y - y0 + h) * P - 1]
for y in range(H):
    for x in range(W):
        ch = S[y, x]; b = tbox(x + x0, y + y0)
        if ch == "e": d.rectangle(b, outline=(255, 230, 0, 255), width=6); d.text((b[0] + 8, b[1] + 8), "ENTRANCE (46,50)", fill=(0, 0, 0, 255), font=f)
        if ch == "S": d.ellipse([b[0] + 20, b[1] + 20, b[2] - 20, b[3] - 20], outline=(255, 255, 255, 255), width=6); d.text((b[0] + 8, b[1] + 8), "SPAWN (48,51)", fill=(0, 0, 0, 255), font=f)
        if ch in "aspWi": d.rectangle(b, outline=(240, 60, 200, 255), width=5); d.text((b[0] + 6, b[1] + 6), {"a": "ANGLER", "i": "SIGN"}.get(ch, ch), fill=(0, 0, 0, 255), font=f)
d.rectangle(tbox(44, 47, 4, 3), outline=(255, 255, 255, 255), width=6); d.text(((44 - x0) * P + 8, (47 - y0) * P + 8), "TAMER CENTER FOOTPRINT 4x3 (x44-47 y47-49)", fill=(255, 255, 255, 255), font=f)
d.rectangle(tbox(42, 47, 7, 4), outline=(255, 255, 255, 160), width=2); d.text(((42 - x0) * P + 8, (50 - y0) * P + 90), "eave allowance: 2 tiles west, 1 east, rows 47-50 (DES)", fill=(255, 255, 255, 255), font=f)
for y in range(42, 47):
    for x in range(47, 50): d.line([((x - x0) * P, (y - y0) * P), ((x - x0 + 1) * P, (y - y0 + 1) * P)], fill=(255, 0, 0, 200), width=3); d.line([((x - x0) * P, (y - y0 + 1) * P), ((x - x0 + 1) * P, (y - y0) * P)], fill=(255, 0, 0, 200), width=3)
d.text(((47 - x0) * P + 6, (42 - y0) * P + 6), "NO OPAQUE ART x47-49, y<=46", fill=(255, 0, 0, 255), font=f)
for hz in Z["habitat_zones"]:
    for (rx, ry, rw, rh) in hz["rects"]:
        ix0, iy0, ix1, iy1 = max(rx, x0), max(ry, y0), min(rx + rw, x1), min(ry + rh, y1)
        if ix0 < ix1 and iy0 < iy1: d.rectangle(tbox(ix0, iy0, ix1 - ix0, iy1 - iy0), outline=(255, 140, 0, 255) if "forest" in hz["habitat"] else (30, 70, 255, 255), width=3); d.text(((ix0 - x0) * P + 6, (iy0 - y0) * P + 30), hz["habitat"], fill=(0, 0, 0, 255), font=f)
ov_mark.save(OUTD + "/overlay_entrances_footprint_rules.png", optimize=True)
comb = guide.copy()
for o in (ov_walk, ov_enc, ov_col, ov_mark): comb.alpha_composite(o)
grid(comb, True).save(OUTD + "/guide_03_combined_rules_128ppt.png", optimize=True)
cls = [[tile_class(S[y, x]) for x in range(W)] for y in range(H)]
json.dump({"slice_tiles": [x0, y0, x1, y1], "size_tiles": [W, H], "px_per_tile": P, "size_px": [W * P, H * P], "blocked_letters": sorted(BLOCKED), "authority": "DES tilemap text for collision/walkability/entrance/spawn/footprint; encounter rects from data/regions/region_ph_01.json (ENG placeholder, DES may replace)",
           "tile_class": cls, "blocked": [[bool(is_blocked(S[y, x])) for x in range(W)] for y in range(H)], "habitat": [[zone_of(x + x0, y + y0, Z) for x in range(W)] for y in range(H)]}, open(OUTD + "/slice_rules.json", "w"), separators=(",", ":"))
print("guide", W * P, H * P, "tiles blocked", int(sum(is_blocked(c) for c in S.flat)), "of", S.size)
