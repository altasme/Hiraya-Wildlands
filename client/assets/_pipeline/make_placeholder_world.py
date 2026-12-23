#!/usr/bin/env python3
"""VS-1 PLACEHOLDER world (PH_), procedural: no AI tool, no credits. Builds, from DES's tile map (read-only):
  client/assets/world/placeholder/  terrain atlas, overlay (transition) atlas, props atlas, landmark and NPC sprites (PNG only: the validator allows no .json under client/assets).
  documentation/art/overworld/placeholder_world/world_ph__art_layer_v1.json  the art layer data (ENG decides where it lives in the client).
  documentation/art/overworld/placeholder_world/  preview renders composed ONLY from those files (proves the data is sufficient).
Tile 64 px (PROPOSED). Placeholder art: to be replaced by painted assets keeping ids, sizes and anchors."""
import os, json, math, collections, sys, zlib
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
V2 = os.environ.get("LAYOUT", "v1") == "v2"   # ENG (D-ENG-080): LAYOUT=v2 draws the placeholder world for DES's layout v2 (96 x 70, D-DES-078) into placeholder_world_v2/; the default (v1) is unchanged
OUT = ROOT + "/client/assets/world/placeholder"; PREV = ROOT + ("/documentation/art/overworld/placeholder_world_v2" if V2 else "/documentation/art/overworld/placeholder_world")
os.makedirs(OUT, exist_ok=True); os.makedirs(PREV, exist_ok=True)
SRC = ROOT + "/documentation/design/world/tilemap/region_ph_01_tilemap_" + ("v2" if V2 else "v1") + ".txt"
G = [l for l in open(SRC).read().split("\n")[1 if V2 else 2:] if len(l) == 96]; A = np.array([list(r) for r in G]); H, W = A.shape; T = 64
FOREST = (10, 24, 30, 40); RIVER = (60, 24, 28, 36); CAVE = (33, 0, 30, 24)
ZONES = {"forest": [FOREST], "river": [RIVER], "cave": [CAVE]}
if V2: FOREST = (10, 24, 30, 45); RIVER = (60, 24, 28, 36); ZONES = {"forest": [(10, 24, 30, 13), (10, 37, 7, 32)], "river": [(60, 24, 28, 13), (73, 37, 15, 7), (73, 44, 15, 3), (73, 47, 15, 13)], "cave": [CAVE]}   # data/regions/region_ph_01.json habitat_zones
def inr(x, y, r): return r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]
def hab(x, y): return "cave" if any(inr(x, y, q) for q in ZONES["cave"]) else ("river" if any(inr(x, y, q) for q in ZONES["river"]) else ("forest" if any(inr(x, y, q) for q in ZONES["forest"]) else "hub"))
def ground(x, y):
    ch = A[y, x]
    if ch == "=": return "road"
    if ch == "B": return "bridge"
    if ch == "~": return "water"
    if ch == "#": return "rock"
    if ch == "f": return "forest"
    if ch == "r": return "riverground"
    if ch == "c": return "cave"
    if ch == "G": return "road"
    if ch == "a": return "bridge"
    if ch == "T": return {"cave": "cave", "river": "riverground", "forest": "forest"}.get(hab(x, y), "rock")
    if ch in "sWpEH": return {"cave": "cave", "river": "riverground", "forest": "forest"}.get(hab(x, y), "hub")
    return "hub"
GC = np.array([[ground(x, y) for x in range(W)] for y in range(H)])
CLASSES = ["water", "cave", "forest", "riverground", "hub", "road", "bridge", "rock"]   # priority low -> high (higher feathers onto lower)
PRI = {c: i for i, c in enumerate(CLASSES)}
rng = np.random.default_rng(20261222)
def shash(*a): return zlib.crc32(repr(a).encode())   # stable across runs (python hash() of str is randomised)
def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
# ---- PAINTED STAGE A (H-ART-0142): set PAINTED_STAGE_A=1 to APPEND painted ground sub-tiles, painted overlays, painted prop frames and the painted Tamer Center. Legacy atlas cells, legacy overlay order and legacy prop frames are NOT changed, so the art layer JSON ENG already copied still renders the placeholder world.
DEMO = os.environ.get("CORRECTION_DEMO", "") == "1"   # H-ART-0144 zero-credit correction demo (default off); rendered, reviewed, then derived files are restored from git
PAINT = os.environ.get("PAINTED_STAGE_A", "") == "1"; CUTD = ROOT + "/documentation/art/source/stage_a/cut"; PAINTED_CLS = ("hub", "road", "forest"); TC_VARIANT = os.environ.get("TC_VARIANT", "warm")
SUB = 8                                                                  # a painted ground family is 512 px = 8 x 8 game tiles; cell (x, y) uses sub-tile (x % 8, y % 8), so neighbours join seamlessly
def painted_family(cls):
    im = Image.open(f"{CUTD}/ground_{cls}_512.png").convert("RGBA")
    if DEMO and cls == "hub":                                              # calmer paving: contrast x0.55 around its mean so props, Tamer and the building read first
        a = np.array(im, float); m = a[..., :3].mean(axis=(0, 1)); a[..., :3] = m + (a[..., :3] - m) * 0.55; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im
def painted_sub(cls, sx, sy): return painted_family(cls).crop((sx * 64, sy * 64, sx * 64 + 64, sy * 64 + 64))
# ---------------- drawing helpers ----------------
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
class Canvas:
    """RGBA canvas drawn at 3x and downsampled. Coordinates are in output px."""
    def __init__(s, w, h, k=3): s.w, s.h, s.k = w, h, k; s.im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def K(s, pts): return [v * s.k for v in pts]
    def ell(s, x0, y0, x1, y1, fill, outline=None, w=0): s.d.ellipse(s.K([x0, y0, x1, y1]), fill=fill, outline=outline, width=int(w * s.k))
    def rect(s, x0, y0, x1, y1, fill, outline=None, w=0): s.d.rectangle(s.K([x0, y0, x1, y1]), fill=fill, outline=outline, width=int(w * s.k))
    def rr(s, x0, y0, x1, y1, r, fill, outline=None, w=0): s.d.rounded_rectangle(s.K([x0, y0, x1, y1]), r * s.k, fill=fill, outline=outline, width=int(w * s.k))
    def poly(s, pts, fill, outline=None): s.d.polygon([(x * s.k, y * s.k) for x, y in pts], fill=fill, outline=outline)
    def line(s, pts, fill, w=1): s.d.line([(x * s.k, y * s.k) for x, y in pts], fill=fill, width=max(1, int(w * s.k)), joint="curve")
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)
def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)
def shadow(c, cx, cy, rx, ry, a=70): c.ell(cx - rx, cy - ry, cx + rx, cy + ry, (20, 30, 20, a))
def blob(c, cx, cy, r, col, hi=True):
    c.ell(cx - r, cy - r, cx + r, cy + r, shade(col, .78)); c.ell(cx - r * .92, cy - r * .95, cx + r * .88, cy + r * .85, col)
    if hi: c.ell(cx - r * .6, cy - r * .7, cx + r * .1, cy - r * .1, shade(col, 1.18))
# ---------------- ground textures (seamless, 64 px) ----------------
def wnoise(sig, amp=1.0, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    n = nd.gaussian_filter(r.normal(0, 1, (T, T)), sig, mode="wrap"); return (n - n.mean()) / (n.std() + 1e-6) * amp
def wraps(fn):
    """call fn(dx, dy) for the 9 wrapped offsets so features crossing an edge reappear on the other side"""
    for dx in (-T, 0, T):
        for dy in (-T, 0, T): fn(dx, dy)
def tex(cls, v):
    r = np.random.default_rng(shash(cls, v))
    base = {"forest": "#68B04A", "riverground": "#B8C878", "hub": "#E0CD96", "road": "#CDA56A", "cave": "#85819A", "water": "#3AA6CC", "bridge": "#9A6638", "rock": "#56586A"}[cls]
    b = np.array(hx(base), float)[None, None, :]
    lo = wnoise(5, 1, 1000 + v + 31 * CLASSES.index(cls)); mid = wnoise(2, 1, 2000 + v + 31 * CLASSES.index(cls)); hi = r.normal(0, 1, (T, T))
    img = b * (1 + .06 * lo[..., None] + .035 * mid[..., None] + .02 * hi[..., None])
    if cls == "water":
        yy, xx = np.mgrid[0:T, 0:T]; ph = v * math.pi / 2
        w1 = np.sin(2 * math.pi * (xx * 2 + yy * 1) / T + ph); w2 = np.sin(2 * math.pi * (xx * 1 - yy * 3) / T - ph * 1.0)
        img = img * (1 + .05 * w1[..., None] + .04 * w2[..., None]); img[..., 2] += 6 * (lo > .8)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); c = Canvas(T, T, 4)
    def feat(fn): wraps(lambda dx, dy: fn(dx, dy))
    if cls == "forest":
        for _ in range(46):
            x, y = r.uniform(0, T), r.uniform(0, T); col = shade(hx("#68B04A"), r.uniform(.7, 1.25)); h = r.uniform(3, 7)
            feat(lambda dx, dy, x=x, y=y, col=col, h=h: [c.line([(x + dx + i, y + dy), (x + dx + i * 1.8, y + dy - h)], col, .9) for i in (-1.2, 0, 1.2)])
        for _ in range(2 + (v % 2)):
            x, y = r.uniform(4, T - 4), r.uniform(4, T - 4); fc = [(255, 255, 255, 255), (255, 224, 90, 255), (255, 150, 190, 255)][r.integers(0, 3)]
            feat(lambda dx, dy, x=x, y=y, fc=fc: (c.ell(x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2, fc), c.ell(x + dx - .8, y + dy - .8, x + dx + .8, y + dy + .8, (240, 180, 40, 255))))
        if v == 2:
            for _ in range(3): x, y = r.uniform(0, T), r.uniform(0, T); feat(lambda dx, dy, x=x, y=y: c.ell(x + dx - 2.5, y + dy - 1.5, x + dx + 2.5, y + dy + 1.5, (200, 150, 60, 200)))
    elif cls == "riverground":
        for _ in range(30):
            x, y = r.uniform(0, T), r.uniform(0, T); col = shade(hx("#B8C878"), r.uniform(.8, 1.15)); h = r.uniform(3, 6)
            feat(lambda dx, dy, x=x, y=y, col=col, h=h: c.line([(x + dx, y + dy), (x + dx + 1, y + dy - h)], col, .9))
        for _ in range(7):
            x, y = r.uniform(0, T), r.uniform(0, T); s = r.uniform(1.5, 3.2); g = r.uniform(.8, 1.1)
            feat(lambda dx, dy, x=x, y=y, s=s, g=g: (c.ell(x + dx - s, y + dy - s * .7, x + dx + s, y + dy + s * .7, shade((170, 165, 150), g)), c.ell(x + dx - s * .6, y + dy - s * .6, x + dx + s * .2, y + dy - s * .1, shade((210, 205, 190), g))))
    elif cls == "hub":
        # cobblestones: jittered grid, rounded, outlined
        n = 4; step = T / n
        for i in range(n):
            for j in range(n):
                cx, cy = (i + .5) * step + r.uniform(-3, 3), (j + .5) * step + r.uniform(-3, 3); w2, h2 = step * .46 * r.uniform(.85, 1.05), step * .44 * r.uniform(.85, 1.05); g = r.uniform(.92, 1.1)
                feat(lambda dx, dy, cx=cx, cy=cy, w2=w2, h2=h2, g=g: (c.rr(cx + dx - w2, cy + dy - h2, cx + dx + w2, cy + dy + h2, 4, shade(hx("#E4D3A0"), g), shade(hx("#B49B66"), 1), .9), c.rr(cx + dx - w2 * .7, cy + dy - h2 * .75, cx + dx + w2 * .2, cy + dy - h2 * .1, 3, shade(hx("#F2E6BE"), g))))
    elif cls == "road":
        for _ in range(16):
            x, y = r.uniform(0, T), r.uniform(0, T); s = r.uniform(1.2, 3); g = r.uniform(.8, 1.15)
            feat(lambda dx, dy, x=x, y=y, s=s, g=g: c.ell(x + dx - s, y + dy - s * .7, x + dx + s, y + dy + s * .7, shade((176, 150, 112), g)))
        for k in (T * .3, T * .7):
            feat(lambda dx, dy, k=k: c.line([(dx, k + dy), (T + dx, k + dy + 1)], (176, 140, 92, 120), 1.4))
    elif cls == "cave":
        for _ in range(3):
            x, y = r.uniform(0, T), r.uniform(0, T); pts = [(x, y)]
            for _k in range(5): pts.append((pts[-1][0] + r.uniform(-7, 7), pts[-1][1] + r.uniform(3, 9)))
            feat(lambda dx, dy, pts=pts: c.line([(px + dx, py + dy) for px, py in pts], (60, 56, 78, 200), .9))
        for _ in range(5):
            x, y = r.uniform(0, T), r.uniform(0, T); col = [(150, 220, 255, 255), (190, 160, 255, 255), (120, 240, 220, 255)][r.integers(0, 3)]
            feat(lambda dx, dy, x=x, y=y, col=col: (c.poly([(x + dx, y + dy - 3), (x + dx + 1.6, y + dy), (x + dx, y + dy + 1.6), (x + dx - 1.6, y + dy)], col)))
        for _ in range(6):
            x, y = r.uniform(0, T), r.uniform(0, T); s = r.uniform(1.5, 3)
            feat(lambda dx, dy, x=x, y=y, s=s: c.ell(x + dx - s, y + dy - s * .7, x + dx + s, y + dy + s * .7, (110, 106, 128, 255)))
    elif cls == "water":
        for _ in range(5):
            x, y = r.uniform(0, T), r.uniform(0, T); L = r.uniform(5, 11)
            feat(lambda dx, dy, x=x, y=y, L=L: c.line([(x + dx - L, y + dy), (x + dx, y + dy - 1.2), (x + dx + L, y + dy)], (210, 240, 255, 150), 1))
        for _ in range(3):
            x, y = r.uniform(0, T), r.uniform(0, T)
            feat(lambda dx, dy, x=x, y=y: (c.line([(x + dx - 2, y + dy), (x + dx + 2, y + dy)], (255, 255, 255, 210), 1), c.line([(x + dx, y + dy - 2), (x + dx, y + dy + 2)], (255, 255, 255, 210), 1)))
    elif cls == "bridge":
        for k in range(4):
            y0 = k * 16; col = shade(hx("#9A6638"), [1.0, .92, 1.07, .97][(k + v) % 4]); c.rect(0, y0, T, y0 + 15, col); c.rect(0, y0 + 15, T, y0 + 16, (60, 38, 22, 255))
            c.rect(0, y0 + 1, T, y0 + 3, shade(hx("#B98150"), 1)); [c.ell(x - 1, y0 + 7, x + 1, y0 + 9, (60, 40, 28, 255)) for x in (6, 58)]
            xs = (r.uniform(10, 54),); c.line([(xs[0], y0 + 4), (xs[0] + 12, y0 + 5)], (110, 72, 40, 200), .8)
    elif cls == "rock":
        for _ in range(5):
            x, y = r.uniform(0, T), r.uniform(0, T); s = r.uniform(8, 16); pts = [(x + s * math.cos(a) * r.uniform(.7, 1.1), y + s * math.sin(a) * r.uniform(.6, 1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
            feat(lambda dx, dy, pts=pts: (c.poly([(px + dx, py + dy) for px, py in pts], (96, 98, 116, 255)), c.poly([(px + dx - 1.5, py + dy - 1.5) for px, py in pts[:4]], (122, 124, 142, 255))))
    ov = c.out(); im.alpha_composite(ov); return im
# ---------------- atlases ----------------
PAD = int(os.environ.get('ATLAS_GUTTER_PX', '2')); PITCH = T + 2 * PAD   # DEFAULT 2: ENG's reader now reads cell_pitch_px and margin_px from the JSON (H-ENG-0082); ATLAS_GUTTER_PX=0 gives the old 64 px pitch     # optional extruded gutter so linear filtering and sub-pixel scrolling cannot bleed neighbouring cells
def put_cell(atlas, im, col, row):
    ox, oy = col * PITCH, row * PITCH; big = Image.new("RGBA", (PITCH, PITCH)); a = np.array(im); a = np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"); atlas.paste(Image.fromarray(a, "RGBA"), (ox, oy))
GROUND_V = 4; VARS = {c: GROUND_V for c in CLASSES}
gtiles = {}; PAINTED_BASE = {c: len(CLASSES) * GROUND_V + i * SUB * SUB for i, c in enumerate(PAINTED_CLS)}
ga = Image.new("RGBA", (8 * PITCH, ((len(CLASSES) * GROUND_V + (SUB * SUB * len(PAINTED_CLS) if PAINT else 0) + 7) // 8) * PITCH))
for i, cls in enumerate(CLASSES):
    for v in range(GROUND_V): n = i * GROUND_V + v; im = tex(cls, v); put_cell(ga, im, n % 8, n // 8); gtiles[f"{cls}_{v}"] = n
if PAINT:
    for cls in PAINTED_CLS:
        for sy in range(SUB):
            for sx in range(SUB): n = PAINTED_BASE[cls] + sx + sy * SUB; put_cell(ga, painted_sub(cls, sx, sy), n % 8, n // 8); gtiles[f"{cls}_p{sx}_{sy}"] = n
ga.save(OUT + "/world_ph__terrain_atlas.png", optimize=True)
def gtex(cls, v): n = gtiles[f"{cls}_{v % GROUND_V}"]; return ga.crop(((n % 8) * PITCH + PAD, (n // 8) * PITCH + PAD, (n % 8) * PITCH + PAD + T, (n // 8) * PITCH + PAD + T))
# overlay (transition) tiles keyed by (higher-priority class P, 8-bit neighbour mask, variant 0/1)
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0), (1, -1), (1, 1), (-1, 1), (-1, -1)]   # N E S W NE SE SW NW
def edge_disp(phase, amp=4.5):
    t = np.arange(T); return amp * (np.sin(2 * math.pi * (t * 2 + phase) / T) * .6 + np.sin(2 * math.pi * (t * 5 + phase * 3) / T) * .4)
def overlay_alpha(P, mask, painted=False):
    F = {"rock": 11, "road": 12, "hub": 14, "bridge": 6, "water": 12}.get(P, 15); soft = 5 if P in ("rock", "bridge") else 8; amp = 4.5
    if painted: F = {"hub": 19, "road": 17, "forest": 21}[P]; soft = 11; amp = 7.5          # painted: wider, softer, more organic feather
    yy, xx = np.mgrid[0:T, 0:T].astype(float); a = np.zeros((T, T))
    dN = edge_disp(3, amp)[None, :]; dS = edge_disp(11, amp)[None, :]; dW = edge_disp(7, amp)[:, None]; dE = edge_disp(17, amp)[:, None]
    if mask & 1: a = np.maximum(a, np.clip((F + dN - yy) / soft + .5, 0, 1))
    if mask & 2: a = np.maximum(a, np.clip((F + dE - (T - 1 - xx)) / soft + .5, 0, 1))
    if mask & 4: a = np.maximum(a, np.clip((F + dS - (T - 1 - yy)) / soft + .5, 0, 1))
    if mask & 8: a = np.maximum(a, np.clip((F + dW - xx) / soft + .5, 0, 1))
    for bit, (cx, cy) in zip((16, 32, 64, 128), ((T, 0), (T, T), (0, T), (0, 0))):
        orth = {16: (1, 2), 32: (2, 4), 64: (4, 8), 128: (8, 1)}[bit]
        if (mask & bit) and not (mask & orth[0]) and not (mask & orth[1]):
            dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); a = np.maximum(a, np.clip((F * 1.05 - dist) / soft + .5, 0, 1))
    return a
ov_keys = {}; ov_imgs = []
def overlay_index(P, mask, v, onto_water):
    k = (P, mask, v, onto_water)
    if k in ov_keys: return ov_keys[k]
    a = overlay_alpha(P, mask); t = np.array(gtex(P, v).convert("RGBA"), float)
    edge = a * (1 - a) * 4; rgb = t[..., :3]
    dark = {"rock": .45, "road": .8, "hub": .85, "bridge": .55}.get(P, .88); rgb = rgb * (1 - (1 - dark) * edge[..., None])
    if onto_water and P != "bridge": rgb = rgb * (1 - .35 * edge[..., None]) + np.array([245, 250, 255.]) * (.35 * edge[..., None] * (a < .6)[..., None])
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8); ov_keys[k] = len(ov_imgs); ov_imgs.append(Image.fromarray(out, "RGBA")); return ov_keys[k]
def overlay_index_sub(P, mask, sx, sy, onto_water):
    k = (P, mask, "p", sx, sy, onto_water)
    if k in ov_keys: return ov_keys[k]
    a = overlay_alpha(P, mask, True); t = np.array(painted_sub(P, sx, sy), float); edge = a * (1 - a) * 4; rgb = t[..., :3]
    rgb = rgb * (1 - .06 * edge[..., None])                                  # painted: only a very soft edge shade (no outline)
    if onto_water: rgb = rgb * (1 - .25 * edge[..., None]) + np.array([245, 250, 255.]) * (.25 * edge[..., None] * (a < .6)[..., None])
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8); ov_keys[k] = len(ov_imgs); ov_imgs.append(Image.fromarray(out, "RGBA")); return ov_keys[k]
cell_ground = np.zeros((H, W), int); cell_over = {}
def vt(x, y): return (x * 7 + y * 13 + (x * y) % 5) % GROUND_V
for y in range(H):
    for x in range(W):
        cls = GC[y, x]; cell_ground[y, x] = gtiles[f"{cls}_{(vt(x, y) if cls != 'water' else (x + y) % 4)}"]
        byP = collections.defaultdict(int)
        for bit, (dx, dy) in enumerate(DIRS):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and PRI[GC[ny, nx]] > PRI[cls] and not (GC[ny, nx] == "bridge" and cls != "water"): byP[GC[ny, nx]] |= 1 << bit
        lst = []
        for P in sorted(byP, key=lambda p: PRI[p]):
            m = byP[P]
            if m & 15 or m & 240: lst.append(overlay_index(P, m, (x + y) % 2, cls == "water"))
        if lst: cell_over[(x, y)] = lst
GP = GC.copy()
if DEMO:                                                                   # plaza = paving only around the Tamer Center and spawn; the rest of the old hub class is drawn as grass (visual only, collision untouched)
    for yy_ in range(H):
        for xx_ in range(W):
            if GC[yy_, xx_] == "hub" and ((xx_ - 47.5) / 7.5) ** 2 + ((yy_ - 49.5) / 5.0) ** 2 > 1.0: GP[yy_, xx_] = "forest"
if PAINT:                                                                    # second pass: same neighbour logic, painted material, appended indices
    cell_over_legacy = cell_over; cell_over = {}
    for y in range(H):
        for x in range(W):
            cls = GP[y, x]; byP = collections.defaultdict(int)
            for bit, (dx, dy) in enumerate(DIRS):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and PRI[GP[ny, nx]] > PRI[cls] and not (GP[ny, nx] == "bridge" and cls != "water"): byP[GP[ny, nx]] |= 1 << bit
            lst = []
            for P_ in sorted(byP, key=lambda p: PRI[p]):
                m = byP[P_]
                if m & 15 or m & 240: lst.append(overlay_index_sub(P_, m, x % SUB, y % SUB, cls == "water") if P_ in PAINTED_CLS else overlay_index(P_, m, (x + y) % 2, cls == "water"))
            if lst: cell_over[(x, y)] = lst
    for y in range(H):
        for x in range(W):
            if GP[y, x] in PAINTED_CLS: cell_ground[y, x] = PAINTED_BASE[GP[y, x]] + (x % SUB) + (y % SUB) * SUB
ncol = 16; oa = Image.new("RGBA", (ncol * PITCH, ((len(ov_imgs) + ncol - 1) // ncol) * PITCH))
for i, im in enumerate(ov_imgs): put_cell(oa, im, i % ncol, i // ncol)
oa.save(OUT + "/world_ph__overlay_atlas.png", optimize=True)
# ---------------- props ----------------
PROPS = {}   # id -> (Image, anchor)
def add(pid, c, anchor): PROPS[pid] = (c.out() if isinstance(c, Canvas) else c, anchor)
def tree(pid, kind):
    c = Canvas(192, 224); shadow(c, 96, 206, 54, 12); r = np.random.default_rng(shash(pid))
    trunk = hx("#6B4426"); c.poly([(86, 205), (90, 120), (104, 120), (110, 205)], trunk + (255,)); c.line([(94, 130), (96, 200)], shade(trunk, .7), 2); c.line([(103, 140), (104, 190)], shade(trunk, 1.25), 1.4)
    pal = {"a": "#3E9A48", "b": "#69B83F", "c": "#4AA58A", "willow": "#7FB85A"}[kind]; col = hx(pal)
    if kind == "willow":
        for cx, cy, rr in ((96, 78, 56), (62, 96, 36), (130, 96, 36)): blob(c, cx, cy, rr, col)
        for i in range(26):
            x = 40 + i * 4.2; L = r.uniform(40, 82); c.line([(x, 96 + abs(i - 13) * -1.2 + 8), (x + r.uniform(-4, 4), 96 + L)], shade(col, r.uniform(.85, 1.2)), 2.2)
    else:
        for cx, cy, rr in ((96, 74, 62), (58, 108, 44), (134, 108, 44), (96, 100, 50)): blob(c, cx, cy, rr, col)
        for _ in range(14):
            x, y = r.uniform(44, 148), r.uniform(40, 130); c.ell(x - 5, y - 3, x + 5, y + 3, shade(col, r.uniform(1.1, 1.35)))
        if kind == "c":
            for _ in range(11): x, y = r.uniform(48, 144), r.uniform(46, 130); c.ell(x - 3, y - 3, x + 3, y + 3, (255, 170, 200, 255))
        if kind == "b":
            for _ in range(8): x, y = r.uniform(50, 142), r.uniform(50, 128); c.ell(x - 3, y - 3, x + 3, y + 3, (255, 200, 60, 255))
    add(pid, c, (96, 206))
for k in "abc": tree(f"prop_tree_{k}", k)
tree("prop_tree_willow", "willow")
def bush(pid, berry):
    c = Canvas(96, 80); shadow(c, 48, 70, 34, 7)
    for cx, cy, r_ in ((30, 48, 22), (64, 50, 22), (47, 36, 24)): blob(c, cx, cy, r_, hx("#4FA84C"))
    if berry:
        for x, y in ((28, 44), (44, 30), (62, 46), (52, 52), (36, 56), (70, 56)): c.ell(x - 3.2, y - 3.2, x + 3.2, y + 3.2, (230, 60, 70, 255)); c.ell(x - 1.6, y - 2.4, x, y - .8, (255, 190, 190, 255))
    add(pid, c, (48, 70))
bush("prop_bush_a", False); bush("prop_bush_berry", True)
def rock(pid, w, h, col, moss=True):
    c = Canvas(w, h); shadow(c, w / 2, h - 6, w * .4, 6)
    pts = [(w * .08, h * .85), (w * .02, h * .55), (w * .22, h * .2), (w * .55, h * .08), (w * .86, h * .3), (w * .98, h * .62), (w * .88, h * .86)]
    c.poly(pts, shade(col, .72)); c.poly([(x * .95 + w * .02, y * .93) for x, y in pts], col); c.poly([(w * .2, h * .5), (w * .26, h * .26), (w * .55, h * .16), (w * .6, h * .3), (w * .4, h * .42)], shade(col, 1.25))
    if moss: c.ell(w * .55, h * .1, w * .85, h * .32, (96, 170, 70, 235)); c.ell(w * .62, h * .12, w * .78, h * .24, (130, 200, 90, 255))
    add(pid, c, (w // 2, h - 6))
rock("prop_rock_a", 96, 72, hx("#8C909C")); rock("prop_rock_b", 128, 96, hx("#7D8190")); rock("prop_rock_small", 56, 44, hx("#9A9EAA"), False)
c = Canvas(128, 64); shadow(c, 64, 54, 50, 6); c.rr(8, 22, 120, 52, 12, hx("#7A4E2C") + (255,)); c.ell(100, 22, 124, 52, hx("#C99A62") + (255,)); c.ell(106, 28, 118, 46, hx("#A87A46") + (255,), hx("#7A4E2C") + (255,), 1)
c.line([(14, 30), (92, 30)], hx("#946238") + (255,), 2); c.ell(30, 14, 52, 28, (96, 170, 70, 255)); add("prop_log", c, (64, 54))
c = Canvas(64, 56); shadow(c, 32, 48, 24, 5); c.rr(10, 20, 54, 46, 6, hx("#7A4E2C") + (255,)); c.ell(10, 10, 54, 32, hx("#C99A62") + (255,)); c.ell(18, 14, 46, 28, hx("#A87A46") + (255,), hx("#7A4E2C") + (255,), 1); c.ell(26, 18, 38, 24, hx("#C99A62") + (255,), hx("#7A4E2C") + (255,), 1); add("prop_stump", c, (32, 48))
def flowers(pid, col):
    c = Canvas(48, 40); r = np.random.default_rng(shash(pid))
    for x in (10, 22, 34): c.line([(x, 34), (x + r.uniform(-2, 2), 18 + r.uniform(-3, 3))], (60, 130, 50, 255), 1.2); c.line([(x, 34), (x - 7, 26)], (80, 160, 60, 255), 1.4)
    for x, y in ((10, 16), (24, 12), (36, 18)):
        for a in range(5): ang = a * 2 * math.pi / 5; c.ell(x + 3.5 * math.cos(ang) - 3, y + 3.5 * math.sin(ang) - 3, x + 3.5 * math.cos(ang) + 3, y + 3.5 * math.sin(ang) + 3, col)
        c.ell(x - 2, y - 2, x + 2, y + 2, (255, 215, 70, 255))
    add(pid, c, (24, 36))
for n, col in (("pink", (255, 130, 180, 255)), ("white", (255, 255, 255, 255)), ("blue", (120, 170, 255, 255)), ("orange", (255, 160, 60, 255))): flowers(f"prop_flowers_{n}", col)
c = Canvas(40, 32)
for i, (x, h) in enumerate(((10, 22), (18, 28), (26, 20), (32, 24))): c.line([(x, 30), (x + (i - 1.5) * 2.5, 30 - h)], (82, 164, 62, 255), 2.4)
add("prop_tuft", c, (20, 30))
def mush(pid, cap, glow=False):
    c = Canvas(56, 52)
    if glow: c.ell(0, 0, 56, 52, cap[:3] + (50,)); c.ell(8, 8, 48, 46, cap[:3] + (60,))
    for x, y, s in ((18, 40, 1), (36, 42, .8), (28, 32, .7)):
        c.rr(x - 3 * s, y - 14 * s, x + 3 * s, y, 2, (240, 230, 210, 255)); c.ell(x - 11 * s, y - 24 * s, x + 11 * s, y - 8 * s, cap)
        c.ell(x - 6 * s, y - 21 * s, x - 2 * s, y - 17 * s, (255, 255, 255, 230)); c.ell(x + 2 * s, y - 18 * s, x + 6 * s, y - 14 * s, (255, 255, 255, 230))
    add(pid, c, (28, 44))
mush("prop_mushroom_red", (220, 60, 56, 255)); mush("prop_mushroom_glow", (90, 200, 255, 255), True)
def reeds(pid, n):
    c = Canvas(64, 96); r = np.random.default_rng(n)
    for i in range(7):
        x = 10 + i * 7 + r.uniform(-2, 2); h = r.uniform(50, 88); lean = r.uniform(-8, 8); c.line([(x, 92), (x + lean, 92 - h)], (96, 160, 70, 255), 2.2)
        if i % 2 == 0: c.rr(x + lean - 2.4, 92 - h - 2, x + lean + 2.4, 92 - h + 14, 2, (120, 74, 40, 255))
    add(pid, c, (32, 90))
reeds("prop_reeds_a", 1); reeds("prop_reeds_b", 2)
c = Canvas(56, 36); c.ell(2, 4, 54, 32, (64, 150, 80, 255)); c.ell(6, 6, 50, 28, (84, 176, 96, 255)); c.poly([(28, 18), (54, 10), (54, 22)], (60, 160, 200, 255))
c.ell(26, 6, 42, 18, (255, 170, 200, 255)); c.ell(30, 8, 38, 16, (255, 220, 120, 255)); add("prop_lily", c, (28, 20))
def stalag(pid, h, glow):
    w = 96; c = Canvas(w, h); shadow(c, w / 2, h - 6, 34, 6, 90)
    c.poly([(14, h - 8), (30, h * .4), (44, 8), (54, h * .35), (80, h - 8)], hx("#615D7A") + (255,)); c.poly([(24, h - 8), (36, h * .42), (44, 8), (50, h * .5), (50, h - 8)], hx("#8884A4") + (255,))
    c.poly([(44, 8), (54, h * .35), (50, h * .5)], hx("#4C4864") + (255,))
    if glow: c.ell(54, h * .35, 62, h * .35 + 14, (150, 220, 255, 255))
    add(pid, c, (w // 2, h - 8))
stalag("prop_stalagmite_a", 128, False); stalag("prop_stalagmite_b", 96, True); stalag("prop_stalagmite_c", 112, False)
def crystal(pid, col, n):
    c = Canvas(96, 112); r = np.random.default_rng(n); c.ell(4, 22, 92, 110, col[:3] + (38,)); c.ell(16, 38, 80, 108, col[:3] + (50,)); shadow(c, 48, 102, 32, 6, 80)
    for x, h, w_ in ((48, 80, 11), (28, 56, 9), (68, 62, 9), (40, 38, 7)):
        c.poly([(x - w_, 100), (x - w_ * .6, 100 - h * .75), (x, 100 - h), (x + w_ * .6, 100 - h * .75), (x + w_, 100)], shade(col, .8))
        c.poly([(x - w_ * .6, 100), (x - w_ * .35, 100 - h * .72), (x, 100 - h), (x, 100)], shade(col, 1.15)); c.line([(x - 1, 100 - h + 4), (x - 1, 100 - h * .5)], (255, 255, 255, 190), 1.4)
    add(pid, c, (48, 102))
crystal("prop_crystal_blue", (110, 200, 255, 255), 1); crystal("prop_crystal_violet", (180, 140, 255, 255), 2); crystal("prop_crystal_teal", (100, 235, 210, 255), 3)
c = Canvas(64, 96); shadow(c, 32, 90, 18, 4); c.rect(28, 30, 36, 92, hx("#7A4E2C") + (255,)); c.rr(6, 14, 58, 44, 4, hx("#B98150") + (255,), hx("#5A3A20") + (255,), 1.5); c.rr(10, 18, 54, 26, 2, hx("#D9A86A") + (255,)); c.line([(14, 34), (46, 34)], (90, 56, 30, 255), 2); add("prop_signpost", c, (32, 90))
c = Canvas(48, 112); shadow(c, 24, 106, 14, 4); c.ell(-8, 4, 56, 56, (255, 210, 120, 70)); c.rect(21, 34, 27, 108, (62, 52, 44, 255)); c.rr(12, 12, 36, 40, 4, (70, 58, 46, 255)); c.rr(15, 15, 33, 37, 3, (255, 226, 140, 255)); c.poly([(10, 14), (24, 2), (38, 14)], (70, 58, 46, 255)); add("prop_lantern_post", c, (24, 106))
c = Canvas(64, 64); shadow(c, 32, 58, 26, 5); c.rr(6, 24, 58, 58, 3, hx("#B98150") + (255,), (90, 56, 30, 255), 1.4); c.line([(6, 41), (58, 41)], (90, 56, 30, 255), 1.4); c.line([(32, 24), (32, 58)], (90, 56, 30, 255), 1.4); c.rr(14, 8, 50, 30, 3, hx("#CE9660") + (255,), (90, 56, 30, 255), 1.4); add("prop_crate", c, (32, 58))
c = Canvas(56, 64); shadow(c, 28, 58, 20, 5); c.ell(6, 6, 50, 62, hx("#8A5A32") + (255,)); c.rect(6, 22, 50, 46, hx("#8A5A32") + (255,)); c.ell(6, 2, 50, 20, hx("#B98150") + (255,), (70, 44, 24, 255), 1.4); [c.line([(6, y), (50, y)], (60, 60, 70, 255), 3) for y in (16, 34, 52)]; add("prop_barrel", c, (28, 58))
c = Canvas(96, 56); shadow(c, 48, 50, 40, 5); c.rr(6, 20, 90, 32, 3, hx("#B98150") + (255,), (90, 56, 30, 255), 1.2); c.rect(12, 32, 18, 50, hx("#6E4526") + (255,)); c.rect(78, 32, 84, 50, hx("#6E4526") + (255,)); c.rr(6, 8, 90, 18, 3, hx("#CE9660") + (255,), (90, 56, 30, 255), 1.2); add("prop_bench", c, (48, 50))
c = Canvas(64, 64); shadow(c, 32, 58, 24, 5); c.rr(8, 34, 56, 58, 4, hx("#9B6A40") + (255,), (80, 50, 28, 255), 1.4)
for x, y, col in ((18, 28, (255, 120, 160, 255)), (32, 22, (255, 220, 90, 255)), (46, 28, (170, 130, 255, 255))): c.ell(x - 9, y - 6, x + 9, y + 8, (70, 150, 60, 255)); c.ell(x - 5, y - 8, x + 5, y + 2, col)
add("prop_planter", c, (32, 58))
c = Canvas(64, 48); c.rect(4, 14, 10, 44, hx("#8A5A32") + (255,)); c.rect(54, 14, 60, 44, hx("#8A5A32") + (255,)); [c.rr(2, y, 62, y + 7, 2, hx("#B98150") + (255,), (90, 56, 30, 255), 1) for y in (16, 30)]; add("prop_fence", c, (32, 44))
c = Canvas(56, 44); shadow(c, 28, 38, 24, 4, 60); c.ell(8, 6, 48, 40, (150, 150, 165, 255)); c.ell(12, 8, 44, 34, (95, 190, 220, 255)); c.ell(14, 10, 30, 20, (190, 235, 250, 255)); add("prop_puddle", c, (28, 36))
c = Canvas(40, 28)
for x, y, s in ((8, 18, 5), (20, 12, 6), (30, 19, 4), (16, 22, 3)): c.ell(x - s, y - s * .7, x + s, y + s * .7, (120, 124, 140, 255)); c.ell(x - s * .6, y - s * .6, x + s * .1, y - s * .1, (170, 174, 190, 255))
add("prop_pebbles", c, (20, 22))
c = Canvas(48, 36); r = np.random.default_rng(9)
for x, y in ((12, 22), (26, 14), (34, 26), (20, 28)): c.poly([(x - 6, y), (x, y - 4), (x + 7, y + 1), (x, y + 5)], [(230, 140, 50, 255), (210, 90, 40, 255), (240, 190, 70, 255), (190, 110, 50, 255)][int(x) % 4])
add("prop_leaves", c, (24, 30))
# painted props (Stage A): sprites cut from the kit sheets, fitted by target size, APPENDED as new frames (legacy frames untouched)
PPROPS = {}
def sprite(nm): return Image.open(f"{CUTD}/sprite_{nm}.png").convert("RGBA")
def fit_prop(im, tw=None, th=None, k=None):
    k = k if k is not None else (tw / im.width if tw else th / im.height); sw, sh = max(1, round(im.width * k)), max(1, round(im.height * k)); sp = im.resize((sw, sh), Image.LANCZOS)
    pad = 10; fw, fh = sw + 2 * pad, sh + pad + 8; fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    sh_im = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); d = ImageDraw.Draw(sh_im); rx = sw * .36; ry = max(3, sw * .06); cy = pad + sh - 3; d.ellipse([fw / 2 - rx, cy - ry, fw / 2 + rx, cy + ry], fill=(24, 44, 28, 70)); sh_im = sh_im.filter(ImageFilter.GaussianBlur(2.2))
    fr.alpha_composite(sh_im); fr.alpha_composite(sp, (pad, pad)); return fr, (fw // 2, pad + sh - 3)
if PAINT:
    k_t = 200.0 / sprite("tree_round").width
    for pid, nm in (("prop_tree_a", "tree_round"), ("prop_tree_b", "tree_slender"), ("prop_tree_c", "tree_blossom"), ("prop_tree_hero", "tree_hero")): PPROPS[pid] = fit_prop(sprite(nm), k=k_t)
    for pid, nm, tw in (("prop_rock_b", "rock_large", 128), ("prop_rock_a", "rock_medium", 100), ("prop_rock_small", "rock_pebbles", 64), ("prop_bush_a", "bush_plain", 96), ("prop_bush_berry", "bush_berry", 96)): PPROPS[pid] = fit_prop(sprite(nm), tw=tw)
    for pid, nm, th in (("prop_lantern_post", "lantern_post", 150), ("prop_planter", "planter", 84), ("prop_signpost", "signpost", 100)): PPROPS[pid] = fit_prop(sprite(nm), th=th)
# pack props
PIDS = sorted(PROPS); mw = 0; x = y = rh = 0; AW = 1024; frames = {}
for pid in PIDS:
    im, anc = PROPS[pid]
    if x + im.width > AW: x = 0; y += rh + 2; rh = 0
    frames[pid] = {"x": x, "y": y, "w": im.width, "h": im.height, "anchor": list(anc)}; x += im.width + 2; rh = max(rh, im.height)
legacy_frames = dict(frames); xtra = {}
if PAINT:                                                                   # append painted frames below the legacy block; ids stay the same (hero tree is new)
    x = 0; y += rh + 2; rh = 0
    for pid in sorted(PPROPS):
        im, anc = PPROPS[pid]
        if x + im.width > AW: x = 0; y += rh + 2; rh = 0
        xtra[pid] = {"x": x, "y": y, "w": im.width, "h": im.height, "anchor": list(anc)}; x += im.width + 2; rh = max(rh, im.height)
pa = Image.new("RGBA", (AW, y + rh + 2))
for pid in PIDS: f = legacy_frames[pid]; pa.alpha_composite(PROPS[pid][0], (f["x"], f["y"]))
for pid, f in xtra.items(): pa.alpha_composite(PPROPS[pid][0], (f["x"], f["y"])); frames[pid] = f
pa.save(OUT + "/world_ph__props_atlas.png", optimize=True)
# ---------------- landmarks and characters ----------------
def save(name, im, anchor): im.save(OUT + f"/world_ph__{name}.png", optimize=True); return {"file": f"world_ph__{name}.png", "w": im.width, "h": im.height, "anchor": list(anchor)}
LM = {}
def tamer_center():
    c = Canvas(448, 384, 2); WL = hx("#E9D9B4"); RF = hx("#B5563C"); RF2 = hx("#8E3F2F")
    shadow(c, 256, 372, 150, 10, 80)
    c.rect(144, 262, 376, 380, WL + (255,), hx("#8E7B52") + (255,), 2); c.rect(144, 262, 376, 276, shade(WL, .86))
    for x in (176, 336): c.rr(x, 296, x + 32, 336, 3, (120, 190, 230, 255), (90, 70, 46, 255), 2); c.line([(x + 16, 296), (x + 16, 336)], (90, 70, 46, 255), 1.5)
    c.rr(256, 316, 320, 384, 6, hx("#7A4E2C") + (255,), (60, 40, 22, 255), 2); c.ell(304, 350, 310, 356, (255, 215, 90, 255))
    c.rr(244, 296, 332, 316, 4, hx("#2F6F5A") + (255,)); c.line([(258, 306), (318, 306)], (255, 245, 210, 255), 2.5)   # plain sign bar, no symbol
    c.poly([(16, 270), (60, 188), (392, 188), (440, 270)], RF2 + (255,)); c.poly([(24, 266), (66, 194), (386, 194), (432, 266)], RF + (255,))
    for x in range(40, 430, 28): c.line([(x, 268), (x + 8, 196)], shade(RF, .8), 2)
    c.rect(140, 266, 440, 276, shade(RF2, .8))                                    # eave edge: west 104 px beyond the body edge 144-ish, east 56 px (<= 128 W / 64 E)
    c.poly([(140, 190), (148, 40), (300, 40), (320, 190)], RF2 + (255,)); c.poly([(150, 186), (156, 50), (296, 50), (312, 186)], shade(RF, 1.08))
    for x in range(160, 300, 24): c.line([(x, 52), (x + 5, 184)], shade(RF, .82), 2)
    c.rr(184, 74, 268, 130, 6, (250, 236, 190, 255), (110, 70, 40, 255), 3); c.ell(204, 82, 248, 122, (120, 200, 160, 255)); c.poly([(226, 118), (214, 100), (226, 86), (240, 100)], (255, 255, 255, 255)); c.line([(226, 118), (226, 90)], (60, 130, 100, 255), 2)   # plain leaf emblem, no cross
    c.ell(194, 30, 246, 48, (100, 70, 40, 255)); c.rect(218, 6, 222, 34, (110, 80, 50, 255)); c.poly([(222, 8), (252, 16), (222, 24)], (230, 80, 70, 255))
    return c.out()
im = tamer_center(); arr = np.array(im); arr[:192, :128, 3] = 0; arr[:192, 320:, 3] = 0    # enforce DES taper: rows y44-46 opaque only at x<=46 (image x 128-320)
arr[:, :0, 3] = 0; im = Image.fromarray(arr, "RGBA")
if V2: im = Image.fromarray(np.array(tamer_center()), "RGBA").resize((1523, 538), Image.LANCZOS)   # v2 body is 13 x 8 tiles: the placeholder is stretched to it (door at the tile (45, 50)); ART's painted building replaces it
LM["tamer_center"] = save("tamer_center", im, (0, 0)); LM["tamer_center"]["world_origin_px"] = [int(45.5 * T - 979), 50 * T - 538] if V2 else [44 * T - 128, 47 * T - 192]
if PAINT:
    src = Image.open(f"{CUTD}/landmark_tamer_center_{TC_VARIANT}.png").convert("RGBA"); HS = 352 if DEMO else 300; WS = round(src.width * HS / src.height); sp = src.resize((WS, HS), Image.LANCZOS)
    DOOR = {"warm": 0.653, "plain": 0.725}[TC_VARIANT]; x0 = round(288 - DOOR * WS); box = Image.new("RGBA", (448, 384), (0, 0, 0, 0))
    shd = Image.new("RGBA", (448, 384), (0, 0, 0, 0)); ImageDraw.Draw(shd).ellipse([x0 + WS * .06, 384 - 20, x0 + WS * .96, 384 - 2], fill=(24, 44, 28, 80)); shd = shd.filter(ImageFilter.GaussianBlur(4)); box.alpha_composite(shd)
    box.alpha_composite(sp, (x0, 384 - 6 - HS)); ba = np.array(box); viol = int((ba[:192, 320:, 3] > 10).sum()); ba[:192, 320:, 3] = 0   # DES taper (D-DES-062): rows y44-46 opaque only at x <= 46
    LM["tamer_center"] = save("tamer_center_a", Image.fromarray(ba, "RGBA"), (0, 0)); LM["tamer_center"]["world_origin_px"] = [44 * T - 128, 47 * T - 192]
    LM["tamer_center"]["note"] = f"PAINTED (Beacon Tower, {TC_VARIANT}); same 448x384 box and origin as the placeholder; sprite {WS}x{HS} at x {x0}; door centre x 288 = entrance tile 46; taper violations masked: {viol} px; walls sit within footprint x128-383 +- overhang"
else: LM["tamer_center"]["note"] = "448x384 inside the 512x384 envelope; image y 0-191 = tile rows 44-46 (opaque only in x 128-319 = tiles 44-46); rows 47-49 below; row 50 and entrance (46,50) clear; door at image x 256-319."
def gate(open_):
    c = Canvas(384, 192, 2); shadow(c, 192, 186, 170, 6, 70); st = hx("#74708C")
    c.poly([(0, 192), (0, 70), (40, 40), (344, 40), (384, 70), (384, 192)], shade(st, .7))
    c.poly([(8, 192), (8, 76), (46, 48), (338, 48), (376, 76), (376, 192)], st + (255,)); c.poly([(18, 192), (18, 82), (52, 56), (332, 56), (366, 82), (366, 192)], shade(st, 1.14))
    for x in range(30, 360, 54): c.line([(x, 64), (x + 6, 190)], shade(st, .86), 2)
    c.poly([(70, 192), (70, 92), (192, 62), (314, 92), (314, 192)], shade(st, .45))
    if open_:
        c.poly([(86, 192), (86, 100), (192, 76), (298, 100), (298, 192)], (14, 12, 26, 255)); c.ell(150, 120, 234, 180, (60, 50, 100, 120))
        c.poly([(70, 192), (70, 100), (112, 92), (112, 192)], hx("#6A4326") + (255,), (50, 32, 20, 255)); c.poly([(314, 192), (314, 100), (272, 92), (272, 192)], hx("#6A4326") + (255,), (50, 32, 20, 255))
    else:
        c.poly([(80, 192), (80, 98), (192, 72), (304, 98), (304, 192)], hx("#7A4E2C") + (255,), (50, 32, 20, 255)); [c.line([(x, 90), (x, 192)], (60, 38, 22, 255), 2) for x in range(112, 300, 32)]
        [c.line([(80, y), (304, y - 4)], (70, 72, 84, 255), 5) for y in (118, 160)]; c.ell(184, 130, 200, 146, (200, 180, 90, 255), (60, 50, 30, 255), 2)
    return c.out()
LM["cave_gate_closed"] = save("cave_gate_closed", gate(False), (0, 192)); LM["cave_gate_open"] = save("cave_gate_open", gate(True), (0, 192))
for k in ("cave_gate_closed", "cave_gate_open"): LM[k]["world_origin_px"] = [45 * T, 25 * T - 192]; LM[k]["note"] = "bottom edge at the south edge of tile row 24; gate tiles x45-50 (6 wide)"
def footbridge():
    c = Canvas(448, 192, 2); c.rect(0, 0, 448, 192, (0, 0, 0, 0)); c.rect(0, 10, 448, 26, (0, 0, 0, 40))
    for y0 in (0, 160):
        c.rect(0, y0 + 8, 448, y0 + 22, hx("#7A4E2C") + (255,), (50, 32, 20, 255), 1.5); c.rect(0, y0 + 8, 448, y0 + 12, hx("#B98150") + (255,))
        for x in range(8, 448, 64): c.rr(x, y0 - 10, x + 12, y0 + 30, 3, hx("#5E3A20") + (255,), (40, 26, 16, 255), 1.5); c.ell(x - 1, y0 - 16, x + 13, y0 - 4, hx("#C99A62") + (255,))
    c.rect(0, 190, 448, 192, (40, 26, 16, 90)); return c.out()
LM["footbridge"] = save("footbridge", footbridge().resize((320, 192), Image.LANCZOS) if V2 else footbridge(), (0, 192)); LM["footbridge"]["world_origin_px"] = [62 * T, 54 * T] if V2 else [66 * T, 44 * T]; LM["footbridge"]["note"] = "rails along the north and south edges only; deck tiles come from ground class bridge; 7x3 tiles"
def eel_pool():
    c = Canvas(192, 128, 3); c.ell(2, 8, 190, 124, (30, 90, 70, 110)); c.ell(6, 12, 186, 118, (74, 190, 200, 255), (38, 120, 120, 255), 3); c.ell(20, 22, 170, 104, (96, 214, 214, 255))
    for rx in (30, 52, 74): c.ell(96 - rx, 64 - rx * .55, 96 + rx, 64 + rx * .55, None, (230, 252, 255, 160), 1.5)
    c.ell(84, 56, 108, 72, (255, 255, 255, 120)); c.ell(120, 44, 160, 56, (40, 90, 110, 140)); c.line([(120, 50), (140, 46), (158, 52)], (30, 70, 90, 200), 3)
    for x, y, s in ((10, 96, 12), (24, 108, 8), (170, 90, 11), (160, 104, 8), (30, 30, 9)): c.ell(x - s, y - s * .7, x + s, y + s * .7, (140, 144, 156, 255)); c.ell(x - s * .6, y - s * .6, x, y - s * .1, (190, 194, 206, 255))
    return c.out()
LM["eel_pool"] = save("eel_pool", eel_pool(), (96, 64)); LM["eel_pool"]["world_origin_px"] = [86 * T + 32 - 96, 40 * T + 32 - 64]; LM["eel_pool"]["note"] = "flat decal under characters, centred on tile (86,40); walkable, non-blocking"
def hollow():
    c = Canvas(320, 256, 2); c.ell(-30, 20, 350, 260, (150, 200, 255, 40)); c.ell(20, 60, 300, 250, (160, 140, 255, 45)); c.ell(40, 110, 280, 240, (110, 160, 110, 255)); c.ell(54, 118, 266, 232, (130, 186, 124, 255))
    for ang in np.linspace(0, 2 * math.pi, 9)[:-1]:
        x, y = 160 + 118 * math.cos(ang), 178 + 52 * math.sin(ang); c.ell(x - 18, y - 10, x + 18, y + 10, (126, 128, 146, 255)); c.ell(x - 12, y - 9, x + 2, y - 2, (176, 178, 196, 255))
    c.ell(120, 160, 200, 196, (190, 235, 255, 150)); c.ell(138, 168, 182, 188, (230, 250, 255, 200)); return c.out()
LM["glimmer_hollow"] = save("glimmer_hollow", hollow(), (160, 178)); LM["glimmer_hollow"]["world_origin_px"] = [48 * T + 32 - 160, 3 * T + 32 - 178]; LM["glimmer_hollow"]["note"] = "RESTRAINED: soft light, plain stones, no shrine, no religious imagery or symbols (D-ART-067); flat decal, crystals added as props"
NPC = {}
def person(name, skin, hair, top, bottom, extra, hat=None, tall=0):
    c = Canvas(96, 128, 3); cx = 48; hy = 36 - tall; shadow(c, cx, 118, 20, 5, 80)
    c.rr(cx - 12, 94 - tall, cx - 2, 118, 3, bottom + (255,)); c.rr(cx + 2, 94 - tall, cx + 12, 118, 3, bottom + (255,)); c.rr(cx - 13, 114, cx - 1, 121, 3, (70, 50, 40, 255)); c.rr(cx + 1, 114, cx + 13, 121, 3, (70, 50, 40, 255))
    c.rr(cx - 18, 58 - tall, cx + 18, 100 - tall, 8, top + (255,)); c.rr(cx - 18, 58 - tall, cx + 18, 68 - tall, 6, shade(top, 1.2)); c.rr(cx - 28, 62 - tall, cx - 16, 92 - tall, 5, shade(top, .9)); c.rr(cx + 16, 62 - tall, cx + 28, 92 - tall, 5, shade(top, .9))
    c.ell(cx - 31, 88 - tall, cx - 22, 97 - tall, skin + (255,)); c.ell(cx + 22, 88 - tall, cx + 31, 97 - tall, skin + (255,))
    c.ell(cx - 17, hy - 16, cx + 17, hy + 20, skin + (255,)); c.ell(cx - 19, hy - 22, cx + 19, hy + 2, hair + (255,)); c.ell(cx - 12, hy - 1, cx - 7, hy + 6, (40, 30, 30, 255)); c.ell(cx + 7, hy - 1, cx + 12, hy + 6, (40, 30, 30, 255)); c.line([(cx - 5, hy + 13), (cx + 5, hy + 13)], (150, 80, 70, 255), 1.4)
    if hat: hat(c, cx, hy)
    extra(c, cx, tall); return c.out()
def ex_none(c, cx, t): pass
def hat_scout(c, cx, hy): c.ell(cx - 22, hy - 20, cx + 22, hy - 4, (90, 140, 70, 255)); c.ell(cx - 14, hy - 32, cx + 14, hy - 8, (110, 164, 84, 255))
def ex_scout(c, cx, t): c.rr(cx + 8, 76 - t, cx + 30, 100 - t, 4, (140, 100, 60, 255)); c.line([(cx - 16, 62 - t), (cx + 22, 98 - t)], (110, 80, 46, 255), 3)
def hat_angler(c, cx, hy): c.ell(cx - 34, hy - 16, cx + 34, hy - 2, (232, 200, 110, 255)); c.ell(cx - 16, hy - 32, cx + 16, hy - 6, (244, 214, 128, 255)); c.rect(cx - 16, hy - 12, cx + 16, hy - 8, (200, 70, 60, 255))
def ex_angler(c, cx, t): c.line([(cx + 26, 94 - t), (cx + 40, 6)], (110, 80, 46, 255), 2.4); c.line([(cx + 40, 6), (cx + 42, 62)], (230, 230, 240, 200), .8); c.ell(cx + 39, 60, cx + 45, 66, (230, 80, 70, 255))
def hat_pros(c, cx, hy): c.ell(cx - 20, hy - 26, cx + 20, hy - 2, (250, 200, 60, 255)); c.rect(cx - 20, hy - 8, cx + 20, hy - 2, (210, 160, 40, 255)); c.ell(cx - 6, hy - 22, cx + 6, hy - 12, (255, 250, 200, 255))
def ex_pros(c, cx, t): c.rr(cx - 34, 62 - t, cx - 12, 98 - t, 5, (120, 88, 52, 255)); c.line([(cx + 26, 40), (cx + 30, 118)], (110, 80, 46, 255), 3); c.poly([(cx + 14, 38), (cx + 40, 34), (cx + 38, 44), (cx + 18, 46)], (170, 174, 190, 255))
def hat_warden(c, cx, hy): c.poly([(cx - 22, hy - 4), (cx - 18, hy - 26), (cx, hy - 34), (cx + 18, hy - 26), (cx + 22, hy - 4)], (110, 120, 150, 255)); c.rect(cx - 22, hy - 8, cx + 22, hy - 2, (80, 90, 120, 255))
def ex_warden(c, cx, t): c.poly([(cx - 22, 64 - t), (cx - 34, 114), (cx + 34, 114), (cx + 22, 64 - t)], (150, 70, 70, 120)); c.line([(cx + 28, 8), (cx + 30, 120)], (110, 80, 46, 255), 3.5); c.ell(cx + 22, 0, cx + 38, 16, (120, 200, 230, 255), (70, 90, 110, 255), 2); c.rr(cx - 16, 70 - t, cx + 16, 82 - t, 3, (190, 196, 214, 255))
NPCS = {"scout": person("scout", (236, 190, 150), (80, 50, 30), (96, 150, 76), (150, 130, 90), ex_scout, hat_scout), "angler": person("angler", (222, 170, 130), (70, 70, 80), (70, 130, 170), (110, 100, 80), ex_angler, hat_angler),
        "prospector": person("prospector", (200, 150, 110), (60, 40, 30), (190, 130, 70), (90, 80, 100), ex_pros, hat_pros), "warden": person("warden", (230, 180, 140), (200, 200, 210), (120, 130, 170), (80, 80, 110), ex_warden, hat_warden, 6),
        "player": person("player", (170, 170, 170), (60, 60, 60), (90, 130, 170), (150, 150, 150), ex_none)}
for k, im in NPCS.items(): NPC[k] = save(f"npc_{k}", im, (48, 122)); NPC[k]["note"] = "PH_ 96x128 single facing; feet at tile centre (anchor x 48, y 122 placed at tile centre); collision one tile; Warden drawn about 122 px tall, not scaled"
# ---------------- art layer JSON (what ENG reads) ----------------
placed = []; used = set(); blocked = set(zip(*np.where(np.isin(A, list("#T~CG")))))   # (y,x) cells that block per DES collision
protected = set()
for (x, y) in [(48, 51), (46, 50), (28, 51), (70, 45), (52, 30), (47, 26), (86, 40), (48, 3)]: protected.add((x, y))
for ch in "i": protected |= {(int(x), int(y)) for y, x in zip(*np.where(A == ch))}
for y in range(H):
    for x in range(W):
        if A[y, x] == "e": protected.add((x, y))
PLACEHOLDER_DECALS = {"prop_tuft", "prop_flowers_pink", "prop_flowers_white", "prop_flowers_blue", "prop_flowers_orange", "prop_mushroom_red", "prop_leaves", "prop_stump", "prop_log", "prop_pebbles"}
PLACEHOLDER_HUB = {"prop_bench", "prop_barrel", "prop_crate"}
def P(pid, wx, wy, layer="sort"):
    if PAINT:
        cx, cy = min(W - 1, max(0, int(wx) // T)), min(H - 1, max(0, int(wy) // T))
        if (pid in PLACEHOLDER_DECALS and GC[cy, cx] in PAINTED_CLS) or (pid in PLACEHOLDER_HUB and GC[cy, cx] in PAINTED_CLS): return     # the painted ground already carries tufts, flowers and pebbles; placeholder hub furniture waits for painted versions
        if pid in ("prop_tree_a", "prop_tree_b", "prop_tree_c") and shash(int(wx), int(wy)) % 8 == 0: pid = "prop_tree_hero"
    placed.append({"id": pid, "x": int(wx), "y": int(wy), "layer": layer})
r = np.random.default_rng(77)
# 1. blocking trees/boulders on the DES T clusters: one tree per 2x2 block plus fillers (visual only; collision stays DES's map)
lab, n = nd.label(A == "T")
for i in range(1, n + 1):
    ys, xs = np.where(lab == i); h_ = hab(int(xs[0]), int(ys[0])); cells = set(zip(xs.tolist(), ys.tolist())); done = set()
    for (x, y) in sorted(cells, key=lambda c: (c[1], c[0])):
        if (x, y) in done: continue
        blk = [(x + dx, y + dy) for dx in (0, 1) for dy in (0, 1) if (x + dx, y + dy) in cells]; done |= set(blk)
        jx, jy = r.integers(-6, 7), r.integers(-4, 5); cx = (sum(b[0] for b in blk) / len(blk) + .5) * T + jx; cy = (max(b[1] for b in blk) + 1) * T - 6 + jy
        if h_ == "river" and r.random() < .35: P(["prop_rock_b", "prop_rock_a"][r.integers(0, 2)], cx, cy - 8)
        elif h_ == "river": P("prop_tree_willow" if r.random() < .7 else "prop_tree_a", cx, cy)
        else: P(f"prop_tree_{'abc'[r.integers(0, 3)]}", cx, cy)
        if len(blk) >= 3 and r.random() < .5: P("prop_bush_berry" if r.random() < .4 else "prop_bush_a", cx + r.choice([-44, 44]), cy + 2)
# 2. rock-mass dressing near the play area: boulders and cave crystals/stalagmites on blocked rock cells
mask = GC != "rock"; near = nd.binary_dilation(mask, iterations=2)
for y in range(H):
    for x in range(W):
        if GC[y, x] != "rock" or not near[y, x]: continue
        h_ = hab(x, y)
        if r.random() < (.30 if h_ == "cave" else .16):
            wx, wy = x * T + r.integers(16, 48), (y + 1) * T - r.integers(2, 18)
            if h_ == "cave": P(r.choice(["prop_stalagmite_a", "prop_stalagmite_b", "prop_stalagmite_c", "prop_crystal_blue", "prop_crystal_violet", "prop_crystal_teal"]), wx, wy)
            else: P(r.choice(["prop_rock_a", "prop_rock_b", "prop_rock_small"]), wx, wy)
# 3. flat decals on walkable ground (never on roads, protected tiles, bridge, NPC/POI/entrance cells)
def walkable(x, y): return (y, x) not in blocked and GC[y, x] not in ("road", "bridge", "water", "rock") and (x, y) not in protected
for y in range(H):
    for x in range(W):
        cls = GC[y, x]; wx, wy = x * T, y * T
        if cls == "water":
            if r.random() < .05: P("prop_lily", wx + 32 + r.integers(-10, 10), wy + 36, "decal")
            continue
        if not walkable(x, y): continue
        h_ = hab(x, y); jx, jy = r.integers(14, 50), r.integers(30, 60)
        if cls == "forest":
            u = r.random()
            if u < .22: P("prop_tuft", wx + jx, wy + jy, "decal")
            elif u < .30: P(f"prop_flowers_{r.choice(['pink', 'white', 'blue', 'orange'])}", wx + jx, wy + jy, "decal")
            elif u < .33: P("prop_mushroom_red", wx + jx, wy + jy, "decal")
            elif u < .355: P("prop_leaves", wx + jx, wy + jy, "decal")
            elif u < .365: P("prop_stump", wx + jx, wy + jy, "sort")
            elif u < .372: P("prop_log", wx + jx, wy + jy, "sort")
        elif cls == "riverground":
            u = r.random(); near_w = any(0 <= x + dx < W and 0 <= y + dy < H and GC[y + dy, x + dx] == "water" for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if near_w and u < .5: P("prop_reeds_a" if r.random() < .5 else "prop_reeds_b", wx + jx, wy + 62, "sort")
            elif u < .18: P("prop_tuft", wx + jx, wy + jy, "decal")
            elif u < .24: P(f"prop_flowers_{r.choice(['pink', 'white', 'blue'])}", wx + jx, wy + jy, "decal")
            elif u < .30: P("prop_pebbles", wx + jx, wy + jy, "decal")
            elif u < .315: P("prop_puddle", wx + jx, wy + jy, "decal")
        elif cls == "cave":
            u = r.random()
            if u < .07: P("prop_pebbles", wx + jx, wy + jy, "decal")
            elif u < .095: P("prop_mushroom_glow", wx + jx, wy + jy, "decal")
            elif u < .105: P(r.choice(["prop_crystal_blue", "prop_crystal_violet", "prop_crystal_teal"]), wx + jx, wy + jy, "sort") if not (inr(x, y, (45, 0, 6, 25))) else None
        elif cls == "hub":
            u = r.random()
            if u < .035: P("prop_tuft", wx + jx, wy + jy, "decal")
            elif u < .05: P("prop_pebbles", wx + jx, wy + jy, "decal")
# 4. plaza and road dressing (visual only; kept off the road lanes, the spawn, the entrance and row 50)
for (x, y, pid) in () if V2 else ((43, 50, "prop_lantern_post"), (48, 50, "prop_lantern_post"), (42, 47, "prop_planter"), (49, 47, "prop_planter"), (41, 52, "prop_bench"), (55, 52, "prop_bench"), (54, 48, "prop_crate"), (55, 48, "prop_barrel"), (41, 56, "prop_planter"), (54, 56, "prop_planter")):
    P(pid, x * T + 32, y * T + 56)
for y, x in zip(*np.where(A == "i")): P("prop_signpost", int(x) * T + 32, int(y) * T + 58)
# 5. landmarks and characters
def place_lm(k, layer="sort"): L = LM[k]; return {"id": k, "file": L["file"], "x": L["world_origin_px"][0], "y": L["world_origin_px"][1], "w": L["w"], "h": L["h"], "layer": layer, "sort_y": L["world_origin_px"][1] + L["anchor"][1] if k != "eel_pool" and k != "glimmer_hollow" else None}
landmarks = [place_lm("tamer_center"), place_lm("cave_gate_closed"), place_lm("cave_gate_open"), place_lm("footbridge"), place_lm("eel_pool", "decal"), place_lm("glimmer_hollow", "decal")]
landmarks[1]["state"] = "closed until flag_ph_warden_defeated"; landmarks[2]["state"] = "open (swap in when the flag is set)"
for L in landmarks:
    if L["id"] == "tamer_center": L["sort_y"] = 50 * T
    if L["id"] == "footbridge": L["sort_y"] = 57 * T if V2 else 46 * T + 64
    if L["id"].startswith("cave_gate"): L["sort_y"] = 25 * T
npcs = [{"id": "npc_scout", "file": NPC["scout"]["file"], "tile": [28, 51]}, {"id": "npc_angler", "file": NPC["angler"]["file"], "tile": [68, 55] if V2 else [70, 45]}, {"id": "npc_prospector", "file": NPC["prospector"]["file"], "tile": [52, 30]}, {"id": "npc_warden", "file": NPC["warden"]["file"], "tile": [47, 26]}, {"id": "player_placeholder", "file": NPC["player"]["file"], "tile": [48, 51]}]
ambient = [{"id": "fireflies_forest", "rect_tiles": list(FOREST), "texture": "client/assets/vfx/textures/vfx_speck.png", "tint": "#F8F0A0", "density_per_tile": .03, "note": "visual only"},
           {"id": "leaves_forest", "rect_tiles": list(FOREST), "texture": "client/assets/vfx/textures/vfx_leaf.png", "tint": "#8CC85A", "density_per_tile": .01},
           {"id": "sparkle_water", "rect_tiles": list(RIVER), "texture": "client/assets/vfx/textures/vfx_spark.png", "tint": "#FFFFFF", "density_per_tile": .02},
           {"id": "motes_cave", "rect_tiles": list(CAVE), "texture": "client/assets/vfx/textures/vfx_glow.png", "tint": "#A0C8FF", "density_per_tile": .02},
           {"id": "dust_hub", "rect_tiles": [40, 46, 16, 13], "texture": "client/assets/vfx/textures/vfx_dust.png", "tint": "#F0E0B0", "density_per_tile": .004}]
if DEMO:                                                                   # foundation planting at the building base and a few rock-and-bush clusters at the plaza edge (visual only)
    for pid, wx, wy in (("prop_bush_a", 2764, 3206), ("prop_bush_berry", 2856, 3208), ("prop_bush_berry", 3092, 3206), ("prop_bush_a", 3150, 3204), ("prop_planter", 2905, 3212), ("prop_planter", 3050, 3212)): P(pid, wx, wy)
    for cx_, cy_ in ((41, 47), (42, 53), (54, 46), (55, 52), (51, 54), (44, 44)):
        P("prop_rock_a", cx_ * T + 24, cy_ * T + 52); P("prop_bush_berry" if (cx_ + cy_) % 2 else "prop_bush_a", cx_ * T + 58, cy_ * T + 58); P("prop_rock_small", cx_ * T + 8, cy_ * T + 60)
layer = {"status": "PLACEHOLDER (PH_), procedural, 0 credits; replace images, keep ids, sizes, anchors", "source_map": "documentation/design/world/tilemap/region_ph_01_tilemap_" + ("v2" if V2 else "v1") + ".txt", "tile_px": T, "size_tiles": [W, H],
         "collision_note": "Collision stays DES's tile map letters (# T ~ C G blocked). Props only dress those cells; flat decals and non-T props never change collision.",
         "layers_draw_order": ["ground", "overlays", "decals", "sorted (props, NPCs, landmarks, y-sort by anchor y)"],
         "ground_atlas": {"file": "world_ph__terrain_atlas.png", "columns": 8, "tile_px": T, "cell_pitch_px": PITCH, "margin_px": PAD, "tile_origin": "col*pitch+margin, row*pitch+margin", "tiles": gtiles, "water_animation": "water_0..3 are one seamless loop; step the variant index to animate (about 4-6 fps)"},
         "overlay_atlas": {"file": "world_ph__overlay_atlas.png", "columns": ncol, "tile_px": T, "cell_pitch_px": PITCH, "margin_px": PAD, "index_to_cell": "col = i % columns, row = i // columns", "count": len(ov_imgs), "meaning": "cell draws overlays in list order on top of its ground tile (higher-priority neighbour classes feather into it)"},
         "props_atlas": {"file": "world_ph__props_atlas.png", "frames": frames},
         "conventions": {"ground": "[row y][col x] atlas tile index", "overlays": "key \"x,y\" = col,row; value = overlay indices drawn in order (max 3)", "props": "x,y = world px of the prop ANCHOR (the y-sort point); frame anchor is in props_atlas.frames; layer sort = y-sorted with characters, decal = flat under characters; sort by y", "landmarks": "x,y = world px of the image top-left; sort_y = world y to sort at (null = flat decal)", "characters": "tile = cell; feet anchor (48,122) is placed at the tile centre", "camera": "snap the camera to integer pixels; no mipmaps needed at scale 1.0"}, "ground": cell_ground.tolist(), "overlays": {f"{x},{y}": v for (x, y), v in cell_over.items()},
         "ground_class_names": CLASSES, "ground_class_per_cell": ["".join(str(CLASSES.index(GC[y, x])) for x in range(W)) for y in range(H)],
         "props": placed, "landmarks": landmarks, "characters": npcs, "ambient_zones": ambient}
json.dump(layer, open(PREV + "/world_ph__art_layer_" + ("v2" if V2 else "v1") + ".json", "w"), separators=(",", ":"))
st = {"ground_atlas_px": ga.size, "overlay_atlas_px": oa.size, "overlay_tiles": len(ov_imgs), "props_atlas_px": pa.size, "props_defined": len(PROPS), "props_placed": len(placed)}
print(st)
# ---------------- reference renderer: ONLY from the exported files ----------------
def render(x0, y0, cw, ch, scale=1.0, path=None):
    L = json.load(open(PREV + "/world_ph__art_layer_" + ("v2" if V2 else "v1") + ".json")); GA = Image.open(OUT + "/" + L["ground_atlas"]["file"]).convert("RGBA"); OA = Image.open(OUT + "/world_ph__overlay_atlas.png").convert("RGBA"); PA = Image.open(OUT + "/world_ph__props_atlas.png").convert("RGBA")
    cv = Image.new("RGBA", (cw * T, ch * T), (30, 30, 36, 255))
    for y in range(ch):
        for x in range(cw):
            gx, gy = x0 + x, y0 + y
            if not (0 <= gx < W and 0 <= gy < H): continue
            n = L["ground"][gy][gx]; cv.paste(GA.crop(((n % 8) * PITCH + PAD, (n // 8) * PITCH + PAD, (n % 8) * PITCH + PAD + T, (n // 8) * PITCH + PAD + T)), (x * T, y * T))
            for o in L["overlays"].get(f"{gx},{gy}", []): cv.alpha_composite(OA.crop(((o % ncol) * PITCH + PAD, (o // ncol) * PITCH + PAD, (o % ncol) * PITCH + PAD + T, (o // ncol) * PITCH + PAD + T)), (x * T, y * T))
    items = []; ox, oy = x0 * T, y0 * T
    for p in L["props"]:
        f = L["props_atlas"]["frames"][p["id"]]; im = PA.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])); px, py = p["x"] - f["anchor"][0] - ox, p["y"] - f["anchor"][1] - oy
        if -300 < px < cw * T + 300 and -300 < py < ch * T + 300: items.append((p["y"] if p["layer"] == "sort" else -1e9 + p["y"], im, px, py))
    for lm in L["landmarks"]:
        if lm["id"] == "cave_gate_open": continue
        im = Image.open(OUT + "/" + lm["file"]).convert("RGBA"); items.append((-1e9 + lm["y"] if lm["layer"] == "decal" else lm["sort_y"], im, lm["x"] - ox, lm["y"] - oy))
    for c_ in L["characters"]:
        im = Image.open(OUT + "/" + c_["file"]).convert("RGBA"); wx, wy = c_["tile"][0] * T + 32, c_["tile"][1] * T + 32; items.append((wy, im, wx - 48 - ox, wy - 122 - oy))
    for _, im, px, py in sorted(items, key=lambda t: t[0]): cv.alpha_composite(im, (int(px), int(py))) if -im.width < px < cv.width and -im.height < py < cv.height else None
    out = cv.convert("RGB")
    if scale != 1: out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    out.save(path, optimize=True)
render(30, 40, 26, 15, 1, PREV + "/crop_hub_forest_edge_v1.png")
render(56, 38, 32, 18, 1, PREV + "/crop_river_bridge_v1.png")
render(33, 0, 30, 28, 1, PREV + "/crop_cave_gate_v1.png")
render(0, 0, 96, 64, .25, PREV + "/overview_region_v1.png")
