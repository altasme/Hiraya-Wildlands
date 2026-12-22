#!/usr/bin/env python3
"""DES model v2 for R-ENG-015: zero-overlap, zero-clipping layout search (director requirements, 2026-12-22).
For one side (3 Beasts) it computes the smallest feet distances from the centre line such that
  - no two silhouettes come closer than GAP_S canvas px, no silhouette comes closer than MARGIN px to another Beast's label stack,
    first badge row or target marker, label stacks keep 8 px apart;
  - every silhouette and label stays MARGIN_E px inside the screen edge; the Front silhouette stays GAP_C/2 px on its own side of the centre line.
Beast art is never modified; a uniform stage scale k (display only) is the one scaling lever explored.
Run: python3 -I pitch_v2.py --assets <repo>/client/assets/beasts"""
import argparse, itertools, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_model as pm

GAP_S, MARGIN, MARGIN_E, GAP_C = 24.0, 12.0, 12.0, 40.0
ROWS = ("front", "mid", "back")
RS = pm.ROW_SCALE
_c = {}

def prof(d, sp, row, k):
    key = (sp, row, round(k, 3))
    if key not in _c:
        m = pm.scaled(d, sp, RS[row] * k); gxp = d[sp]["gx"] * m.shape[1]
        eo = np.full(m.shape[0], -np.inf); ei = np.full(m.shape[0], -np.inf)
        for r in range(m.shape[0]):
            xs = np.nonzero(m[r])[0]
            if len(xs): eo[r] = (gxp - xs.min()) / pm.HALF; ei[r] = (xs.max() - gxp) / pm.HALF
        rows = np.nonzero(np.isfinite(eo))[0]
        _c[key] = (eo, ei, rows[0] / pm.HALF, (m.shape[0]) / pm.HALF)   # extents, first opaque row offset, image height (canvas px)
    return _c[key]

class Stage:
    def __init__(self, st, sw, g, k=1.0):
        self.w, self.h, self.L, self.sw, self.k = st["w"], st["h"], st["L"], sw, k
        self.g = g; self.below = 28 + 2 * st["L"]; self.G = {r: g[r] * st["h"] for r in g}
        self.N = int((st["h"] + 140) * pm.HALF) + 2

    def objects(self, d, sp, row):
        """arrays over canvas rows (half res) of outward/inward extents for: sprite, zone (label stack + badge row), marker"""
        eo, ei, top_off, H = prof(d, sp, row, self.k)
        s = RS[row] * self.k
        yb = self.G[row] - self.below - (pm.FLIER_HOVER * s if sp == "beast_ph_07" else 0.0)
        y0 = yb - H                                              # image top in canvas px
        S = (np.full(self.N, -np.inf), np.full(self.N, -np.inf))
        a = int(round(y0 * pm.HALF))
        for i in range(len(eo)):
            j = a + i
            if 0 <= j < self.N and np.isfinite(eo[i]): S[0][j] = eo[i]; S[1][j] = ei[i]
        opaque_top = y0 + top_off
        Z = (np.full(self.N, -np.inf), np.full(self.N, -np.inf))
        for y in np.arange(yb + 6, self.G[row] + 32, 1.0 / pm.HALF):
            j = int(round(y * pm.HALF))
            if 0 <= j < self.N: Z[0][j] = Z[1][j] = self.sw / 2
        M = (np.full(self.N, -np.inf), np.full(self.N, -np.inf))
        for y in np.arange(opaque_top - (self.L + 8), opaque_top - 4, 1.0 / pm.HALF):   # marker band directly above the Beast's own head
            j = int(round(y * pm.HALF))
            if 0 <= j < self.N: M[0][j] = M[1][j] = 45.0
        ymin = opaque_top - (self.L + 8)
        return dict(S=S, Z=Z, M=M, ymin=ymin, eo_max=float(np.max(eo[np.isfinite(eo)])), ei_max=float(np.max(ei[np.isfinite(ei)])))

def vmax(a, r):
    """sliding maximum over +-r rows (the gap also applies vertically, not only at identical rows)"""
    if r <= 0: return a
    n = len(a); out = a.copy()
    for sft in range(1, r + 1):
        out[sft:] = np.maximum(out[sft:], a[:n - sft]); out[:n - sft] = np.maximum(out[:n - sft], a[sft:])
    return out

def sep(A, B, pairs):
    """smallest u_B - u_A so that A's object (outward) and B's object (inward) keep their gaps, vertically dilated by the gap"""
    need = -np.inf
    for ka, kb, gap in pairs:
        t = vmax(A[ka][0], int(round(gap * pm.HALF))) + B[kb][1] + gap
        need = max(need, np.nanmax(np.where(np.isfinite(t), t, -np.inf)))
    return need

PAIRS = [("S", "S", GAP_S + 2.0), ("S", "Z", MARGIN + 2.0), ("Z", "S", MARGIN + 2.0), ("S", "M", MARGIN + 2.0), ("M", "S", MARGIN + 2.0), ("Z", "Z", 8.0)]   # +2 px for half-resolution rounding

def side_need(stg, d, combo):
    """combo = (back, mid, front); returns (u_front, u_mid, u_back, half_width_needed, top_ok)"""
    ob, om, of = (stg.objects(d, sp, row) for sp, row in zip(combo, ("back", "mid", "front")))
    uf = max(of["ei_max"] + GAP_C / 2, stg.sw / 2 + 8)
    um = uf + max(sep(of, om, PAIRS), 0.0)
    ub = max(um + max(sep(om, ob, PAIRS), 0.0), uf + max(sep(of, ob, PAIRS), 0.0))
    half = max(uf + max(of["eo_max"] + MARGIN_E, stg.sw / 2 + 8), um + max(om["eo_max"] + MARGIN_E, stg.sw / 2 + 8), ub + max(ob["eo_max"] + MARGIN_E, stg.sw / 2 + 8))
    top_ok = min(of["ymin"], om["ymin"], ob["ymin"]) >= 4.0
    return uf, um, ub, half, top_ok

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); a = ap.parse_args()
    d = pm.load(a.assets)
    sw = {"1920x1080": 203.0, "1640x720": 262.0}
    GL = {"A .97/.90/.83": {"front": .97, "mid": .90, "back": .83}, "B .97/.82/.67": {"front": .97, "mid": .82, "back": .67}, "C .97/.76/.55": {"front": .97, "mid": .76, "back": .55}}
    print("# v2: zero-overlap model (gaps: silhouettes %g px, art-to-label %g px, edge %g px, centre %g px)" % (GAP_S, MARGIN, MARGIN_E, GAP_C))
    for name, st in pm.STAGES.items():
        print(f"\n## {name}: half-width available {st['w']/2:.0f} px")
        for gn, g in GL.items():
            for k in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
                stg = Stage(st, sw[name], g, k)
                needs = []; ok = 0; topbad = 0
                for combo in itertools.product(pm.SPECIES, repeat=3):
                    r = side_need(stg, d, combo); needs.append((r[3], combo, r)); ok += r[3] <= st["w"] / 2 and r[4]; topbad += (not r[4])
                needs.sort(key=lambda x: -x[0])
                print(f"{gn} k={k:.1f}: fits {ok}/512, worst half-width needed {needs[0][0]:.0f} ({'/'.join(c[-2:] for c in needs[0][1])}), p90 {np.percentile([n[0] for n in needs],10):.0f}, top-cut {topbad}")
                if ok == 512: break

if __name__ == "__main__": main()
