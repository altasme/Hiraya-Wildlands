#!/usr/bin/env python3
"""Stage A cut-and-grade (ART, 0 credits). Reads the generated sources in documentation/art/source/stage_a/ (ledger.json maps job -> raw file),
keys the magenta background, cuts sprites from the kit sheets, makes the ground families seamless and grades them into the proposed luma bands.
Writes documentation/art/source/stage_a/cut/ (small, transparent PNGs + seamless 512 families) and stage_a_metrics.json. Deterministic."""
import os, json, glob
import numpy as np, scipy.ndimage as nd
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = ROOT + "/documentation/art/source/stage_a"; CUT = SRC + "/cut"; os.makedirs(CUT, exist_ok=True)
M = np.array([255., 0., 255.])
def luma(a): return float((0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).mean() / 255 * 100)
def raw(key): return glob.glob(f"{SRC}/raw_{key}_*.png")[0]
# ---------- ground: seamless 512 family, graded ----------
def seamless_p(a, c, bw):
    """a: HxWx3 float. cross-fade the image with its half-offset copy so the borders come from the offset copy (continuous across the wrap)."""
    n = a.shape[0]; r = np.roll(np.roll(a, n // 2, 0), n // 2, 1)
    t = np.abs(np.arange(n) - (n - 1) / 2) / ((n - 1) / 2)            # 1 at borders, 0 at centre
    wx = np.clip((c - t) / bw, 0, 1); wx = wx * wx * (3 - 2 * wx)       # 1 in the middle, 0 near the borders, smooth band
    w = wx[None, :] * wx[:, None]
    return w[..., None] * a + (1 - w[..., None]) * r
def seamless(a):
    """search the band parameters for the lowest seam ratio"""
    best = None
    for c in (0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.05):
        for bw in (0.2, 0.3, 0.4, 0.55, 0.75, 0.95):
            s = seamless_p(a, c, bw); q = seam_ratio(s)
            if best is None or q < best[0]: best = (q, s, (c, bw))
    return best[1]
def seam_ratio(a):
    g = a.mean(2); hi = np.abs(g[:, 0] - g[:, -1]).mean(); hint = np.abs(np.diff(g, axis=1)).mean(); vi = np.abs(g[0] - g[-1]).mean(); vint = np.abs(np.diff(g, axis=0)).mean()
    return round(float(max(hi / hint, vi / vint)), 3)
def grade(a, target, sat=1.0):
    l = luma(a); gain = target / l; a = a * gain
    if sat != 1.0: g = a.mean(2, keepdims=True); a = g + (a - g) * sat
    return np.clip(a, 0, 255)
metrics = {}
FAM = {"hub": ("G1_HUB", 68.0, 1.3), "road": ("G2_ROAD", 64.0, 1.0), "forest": ("G3_FOREST", 55.0, 1.0)}   # luma bands, guide 4.3 (PROPOSED): path 62-72 (hub <= 70), open ground 52-58
for cls, (key, tgt, sat_) in FAM.items():
    im = Image.open(raw(key)).convert("RGB").resize((512, 512), Image.LANCZOS); a = np.asarray(im, float)
    before = {"luma": round(luma(a), 1), "seam_ratio_raw": seam_ratio(a)}
    s = seamless(a)
    if cls == "hub": h = s.shape[0] // 2; q = np.asarray(Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).resize((h, h), Image.LANCZOS), float); s = np.tile(q, (2, 2, 1))   # stones were ~1.8 tiles wide: half scale, repeated 2 x 2 (still seamless)
    s = grade(s, tgt, sat_)
    Image.fromarray(s.astype(np.uint8), "RGB").save(f"{CUT}/ground_{cls}_512.png", optimize=True)
    metrics[f"ground_{cls}"] = {**before, "luma_after": round(luma(s), 1), "target_luma": tgt, "seam_ratio_after": seam_ratio(s), "period_px": 256 if cls == "hub" else 512}
# ---------- sprites: key, cut ----------
def key_sprite(path):
    a = np.asarray(Image.open(path).convert("RGB"), float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; mn = np.minimum(r, b)
    d = np.sqrt(((a - M) ** 2).sum(2))
    cand = (d < 110) | ((g < 0.45 * mn) & (mn > 50) & (np.abs(r - b) < 0.35 * np.maximum(r, b)))   # magenta and its dark shadow tints
    bg = cand.copy()
    lab, n = nd.label(~bg); big = np.bincount(lab.ravel()); keep = np.where(big > 400)[0]; keep = keep[keep != 0]; fg = np.isin(lab, keep)   # drop stray specks
    band = nd.binary_dilation(~fg, iterations=12) & fg                                                    # outer 9 px of each object: magenta-tinted shadow fringe
    tint = (a[..., 0] - a[..., 1] > 20) & (a[..., 2] - a[..., 1] > 20) & (a[..., 1] < 0.75 * mn)
    fg = fg & ~(band & tint)
    fg = nd.binary_opening(fg, iterations=1)                                  # drop 1 px magenta fringe specks
    fgs = nd.gaussian_filter(nd.binary_erosion(fg, iterations=1).astype(float), 0.8)   # 1 px erosion, soft edge
    alpha = np.clip(fgs * 1.25 - 0.1, 0, 1)
    edge = nd.binary_dilation(~nd.binary_erosion(fg, iterations=3), iterations=1) & fg    # near-edge band for despill
    spill = np.clip((np.minimum(r, b) - g - 25) / 120, 0, 1) * edge
    g2 = a[..., 1:2] + 0 * a[..., :1]
    out = a.copy(); target = np.stack([np.minimum(r, g + 30), g, np.minimum(b, g + 30)], 2)
    out = out * (1 - spill[..., None]) + target * spill[..., None]
    return np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
def components(rgba, min_area=2500, grow=6):
    m = rgba[..., 3] > 40; lab, n = nd.label(nd.binary_dilation(m, iterations=grow)); res = []
    for i in range(1, n + 1):
        mm = (lab == i) & m
        if mm.sum() < min_area: continue
        ys, xs = np.where(mm); res.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, mm.sum()))
    return res
def cut(rgba, box, pad=2):
    x0, y0, x1, y1 = box[:4]; sub = rgba[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad].copy(); return Image.fromarray(sub, "RGBA")
ITEMS = {"G9_TREES": ["tree_round", "tree_slender", "tree_blossom", "tree_hero"],
         "G10_ROCKS_BUSHES": ["rock_large", "rock_medium", "rock_pebbles", "bush_plain", "bush_berry"],
         "G11_HUB_PROPS": ["lantern_post", "planter", "signpost"]}
for key, names in ITEMS.items():
    rgba = key_sprite(raw(key)); comps = components(rgba)
    if key == "G10_ROCKS_BUSHES":                                               # two rows: sort by row then x
        comps = sorted(comps, key=lambda c: (0 if (c[1] + c[3]) / 2 < 760 else 1, c[0]))
    else: comps = sorted(comps, key=lambda c: c[0])
    assert len(comps) == len(names), (key, len(comps), [c[:4] for c in comps])
    for nm, c in zip(names, comps):
        im = cut(rgba, c); im.save(f"{CUT}/sprite_{nm}.png", optimize=True); metrics[f"sprite_{nm}"] = {"size": im.size}
for key, nm in (("G6_TC_A", "tamer_center_plain"), ("G7_TC_A_WARM", "tamer_center_warm")):
    rgba = key_sprite(raw(key)); comps = components(rgba, min_area=20000, grow=4); assert len(comps) == 1, (key, comps)
    im = cut(rgba, comps[0]); im.save(f"{CUT}/landmark_{nm}.png", optimize=True); metrics[f"landmark_{nm}"] = {"size": im.size}
json.dump(metrics, open(SRC + "/stage_a_metrics.json", "w"), indent=1); print(json.dumps(metrics, indent=1))
