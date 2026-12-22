"""VS-1 overworld environment: layout sheet, map-derived asset counts, and a ZERO-CREDIT technical sample (procedural, NOT painted art).
Reads DES's PROPOSED/conditionally approved tile map read-only. Writes only into this folder. All sizes are PROPOSED (64 px tile)."""
import os, json, collections, math
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = ROOT + "/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt"
G = [l for l in open(SRC).read().split("\n")[2:] if len(l) == 96]; assert len(G) == 64
A = np.array([list(r) for r in G]); H, W = A.shape
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
# ---- ground class per tile (T = tree/boulder cluster sits on its habitat ground; # outside habitat = rock mass) ----
FOREST = (10, 24, 30, 40); RIVER = (60, 24, 28, 36); CAVE = (33, 0, 30, 24)   # x, y, w, h (DES habitat rectangles)
def inr(x, y, r): return r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]
def ground(x, y):
    ch = A[y, x]
    if ch in "=": return "road"
    if ch == "B": return "bridge"
    if ch == "~": return "water"
    if ch == "." or ch in "CeSGi": return "hub" if (40 <= x < 56 and 46 <= y < 59) else ("road" if ch in "G" else "hub")
    if ch == "c" or (ch in "HW" and inr(x, y, CAVE)) or (ch in "pE" and False): return "cave"
    if ch == "f": return "forest"
    if ch == "r": return "riverground"
    if ch == "T":
        return "cave" if inr(x, y, CAVE) else ("riverground" if inr(x, y, RIVER) else ("forest" if inr(x, y, FOREST) else "rock"))
    if ch == "#": return "rock"
    if ch in "sWpaEH":  # NPC / POI markers sit on their habitat ground
        return "cave" if inr(x, y, CAVE) else ("riverground" if inr(x, y, RIVER) else ("forest" if inr(x, y, FOREST) else "hub"))
    return "hub"
GC = np.array([[ground(x, y) for x in range(W)] for y in range(H)])
COL = {"forest": "#6FA84A", "riverground": "#B9C77A", "hub": "#D9C98F", "cave": "#7C7A8C", "road": "#C8A46A", "bridge": "#8A5A32", "water": "#3FA3C7", "rock": "#4A4A52"}
# ---- counts derived from the map ----
cnt = collections.Counter(GC.ravel().tolist())
trans = collections.Counter()
for y in range(H):
    for x in range(W):
        for dx, dy in ((1, 0), (0, 1)):
            if x + dx < W and y + dy < H and GC[y, x] != GC[y + dy, x + dx]:
                trans["|".join(sorted((GC[y, x], GC[y + dy, x + dx])))] += 1
clusters = {}
lab, n = nd.label(A == "T")
for i in range(1, n + 1):
    ys, xs = np.where(lab == i); hab = "cave" if inr(int(xs[0]), int(ys[0]), CAVE) else ("river" if inr(int(xs[0]), int(ys[0]), RIVER) else "forest")
    clusters.setdefault(hab, []).append(int(len(xs)))
rock_visible = 0   # rock mass tiles within 3 tiles of any walkable/other ground tile (what the camera can plausibly see)
mask = (GC != "rock"); near = nd.binary_dilation(mask, iterations=3); rock_visible = int(((GC == "rock") & near).sum())
out = {"map": "documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt (DES, PS-3 conditionally director-approved)", "tiles": H * W,
       "ground_tiles_by_class": dict(cnt), "rock_mass_tiles_within_3_of_play_area": rock_visible,
       "class_boundary_edges": dict(trans), "tree_boulder_clusters": {k: {"count": len(v), "tiles": sum(v), "sizes_tiles": sorted(v)} for k, v in clusters.items()}}
json.dump(out, open(HERE + "/overworld_map_counts_v1.json", "w"), indent=1)
# ---- layout sheet at 16 px / tile ----
S = 16; im = Image.new("RGB", (W * S + 40, H * S + 150), (246, 244, 238)); d = ImageDraw.Draw(im)
d.text((20, 10), "VS-1 overworld layout, ART view of DES tile map (PS-3, conditionally approved). Colours = ground class the art must cover. 64 px tile is PROPOSED.", fill=(30, 30, 36), font=font(18))
for y in range(H):
    for x in range(W):
        d.rectangle([20 + x * S, 50 + y * S, 20 + (x + 1) * S - 1, 50 + (y + 1) * S - 1], fill=COL[GC[y, x]])
        if A[y, x] == "T": d.ellipse([20 + x * S + 2, 50 + y * S + 2, 20 + (x + 1) * S - 3, 50 + (y + 1) * S - 3], fill="#2F6B2A" if GC[y, x] != "cave" else "#5A5870")
for x in range(0, W + 1, 8):
    d.line([20 + x * S, 50, 20 + x * S, 50 + H * S], fill=(255, 255, 255), width=1); d.text((20 + x * S + 2, 50 + H * S + 2), str(x), fill=(30, 30, 36), font=font(11))
for y in range(0, H + 1, 8):
    d.line([20, 50 + y * S, 20 + W * S, 50 + y * S], fill=(255, 255, 255), width=1); d.text((2, 50 + y * S - 6), str(y), fill=(30, 30, 36), font=font(11))
def box(x, y, w, h, label, col="#E4572E"):
    d.rectangle([20 + x * S, 50 + y * S, 20 + (x + w) * S, 50 + (y + h) * S], outline=col, width=3); d.text((24 + x * S, 52 + y * S - 14), label, fill=col, font=font(13))
box(44, 47, 4, 3, "Tamer Center 256x192"); box(45, 24, 6, 1, "Cave Gate"); box(66, 44, 7, 3, "Footbridge 7x3"); box(10, 24, 30, 40, "FOREST", "#1F5A1A"); box(60, 24, 28, 36, "RIVER/LAKE", "#0B6E8E"); box(33, 0, 30, 24, "CAVE", "#3A3060")
for (px, py, lbl) in ((28, 51, "Scout"), (70, 45, "Angler"), (52, 30, "Prospector"), (47, 26, "Warden"), (86, 40, "Eel Pool"), (48, 3, "Glimmer Hollow"), (48, 51, "spawn")):
    d.ellipse([20 + px * S - 5, 50 + py * S - 5, 20 + px * S + S + 5, 50 + py * S + S + 5], outline="#FFFFFF", width=3); d.text((20 + px * S + S + 8, 50 + py * S - 6), lbl, fill=(255, 255, 255), font=font(13))
ly = 50 + H * S + 22; x0 = 20
for k, c in COL.items():
    d.rectangle([x0, ly, x0 + 18, ly + 18], fill=c); d.text((x0 + 24, ly + 1), f"{k} {cnt.get(k, 0)}", fill=(30, 30, 36), font=font(14)); x0 += 175
d.text((20, ly + 30), "Tree/boulder clusters (T) drawn as dots: forest %d, river %d, cave %d. Counts and boundaries are read from the map, not estimated." % tuple(len(clusters.get(k, [])) for k in ("forest", "river", "cave")), fill=(30, 30, 36), font=font(14))
im.save(HERE + "/overworld_layout_sheet_v1.png", optimize=True)
# ---- ZERO-CREDIT technical sample: procedural 64 px ground atlas + one prop, rendered over a crop of the real map ----
T = 64; rng = np.random.default_rng(7)
BASE = {"forest": (111, 168, 74), "riverground": (185, 199, 122), "hub": (217, 201, 143), "cave": (124, 122, 140), "road": (200, 164, 106), "bridge": (138, 90, 50), "water": (63, 163, 199), "rock": (74, 74, 82)}
FAM = list(BASE)
def tile(fam, v):
    lo = nd.gaussian_filter(rng.normal(0, 1, (T, T)), 4, mode="wrap")
    lo = (lo - lo.mean()) / (lo.std() + 1e-6); hi = rng.normal(0, 1, (T, T))
    base = np.array(BASE[fam], float); img = base[None, None, :] * (1 + 0.07 * lo[..., None] + 0.03 * hi[..., None])
    if fam == "water":
        yy = np.arange(T)[:, None]; img *= 1 + 0.05 * np.sin(2 * np.pi * (yy * 5 + v * 7) / T)[..., None]
    if fam == "bridge":
        for i in range(8, T, 16): img[i:i + 1, :] *= .7
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
atlas = Image.new("RGBA", (8 * T, 4 * T)); idx = {}
for r, fam in enumerate(FAM[:8]):
    pass
for i, fam in enumerate(FAM):
    for v in range(4):
        n = i * 4 + v; atlas.paste(tile(fam, v), ((n % 8) * T, (n // 8) * T)); idx[f"{fam}_{v}"] = n
atlas.save(HERE + "/ow_sample_ground_atlas_v1.png", optimize=True)
def seam(t):   # wrap-around edge step vs mean interior neighbour step (grey); ratio near 1 = seamless
    g = np.array(t.convert("L"), float); e = (np.abs(g[:, 0] - g[:, -1]).mean() + np.abs(g[0] - g[-1]).mean()) / 2
    i = (np.abs(np.diff(g, axis=1)).mean() + np.abs(np.diff(g, axis=0)).mean()) / 2; return round(float(e / i), 2)
seams = {k: seam(atlas.crop(((n % 8) * T, (n // 8) * T, (n % 8 + 1) * T, (n // 8 + 1) * T))) for k, n in idx.items()}
print("seams", {f: max(v for k, v in seams.items() if k.startswith(f + "_")) for f in FAM})
def tree(seed):
    r = np.random.default_rng(seed); w, h = 192, 224; t = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(t)
    dd.ellipse([40, 190, 152, 218], fill=(0, 0, 0, 70)); dd.rectangle([84, 130, 108, 206], fill=(94, 62, 38, 255))
    for cx, cy, rad, c in ((96, 70, 62, (38, 104, 44)), (62, 104, 46, (46, 120, 50)), (130, 104, 46, (46, 120, 50)), (96, 96, 52, (66, 148, 62)), (84, 64, 30, (96, 176, 78))):
        dd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=c + (255,))
    return t
tr = tree(1); tr.save(HERE + "/ow_sample_tree_forest_a_v1.png", optimize=True)
man = {"status": "ZERO-CREDIT TECHNICAL SAMPLE, procedural, not painted art, not approved, not for the game", "tile_px": T, "atlas": "ow_sample_ground_atlas_v1.png", "atlas_columns": 8, "atlas_rows": 4,
       "tile_index_row_major": idx, "prop": {"file": "ow_sample_tree_forest_a_v1.png", "size_px": [192, 224], "y_sort_anchor_px": [96, 206], "collision": "1 tile (64 x 64) centred on the anchor", "footprint_tiles": "2 x 2 visual, 1 x 1 trunk"},
       "seam_ratio_edge_step_over_interior_step_max": max(seams.values()), "note": "Ground tiles are wrap-noise so they tile seamlessly. Painted production tiles must pass the same seam test (check_seams in the production plan)."}
json.dump(man, open(HERE + "/ow_sample_manifest_v1.json", "w"), indent=1)
# crop: x36..59, y40..54 (hub, Tamer Center, roads, forest edge to the west, cave wall to the north-east)
X0, Y0, CW, CH = 30, 40, 26, 15; cr = Image.new("RGBA", (CW * T, CH * T))
for y in range(CH):
    for x in range(CW):
        gx, gy = X0 + x, Y0 + y; fam = GC[gy, gx]; cr.paste(atlas.crop((((idx[f"{fam}_{(gx * 7 + gy * 3) % 4}"]) % 8 * T, (idx[f"{fam}_{(gx * 7 + gy * 3) % 4}"]) // 8 * T, 0, 0))[:2] + (((idx[f"{fam}_{(gx * 7 + gy * 3) % 4}"]) % 8 + 1) * T, ((idx[f"{fam}_{(gx * 7 + gy * 3) % 4}"]) // 8 + 1) * T)), (x * T, y * T))
props = []
lab2, n2 = nd.label(A == "T")
for i in range(1, n2 + 1):
    ys, xs = np.where(lab2 == i)
    for ty in range(ys.min(), ys.max() + 1, 2):
        for tx in range(xs.min(), xs.max() + 1, 2):
            if X0 - 2 <= tx < X0 + CW and Y0 <= ty < Y0 + CH + 2 and A[ty, tx] == "T": props.append((ty, tx))
d2 = ImageDraw.Draw(cr)
for ty, tx in sorted(props):
    px, py = (tx - X0) * T + T // 2, (ty - Y0) * T + T // 2 + 40
    cr.alpha_composite(tr, (px - 96, py - 206 + 64))
cx, cy = (44 - X0) * T, (47 - Y0) * T - 128   # Tamer Center placeholder volume, footprint 256 x 192 plus a roof; roof only over x<=46 for rows y44-46 (DES taper)
d2.rectangle([cx, cy + 128, cx + 256, cy + 128 + 192], fill=(176, 120, 82, 255), outline=(60, 40, 30, 255), width=4)
d2.polygon([(cx - 32, cy + 128), (cx + 128 + 0, cy + 32 + 0), (cx + 256, cy + 128)], fill=(138, 72, 52, 255), outline=(60, 40, 30, 255))
d2.text((cx + 40, cy + 240), "TAMER CENTER (placeholder shape)", fill=(255, 255, 255), font=font(15))
cr.convert("RGB").save(HERE + "/ow_sample_hub_crop_v1.png", optimize=True)
print(json.dumps({k: out[k] for k in ("ground_tiles_by_class", "rock_mass_tiles_within_3_of_play_area", "class_boundary_edges")}))
print({k: (len(v), sum(v)) for k, v in clusters.items()})
