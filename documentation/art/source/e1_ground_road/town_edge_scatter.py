"""ART zero-credit baked EDGE + SCATTER overlay for the Tamer Center town region (H-ART-0187). Offline, deterministic (seed 20261224).
Reads the canonical v2 test map (client/data/town_test_map.json, ENG file, read only), uses ENG's paved() rule (letters '.=eSsB' plus APRON, never 'C'),
draws the existing 46 approved decals (no new art) at the section D parameters of town/INTEGRATED_REVIEW_WALK_AND_TOWN_2026_12_23.md.
Output: client/assets/world/town/town_ground__edge_scatter_west.png (tiles x26..47) and _east.png (x48..69), each 1408x1792 (validator limit 2048 per side), 64 px per tile over REGION (26,34,44,28) = 2816x1792 together, plus a placement CSV in documentation/art/town/data/."""
import os, json, random, csv
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
REGION = (26, 34, 44, 28); T = 64; APRON = (37, 48, 17, 8); PAVED = ".=eSsB"
rows = json.load(open(ROOT + "/client/data/town_test_map.json"))["rows"]
def letter(x, y): return "#" if y < 0 or y >= len(rows) or x < 0 or x >= len(rows[y]) else rows[y][x]
def paved(x, y):
    if letter(x, y) == "C": return False
    return letter(x, y) in PAVED or (APRON[0] <= x < APRON[0] + APRON[2] and APRON[1] <= y < APRON[1] + APRON[3])
D = ROOT + "/client/assets/world/town/decals/"; N = {"flower": 5, "clover": 4, "tuft": 8, "kerbtuft": 6}
tex = {c: [Image.open(D + f"town_decal__{c}_{i:02d}.png").convert("RGBA") for i in range(n)] for c, n in N.items()}
rng = random.Random(20261224); placed = []
def put(cls, cx, cy, w, flip):
    im = rng.choice(tex[cls]); s = w * T / im.width; im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    placed.append((cy, cls, im, cx, cy, w))
x0, y0, rw, rh = REGION
for ty in range(y0, y0 + rh):
    for tx in range(x0, x0 + rw):
        if paved(tx, ty) or letter(tx, ty) == "C": continue
        n4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]; dg = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        e4 = [d for d in n4 if paved(tx + d[0], ty + d[1])]; ed = [d for d in dg if paved(tx + d[0], ty + d[1])]
        ring2 = any(paved(tx + dx, ty + dy) for dx in range(-2, 3) for dy in range(-2, 3)) and not (e4 or ed)
        near3 = any(paved(tx + dx, ty + dy) for dx in range(-3, 4) for dy in range(-3, 4))
        if e4 or ed:
            if rng.random() < (0.70 if e4 else 0.30):
                d = rng.choice(e4 or ed); off = rng.uniform(0.15, 0.45)           # pull toward the paving
                cx = tx + 0.5 + d[0] * (0.5 - 0.5 + off) + rng.uniform(-0.25, 0.25) * (1 if d[0] == 0 else 0)
                cy = ty + 0.5 + d[1] * off + rng.uniform(-0.25, 0.25) * (1 if d[1] == 0 else 0)
                put("kerbtuft", cx, cy, rng.uniform(0.45, 0.65), rng.random() < 0.5)
        elif ring2:
            if rng.random() < 0.18: put("tuft", tx + rng.uniform(0.2, 0.8), ty + rng.uniform(0.2, 0.8), 0.30, rng.random() < 0.5)
        elif not near3:
            r = rng.random(); cls = "flower" if r < 0.04 else "clover" if r < 0.08 else "tuft" if r < 0.22 else ""
            if cls:
                w = {"flower": 0.42, "clover": 0.40, "tuft": 0.30}[cls]; cx = tx + rng.uniform(0.15, 0.85); cy = ty + rng.uniform(0.15, 0.85)
                put(cls, cx, cy, w, rng.random() < 0.5)
                if cls != "tuft" and rng.random() < 0.40:
                    for _ in range(rng.randint(2, 3)): put(cls, cx + rng.uniform(-0.6, 0.6), cy + rng.uniform(-0.6, 0.6), w * rng.uniform(0.8, 1.0), rng.random() < 0.5)
sheet = Image.new("RGBA", (rw * T, rh * T), (0, 0, 0, 0))
for cy, cls, im, cx, cy2, w in sorted(placed, key=lambda p: p[0]):
    px = round((cx - x0) * T - im.width / 2); py = round((cy2 - y0) * T - im.height / 2); sheet.alpha_composite(im, (px, py)) if (0 <= px and 0 <= py and px + im.width <= sheet.width and py + im.height <= sheet.height) else None
half = sheet.width // 2; outs = []
for nm, box in (("west", (0, 0, half, sheet.height)), ("east", (half, 0, sheet.width, sheet.height))):
    o_ = ROOT + f"/client/assets/world/town/town_ground__edge_scatter_{nm}.png"; sheet.crop(box).save(o_, optimize=True); outs.append(o_)
out = outs[0]
os.makedirs(ROOT + "/documentation/art/town/data", exist_ok=True)
with open(ROOT + "/documentation/art/town/data/edge_scatter_placements_v1.csv", "w", newline="") as f:
    w_ = csv.writer(f); w_.writerow(["class", "tile_x", "tile_y", "width_tiles"])
    for cy, cls, im, cx, cy2, w in sorted(placed, key=lambda p: p[0]): w_.writerow([cls, round(cx, 3), round(cy2, 3), round(w, 3)])
cnt = {}
for p in placed: cnt[p[1]] = cnt.get(p[1], 0) + 1
print(cnt, sheet.size, os.path.getsize(out))
