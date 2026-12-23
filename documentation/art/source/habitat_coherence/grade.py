"""Zero-credit procedural colour pass for the PLACEHOLDER habitat art (candidate, NOT committed). Same file names, sizes, atlas layout and alpha as the originals."""
import json, numpy as np, cv2, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")) + "/"; B = HERE + "/before/"; OUT = HERE + "/after/"   # B = the ORIGINAL placeholder files (kept in before/); OUT = graded files; copy OUT/* over client/assets/world/placeholder/ to apply
def lab(rgb): return cv2.cvtColor((rgb / 255.0).astype(np.float32), cv2.COLOR_RGB2Lab)
def rgb(l): return np.clip(cv2.cvtColor(l, cv2.COLOR_Lab2RGB) * 255.0, 0, 255)
def hexlab(h): c = np.array([[[int(h[i:i+2], 16) for i in (1, 3, 5)]]], np.float32); return lab(c)[0, 0]
def meanlab(im, mask=None):
    a = np.asarray(Image.open(im).convert("RGBA")).astype(np.float32) if isinstance(im, str) else im
    m = a[..., 3] > 200 if mask is None else mask; return lab(a[..., :3])[m].mean(0)
GR = R + "client/assets/world/town/ground/"
GRASS = meanlab(GR + "town_ground__grass_a.png"); PAVER = meanlab(GR + "town_ground__paver_a.png")
def mix(a, b, t): return a * (1 - t) + b * t
# target mean colours (Lab), from the approved town ground and the style guide palettes (PAINTED_WORLD_STYLE_GUIDE_v2.md §palette)
T = {
 "water": mix(hexlab("#3F9AA6"), hexlab("#1B4A63"), 0.45),
 "cave": mix(hexlab("#5A5160"), hexlab("#4B3A78"), 0.18),
 "forest": GRASS + np.array([-4.0, 0, 0], np.float32),                       # a little darker than the town grass (standard: forest floor darker)
 "riverground": mix(GRASS, hexlab("#7E9A4A"), 0.25) + np.array([0.0, 0, 0], np.float32),   # v2 correction (director 2026-12-23): closer to town grass; was mix 0.5 and +2 L
 "hub": PAVER, "road": PAVER + np.array([-6.0, 0, 0], np.float32), "bridge": None, "rock": hexlab("#5A5160"),
}
NAMES = ["water", "cave", "forest", "riverground", "hub", "road", "bridge", "rock"]
ATL = np.asarray(Image.open(B + "world_ph__terrain_atlas.png").convert("RGBA")).astype(np.float32)
def cell(i): c, r = i % 8, i // 8; return ATL[r*68+2:r*68+66, c*68+2:c*68+66]
SRC = {n: np.mean([meanlab(cell(k * 4 + j), np.ones((64, 64), bool)) for j in range(4)], 0) for k, n in enumerate(NAMES)}
STRENGTH = {"water": 0.9, "cave": 0.5, "forest": 1.0, "riverground": 1.0, "hub": 0.85, "road": 0.85, "bridge": 0.0, "rock": 0.6}
DEL = {}
for n in NAMES:
    if T[n] is None: DEL[n] = np.zeros(3, np.float32)
    else: DEL[n] = (T[n] - SRC[n]) * STRENGTH[n]
def grade_px(a, cls, k=1.0, soft=True):
    out = a.copy(); l = lab(a[..., :3]); d = DEL[cls] * k
    l2 = l + d.reshape(1, 1, 3)
    if soft:   # tame the brightest accents (flowers, glints): pull L above mean+30 and chroma above 55 back
        m = lab(a[..., :3]).reshape(-1, 3).mean(0)
        over = np.clip(l2[..., 0] - (m[0] + d[0] + 30), 0, None); l2[..., 0] -= over * 0.5
        ch = np.hypot(l2[..., 1], l2[..., 2]); sc = np.where(ch > 55, 1 - (ch - 55) / np.maximum(ch, 1) * 0.5, 1.0); l2[..., 1] *= sc; l2[..., 2] *= sc
    out[..., :3] = rgb(l2); return out
def save(a, name): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(OUT + name, optimize=True)
# 1. terrain atlas: per class, gutter cells included (the whole 68x68 pitch block, margins included, so gutters stay identical to the tile edges)
new = ATL.copy()
for k, n in enumerate(NAMES):
    for j in range(4):
        i = k * 4 + j; c, r = i % 8, i // 8; blk = ATL[r*68:r*68+68, c*68:c*68+68]; new[r*68:r*68+68, c*68:c*68+68] = grade_px(blk, n)
save(new, "world_ph__terrain_atlas.png")
# 2. overlay atlas: each cell takes the class whose ground colour it is closest to
VOTE = json.load(open(HERE + '/ov_class.json'))
OV = np.asarray(Image.open(B + "world_ph__overlay_atlas.png").convert("RGBA")).astype(np.float32); ovn = OV.copy(); cls_of = {}
for i in range(316):
    c, r = i % 16, i // 16; blk = OV[r*68:r*68+68, c*68:c*68+68]
    if (blk[..., 3] > 10).sum() < 20: continue
    m = lab(blk[..., :3])[blk[..., 3] > 10].mean(0); n = NAMES[VOTE[str(i)]] if str(i) in VOTE else min(NAMES, key=lambda q: np.linalg.norm(SRC[q] - m)); cls_of[i] = n
    ovn[r*68:r*68+68, c*68:c*68+68] = grade_px(blk, n)
save(ovn, "world_ph__overlay_atlas.png")
# 3. props atlas: foliage greens follow the forest shift (60 percent), everything else gets a mild chroma and highlight tame
PR = np.asarray(Image.open(B + "world_ph__props_atlas.png").convert("RGBA")).astype(np.float32); l = lab(PR[..., :3]); a = PR[..., 3] > 10
green = a & (l[..., 1] < -8) & (l[..., 0] > 15); d = DEL["forest"] * 0.6; l2 = l.copy(); l2[green] += d.reshape(1, 3)
rest = a & ~green; ch = np.hypot(l[..., 1], l[..., 2]); sc = np.where(ch > 40, 0.88, 1.0); l2[..., 1] = np.where(rest, l[..., 1] * sc, l2[..., 1]); l2[..., 2] = np.where(rest, l[..., 2] * sc, l2[..., 2])
PN = PR.copy(); PN[..., :3] = np.where(a[..., None], rgb(l2), PR[..., :3]); save(PN, "world_ph__props_atlas.png")
# 4. landmark images
for f, cls, k in (("glimmer_hollow", "cave", 0.6), ("cave_gate_closed", "cave", 0.6), ("cave_gate_open", "cave", 0.6), ("eel_pool", "water", 0.8), ("footbridge", "bridge", 1.0)):
    A = np.asarray(Image.open(B + f"world_ph__{f}.png").convert("RGBA")).astype(np.float32); G = grade_px(A, cls, k) if cls != "bridge" else A.copy()
    if cls == "bridge":
        l = lab(A[..., :3]); ch = np.hypot(l[..., 1], l[..., 2]); sc = np.where(ch > 30, 0.85, 1.0); l[..., 1] *= sc; l[..., 2] *= sc; G[..., :3] = rgb(l)
    G[..., 3] = A[..., 3]; G[..., :3] = np.where((A[..., 3] > 0)[..., None], G[..., :3], A[..., :3]); save(G, f"world_ph__{f}.png")
print({n: [round(float(x), 1) for x in DEL[n]] for n in NAMES}); print("overlay classes", {n: sum(1 for v in cls_of.values() if v == n) for n in NAMES})
