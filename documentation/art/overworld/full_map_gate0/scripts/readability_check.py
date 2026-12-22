#!/usr/bin/env python3
"""Gate 0 task 3: automated readability checker for a painted master (128 px/tile). Compares what is PAINTED against what the DES map says. Technical aid only: final judgement is the director's, in game.
usage: readability_check.py MASTER.png OUT_PREFIX [--ppt 128]
Checks (thresholds PROPOSED, tunable in THRESH):
 C1 luma band per material class (style guide v2 section 4.3 bands, PROPOSED): path 62-72, open ground 52-58, shallow water 42-48, deep water 18-28, blocked-ground (under obstacles) 30-40, +/- tol
 C2 boundary visibility: every walkable|blocked tile pair must differ in mean colour by >= min_boundary_dist (blocked must LOOK blocked)
 C3 false obstacle: walkable tile with edge energy > edge_k x the median walkable edge energy (a painted object on open ground)
 C4 bridge vs water: bridge tiles must differ from the nearest water tiles by >= min_bridge_dist
 C5 entrance/spawn tile must sit in the path/open luma band (a readable arrival point)
 C7 water/bridge/road tile must not be a colour outlier of its class (e.g. water painted like road)
 C6 a tile must not look like the other side: blocked tile coloured like nearby walkable ground (or the reverse) is flagged
 Output: JSON + flag map PNG + summary line."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gate0_common import *
THRESH = {"tol": 6.0, "min_boundary_dist": 22.0, "edge_k": 2.6, "min_bridge_dist": 40.0, "class_fail_frac": 0.20}
BANDS = {"path_or_open": (52, 72), "path": (62, 72), "open_ground": (52, 58), "water_shallow": (42, 48), "water_deep": (18, 28), "blocked_ground": (30, 40)}
def run(master_path, ppt=PPT):
    A = load_map(); S = slice_grid(A); x0, y0, x1, y1 = SLICE; W, H = x1 - x0, y1 - y0
    im = Image.open(master_path).convert("RGB"); assert im.size == (W * ppt, H * ppt), (im.size, (W * ppt, H * ppt))
    a = np.asarray(im, float); luma = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255 * 100   # SAME 0-100 scale as style guide v2 section 4.3 and cut_painted_stage_a.py (displayed sRGB, not linearised)
    gy, gx = np.gradient(luma); edge = np.hypot(gx, gy)          # luma units per px
    mean_rgb = np.zeros((H, W, 3)); mean_l = np.zeros((H, W)); edge_e = np.zeros((H, W))
    for y in range(H):
        for x in range(W):
            sl = (slice(y * ppt, (y + 1) * ppt), slice(x * ppt, (x + 1) * ppt)); mean_rgb[y, x] = a[sl].reshape(-1, 3).mean(0); mean_l[y, x] = luma[sl].mean(); edge_e[y, x] = edge[sl].mean()
    water = (S == "~"); dist_land = nd.distance_transform_edt(water)       # tiles from shore
    cls = np.empty((H, W), object)
    for y in range(H):
        for x in range(W):
            ch = S[y, x]
            cls[y, x] = ("water_deep" if dist_land[y, x] >= 2.5 else "water_shallow") if ch == "~" else ("path" if ch in "=eSi" else ("path_or_open" if ch == "." else ("blocked_ground" if ch in "#TCG" else ("bridge" if ch in "Ba" else "open_ground"))))
    res = {"checks": {}, "flags": []}; flag = np.zeros((H, W), int)
    # C1
    c1 = {}
    for k, (lo, hi) in BANDS.items():
        sel = (cls == k); n = int(sel.sum())
        if n == 0: continue
        v = mean_l[sel]; bad = int(((v < lo - THRESH["tol"]) | (v > hi + THRESH["tol"])).sum()); c1[k] = {"tiles": n, "mean_luma": round(float(v.mean()), 1), "band": [lo, hi], "out_of_band": bad, "fail": bad / n > THRESH["class_fail_frac"]}
        for y, x in zip(*np.where(sel)):
            if mean_l[y, x] < lo - THRESH["tol"] or mean_l[y, x] > hi + THRESH["tol"]: flag[y, x] |= 1
    res["checks"]["C1_luma_bands"] = c1
    # C2
    bad2 = []; tot2 = 0
    for y in range(H):
        for x in range(W):
            for dx, dy in ((1, 0), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < W and ny < H and is_blocked(S[y, x]) != is_blocked(S[ny, nx]):
                    tot2 += 1; dd = float(np.linalg.norm(mean_rgb[y, x] - mean_rgb[ny, nx]))
                    if dd < THRESH["min_boundary_dist"]: bad2.append({"a": [x + x0, y + y0], "b": [nx + x0, ny + y0], "dist": round(dd, 1)}); flag[y, x] |= 2; flag[ny, nx] |= 2
    res["checks"]["C2_blocked_boundary_visible"] = {"pairs": tot2, "too_similar": len(bad2), "examples": bad2}
    # C3
    walk = ~np.vectorize(is_blocked)(S); med = max(float(np.median(edge_e[walk & (cls != "bridge")])), 0.15); bad3 = []   # floor stops a flat blockout from flagging itself
    for y, x in zip(*np.where(walk & (cls != "bridge"))):
        if edge_e[y, x] > THRESH["edge_k"] * med: bad3.append({"tile": [int(x) + x0, int(y) + y0], "edge": round(float(edge_e[y, x]), 2)}); flag[y, x] |= 4
    res["checks"]["C3_false_obstacle"] = {"median_walkable_edge": round(med, 2), "flagged": len(bad3), "examples": bad3}
    # C4
    bad4 = []; wl = np.argwhere(water); b = np.argwhere(cls == "bridge")
    for y, x in b:
        if len(wl):
            dmin = min(float(np.linalg.norm(mean_rgb[y, x] - mean_rgb[wy, wx])) for wy, wx in wl[::3] if abs(wy - y) <= 2 and abs(wx - x) <= 2) if any(abs(wy - y) <= 2 and abs(wx - x) <= 2 for wy, wx in wl[::3]) else 999
            if dmin < THRESH["min_bridge_dist"]: bad4.append({"tile": [int(x) + x0, int(y) + y0], "dist": round(dmin, 1)}); flag[y, x] |= 8
    res["checks"]["C4_bridge_vs_water"] = {"bridge_tiles": int(len(b)), "too_similar": len(bad4), "examples": bad4[:8]}
    # C5
    bad5 = []
    for ch in "eS":
        for y, x in zip(*np.where(S == ch)):
            l = mean_l[y, x]; lo, hi = BANDS["path"][0] - THRESH["tol"], BANDS["open_ground"][1] + 14 + THRESH["tol"]
            if not (BANDS["open_ground"][0] - THRESH["tol"] <= l <= BANDS["path"][1] + THRESH["tol"]): bad5.append({"tile": [int(x) + x0, int(y) + y0], "luma": round(float(l), 1)}); flag[y, x] |= 16
    res["checks"]["C5_entrance_spawn_in_band"] = {"flagged": len(bad5), "examples": bad5}
    # C6 wrong-side look: a tile whose colour is closer to the other side's neighbours (5x5 window) than to its own side's
    bad6 = []
    blk = np.vectorize(is_blocked)(S)
    for y in range(H):
        for x in range(W):
            ys, xs = slice(max(0, y - 2), min(H, y + 3)), slice(max(0, x - 2), min(W, x + 3)); b = blk[ys, xs]; m = mean_rgb[ys, xs]
            own = (b == blk[y, x]); own[y - ys.start, x - xs.start] = False; oth = (b != blk[y, x])
            if own.sum() >= 2 and oth.sum() >= 2 and cls[y, x] != "bridge":
                d_own = float(np.linalg.norm(m[own].mean(0) - mean_rgb[y, x])); d_oth = float(np.linalg.norm(m[oth].mean(0) - mean_rgb[y, x]))
                if d_oth < 0.8 * d_own and d_own > 25: bad6.append({"tile": [x + x0, y + y0], "blocked": bool(blk[y, x]), "d_own": round(d_own, 1), "d_other": round(d_oth, 1)}); flag[y, x] |= 32
    res["checks"]["C6_looks_like_wrong_side"] = {"flagged": len(bad6), "examples": bad6}
    # C7 class outlier: water, bridge and road tiles must look like their own class (distance from the class median colour)
    bad7 = []
    for k in ("water_shallow", "water_deep", "bridge", "path"):
        sel = np.argwhere(cls == k)
        if len(sel) < 6: continue
        cols = np.array([mean_rgb[y, x] for y, x in sel]); med_c = np.median(cols, axis=0); dists = np.linalg.norm(cols - med_c, axis=1); lim = max(70.0, 4 * float(np.median(dists)))
        for (y, x), dd in zip(sel, dists):
            if dd > lim: bad7.append({"tile": [int(x) + x0, int(y) + y0], "class": k, "dist": round(float(dd), 1), "limit": round(lim, 1)}); flag[y, x] |= 64
    res["checks"]["C7_class_outlier"] = {"flagged": len(bad7), "examples": bad7}
    res["summary"] = {"tiles": int(H * W), "tiles_flagged": int((flag > 0).sum()), "bands_failed": [k for k, v in c1.items() if v["fail"]], "C2_similar_pairs": len(bad2), "C3_flagged": len(bad3), "C4_flagged": len(bad4), "C5_flagged": len(bad5), "C6_flagged": len(bad6), "C7_flagged": len(bad7)}
    res["thresholds_PROPOSED"] = THRESH; res["pass"] = (not res["summary"]["bands_failed"]) and not (len(bad2) > 0.1 * max(tot2, 1)) and not bad3 and not bad4 and not bad5 and not bad6 and not bad7
    return res, flag, im, (W, H, ppt)
def heat(im, flag, dims, out):
    W, H, ppt = dims; o = im.copy().convert("RGB"); d = ImageDraw.Draw(o, "RGBA"); colors = {1: (255, 160, 0), 2: (255, 0, 0), 4: (255, 0, 255), 8: (0, 255, 255), 16: (255, 255, 0), 32: (255, 255, 255), 64: (0, 0, 0)}
    for y in range(H):
        for x in range(W):
            f = int(flag[y, x])
            if f:
                for i, (bit, c) in enumerate(colors.items()):
                    if f & bit: d.rectangle([x * ppt + 3 + i * 4, y * ppt + 3 + i * 4, (x + 1) * ppt - 4 - i * 4, (y + 1) * ppt - 4 - i * 4], outline=c + (255,), width=3)
    o.resize((o.width // 4, o.height // 4), Image.LANCZOS).save(out, optimize=True)
if __name__ == "__main__":
    mp, pre = sys.argv[1], sys.argv[2]; res, flag, im, dims = run(mp); json.dump(res, open(pre + "_report.json", "w"), indent=1); heat(im, flag, dims, pre + "_flags.png"); print(pre, json.dumps(res["summary"]), "PASS" if res["pass"] else "FAIL")
