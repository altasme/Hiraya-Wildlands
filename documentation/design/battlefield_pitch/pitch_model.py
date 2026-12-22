#!/usr/bin/env python3
"""DES layout model for R-ENG-015 (Option 1, wider pitch). Reads the approved battler PNGs, places them the way
client/src/battle/battle_screen.gd does (read only), and checks every Front/Mid/Back combination of the eight approved Beasts.
Presentation geometry only: no rule, size class or formation behaviour is modelled or changed.
Run: python3 -I pitch_model.py --assets <repo>/client/assets/beasts [--json out.json]
Stage sizes in canvas px are derived from ENG's measured review logs (documentation/review/art_review/review_*.log)."""
import argparse, itertools, json, sys
import numpy as np
from PIL import Image

ROW_SCALE = {"front": 0.8, "mid": 0.64, "back": 0.52}
ROWS = ["back", "mid", "front"]            # draw order, farthest first
SPECIES = [f"beast_ph_{i:02d}" for i in range(1, 9)]
# canvas stage, usable height h', label line height L (ENG's measured values)
STAGES = {"1920x1080": dict(w=1920.0, h=776.0, L=20.0), "1640x720": dict(w=2460.0, h=742.0, L=26.0)}
FLIER_GX, FLIER_HOVER = 0.60, 60.0          # ART battler_anchor_spec §3 (Glimmerbat): ground x, hover px at 1080p
HALF = 0.5                                   # raster at half resolution for speed

def load(assets):
    d = {}
    for sp in SPECIES:
        a = np.array(Image.open(f"{assets}/{sp}/{sp}__battler.png").convert("RGBA"))[:, :, 3] > 8
        H, W = a.shape
        rows = np.where(a.any(1))[0]; top, bot = rows[0], rows[-1]
        low = rows[rows >= bot - max(1, int(0.03 * (bot - top)))]
        gx = float(np.mean([np.where(a[r])[0].mean() for r in low])) / W
        if sp == "beast_ph_07": gx = FLIER_GX
        d[sp] = dict(a=a, W=W, H=H, gx=gx)
    return d

def scaled(d, sp, s):
    im = Image.fromarray((d[sp]["a"] * 255).astype("uint8"))
    w = max(1, round(d[sp]["W"] * s * HALF)); h = max(1, round(d[sp]["H"] * s * HALF))
    return np.array(im.resize((w, h), Image.BILINEAR)) > 100

def evaluate(d, lay, st, anchor="ground", k=1.0, label_w=None, verbose=False):
    """lay: {'col':{row:share}, 'ground':{row:share}}. Returns violations over all 512 triples."""
    w, h, L = st["w"], st["h"], st["L"]
    col, ground = lay["col"], lay["ground"]
    gap = min(col["mid"] - col["front"], col["back"] - col["mid"]) * w
    slot_w = label_w if label_w else min(380.0, gap - 8.0)
    below = 28 + 2 * L                        # image bottom to slot bottom (holder gap, label, bar, info)
    cache = {}
    worst = {"zone": 0.0, "mark_other": 0.0, "mark_self": 0.0, "hidden": 0.0, "clip": 0.0, "cross": 0.0}
    bad = {"zone": set(), "mark_other": set(), "mark_self": set(), "hidden": set(), "clip": set(), "cross": set()}
    for combo in itertools.product(SPECIES, repeat=3):       # (back, mid, front), duplicates allowed
        placed = []
        for sp, row in zip(combo, ROWS):
            s = ROW_SCALE[row] * k
            key = (sp, s)
            if key not in cache: cache[key] = scaled(d, sp, s)
            m = cache[key]
            u = col[row] * w                          # distance of the foot anchor from the centre line, outward
            gx = d[sp]["gx"] if anchor == "ground" else 0.5
            G = ground[row] * h
            yb = G - below - (FLIER_HOVER * s if sp == "beast_ph_07" else 0.0)
            # player side, outward = left: image left edge = centre - u - gx*W*s (canvas, centre line at x = 0)
            x0 = -u - gx * d[sp]["W"] * s
            y0 = yb - d[sp]["H"] * s
            placed.append(dict(sp=sp, row=row, m=m, x0=x0, y0=y0, u=u, G=G, yb=yb, s=s))
        for i, p in enumerate(placed):
            mh, mw = p["m"].shape
            # protected zones of Beast i (canvas px): label stack + first badge row; mark above the art area
            zx0, zx1 = -p["u"] - slot_w / 2, -p["u"] + slot_w / 2
            zy0, zy1 = p["yb"] + 6, p["G"] + 32
            my1 = p["G"] - (3 * L + 26 + 480 * ROW_SCALE[p["row"]] * k) + L + 4   # mark band (art area sized for Class L 480)
            my0 = my1 - (L + 4)
            for j, q in enumerate(placed):
                if j == i: continue
                # q nearer than p draws over p: its sprite pixels inside p's zones
                if ROWS.index(q["row"]) > ROWS.index(p["row"]):
                    c = cover(q, zx0, zx1, zy0, zy1)
                    if c > worst["zone"]: worst["zone"] = c
                    if c > 0.01: bad["zone"].add((combo, p["row"], q["row"]))
                    c2 = cover(q, -p["u"] - 45, -p["u"] + 45, my0, my1)
                    if c2 > worst["mark_other"]: worst["mark_other"] = c2
                    if c2 > 0.01: bad["mark_other"].add((combo, p["row"], q["row"]))
                    # hidden share of p's silhouette by q (A3.1, 25 %)
                    h_ = hidden(p, q)
                    if h_ > worst["hidden"]: worst["hidden"] = h_
                    if h_ > 0.25: bad["hidden"].add((combo, p["row"], q["row"]))
            c3 = cover(p, -p["u"] - 45, -p["u"] + 45, my0, my1)
            if c3 > worst["mark_self"]: worst["mark_self"] = c3
            if c3 > 0.01: bad["mark_self"].add((combo, p["row"], "self"))
            cl = max(0.0, (-w / 2) - p["x0"])                                   # px of the image's opaque left cut by the screen edge
            ys, xs = np.nonzero(p["m"])
            left = p["x0"] + xs.min() / HALF
            clip = max(0.0, -w / 2 - left)
            right = p["x0"] + xs.max() / HALF
            cross = max(0.0, right - (-8.0))                                   # opaque pixels past the centre line (gap of 8 px kept)
            if clip > worst["clip"]: worst["clip"] = clip
            if cross > worst["cross"]: worst["cross"] = cross
            if clip > 0: bad["clip"].add((combo, p["row"]))
            if cross > 0: bad["cross"].add((combo, p["row"]))
    return worst, {k_: len(v) for k_, v in bad.items()}, slot_w

def cover(q, x0, x1, y0, y1):
    """share of the rectangle (canvas px) filled by q's opaque pixels"""
    qx0, qy0 = q["x0"], q["y0"]
    a, b = int(round((x0 - qx0) * HALF)), int(round((x1 - qx0) * HALF))
    c, e = int(round((y0 - qy0) * HALF)), int(round((y1 - qy0) * HALF))
    m = q["m"]; mh, mw = m.shape
    if b <= 0 or e <= 0 or a >= mw or c >= mh: return 0.0
    sub = m[max(c, 0):min(e, mh), max(a, 0):min(b, mw)]
    area = max(1, (b - a) * (e - c))
    return float(sub.sum()) / area

def hidden(p, q):
    """share of p's opaque pixels covered by q's opaque pixels"""
    pm, qm = p["m"], q["m"]
    ox0 = int(round((q["x0"] - p["x0"]) * HALF)); oy0 = int(round((q["y0"] - p["y0"]) * HALF))
    ph, pw = pm.shape; qh, qw = qm.shape
    x0, x1 = max(0, ox0), min(pw, ox0 + qw); y0, y1 = max(0, oy0), min(ph, oy0 + qh)
    if x1 <= x0 or y1 <= y0: return 0.0
    both = (pm[y0:y1, x0:x1] & qm[y0 - oy0:y1 - oy0, x0 - ox0:x1 - ox0]).sum()
    return float(both) / max(1, pm.sum())

CURRENT = {"col": {"front": 0.15, "mid": 0.27, "back": 0.38}, "ground": {"front": 0.97, "mid": 0.86, "back": 0.76}}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); ap.add_argument("--json")
    ap.add_argument("--layout"); a = ap.parse_args()
    d = load(a.assets)
    lay = json.loads(a.layout) if a.layout else CURRENT
    res = {}
    for name, st in STAGES.items():
        for anchor in ("centre", "ground"):
            wst, nbad, sw = evaluate(d, lay, st, anchor)
            res[f"{name}/{anchor}"] = dict(worst=wst, bad_cases=nbad, slot_w=sw)
            print(name, anchor, "slot_w", round(sw), "worst", {k: round(v, 3) for k, v in wst.items()}, "cases", nbad)
    if a.json: json.dump(res, open(a.json, "w"), indent=1)
