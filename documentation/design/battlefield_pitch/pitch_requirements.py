#!/usr/bin/env python3
"""DES analysis for R-ENG-015: how far each approved Beast reaches toward the next row's label, and what pitch that needs.
Uses pitch_model.py (same folder). Presentation geometry only; nothing here changes a rule, size class or formation.
Run: python3 -I pitch_requirements.py --assets <repo>/client/assets/beasts > pitch_results_v1.txt"""
import argparse, itertools, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_model as pm

LABEL_W = {"1920x1080": 203.0, "1640x720": 262.0}      # ENG's current label column widths (canvas px)
MARGIN = 6.0
GROUND = {"front": 0.97, "mid": 0.90, "back": 0.83}    # DES proposed feet lines (share of usable stage height)
RS = pm.ROW_SCALE
_cache = {}

def profile(d, sp, row):
    k = (sp, row)
    if k not in _cache:
        m = pm.scaled(d, sp, RS[row]); gxp = d[sp]["gx"] * m.shape[1]
        eo = np.full(m.shape[0], -1e9); ei = np.full(m.shape[0], -1e9)
        for r in range(m.shape[0]):
            xs = np.nonzero(m[r])[0]
            if len(xs): eo[r] = (gxp - xs.min()) / pm.HALF; ei[r] = (xs.max() - gxp) / pm.HALF
        _cache[k] = (m, eo, ei)
    return _cache[k]

def reach(d, sp, row, yb, z0, z1):
    m, eo, _ = profile(d, sp, row)
    top = yb - m.shape[0] / pm.HALF
    r0 = int(max(0, (z0 - top) * pm.HALF)); r1 = int(min(m.shape[0], (z1 - top) * pm.HALF))
    return float(eo[r0:r1].max()) if r1 > r0 else -1e9

class Geo:
    def __init__(self, st, g=GROUND):
        self.st, self.w, self.h, self.L = st, st["w"], st["h"], st["L"]
        self.below = 28 + 2 * self.L; self.G = {r: g[r] * self.h for r in g}
    def yb(self, sp, row): return self.G[row] - self.below - (pm.FLIER_HOVER * RS[row] if sp == "beast_ph_07" else 0.0)
    def zone(self, row): return (self.G[row] - self.below + 6, self.G[row] + 32)               # label stack + first badge row
    def mark(self, row):
        top = self.G[row] - (3 * self.L + 26 + 480 * RS[row]); return (top, top + self.L + 4)  # band for the target marker (Class L art area)

def need_party(d, geo, sw, combo):
    """smallest feet distances (canvas px from the centre line) for one party (back, mid, front)"""
    b, m_, f = combo
    rr = lambda sp, row, tgt: max(reach(d, sp, row, geo.yb(sp, row), *geo.zone(tgt)), reach(d, sp, row, geo.yb(sp, row), *geo.mark(tgt)))
    ein = profile(d, f, "front")[2].max()
    uf = max(sw / 2 + 8, ein + 8)
    FM = rr(f, "front", "mid"); FB = rr(f, "front", "back"); MB = rr(m_, "mid", "back")
    um = max(uf + sw + 8, uf + FM + sw / 2 + MARGIN if FM > -1e8 else 0)
    ub = max(um + sw + 8, uf + FB + sw / 2 + MARGIN if FB > -1e8 else 0, um + MB + sw / 2 + MARGIN if MB > -1e8 else 0)
    return uf, um, ub

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); a = ap.parse_args()
    d = pm.load(a.assets)
    print("# R-ENG-015 DES pitch analysis (model output; not ENG client screenshots; no device)")
    print("ground anchors: mean x of lowest 3 % opaque rows (Glimmerbat 0.60, ART anchor spec); sprites at row scale 0.8/0.64/0.52, k=1.0")
    print("\n## Ground-x and extents (image px)")
    for sp in pm.SPECIES:
        print(sp, "W,H", d[sp]["W"], d[sp]["H"], "ground x %.2f" % d[sp]["gx"])
    for name, st in pm.STAGES.items():
        sw = LABEL_W[name]; geo = Geo(st)
        print(f"\n## Stage {name}: canvas {st['w']:.0f} px wide, usable height {st['h']:.0f}, label column {sw:.0f} px, feet lines {GROUND}")
        print("Outward reach (canvas px from the feet) of a nearer Beast over the NEXT row's label+badge zone and marker band; Front over Mid | Front over Back | Mid over Back")
        print("species        F>M    F>B    M>B")
        fm = fb = mb = -1e9
        for sp in pm.SPECIES:
            r1 = max(reach(d, sp, "front", geo.yb(sp, "front"), *geo.zone("mid")), reach(d, sp, "front", geo.yb(sp, "front"), *geo.mark("mid")))
            r2 = max(reach(d, sp, "front", geo.yb(sp, "front"), *geo.zone("back")), reach(d, sp, "front", geo.yb(sp, "front"), *geo.mark("back")))
            r3 = max(reach(d, sp, "mid", geo.yb(sp, "mid"), *geo.zone("back")), reach(d, sp, "mid", geo.yb(sp, "mid"), *geo.mark("back")))
            fm, fb, mb = max(fm, r1), max(fb, r2), max(mb, r3)
            print(f"{sp}  {r1:6.0f} {r2:6.0f} {r3:6.0f}")
        ein = max(profile(d, s, "front")[2].max() for s in pm.SPECIES)
        eob = max(profile(d, s, "back")[1].max() for s in pm.SPECIES)
        uf = max(sw / 2 + 8, ein + 8); um = uf + fm + sw / 2 + MARGIN; ub = max(um + mb + sw / 2 + MARGIN, uf + fb + sw / 2 + MARGIN)
        print(f"Fixed envelope (covers every combination): Front {uf:.0f} | Mid {um:.0f} | Back {ub:.0f} px from the centre line")
        print(f"Space: label of Back must fit: needs {ub + sw / 2:.0f} of {st['w'] / 2:.0f} px half-width ->", "FITS" if ub + sw / 2 <= st["w"] / 2 else "DOES NOT FIT")
        print(f"       widest Back sprite not cut by the screen edge: needs {ub + eob:.0f} of {st['w'] / 2:.0f} ->", "FITS" if ub + eob <= st["w"] / 2 else f"cut by up to {ub + eob - st['w'] / 2:.0f} px of its outer tail")
        ok_clip = ok_lab = 0; worst = []
        for combo in itertools.product(pm.SPECIES, repeat=3):
            u = need_party(d, geo, sw, combo)
            e = profile(d, combo[0], "back")[1].max()
            ok_lab += u[2] + sw / 2 <= st["w"] / 2; ok_clip += u[2] + e <= st["w"] / 2
            worst.append((u[2], combo))
        worst.sort(reverse=True)
        print(f"Per-party spacing (every one of the 512 Back/Mid/Front species combinations, duplicates allowed): label+HP+badges+marker fully clear and on screen in {ok_lab}/512; also with the Back sprite uncut in {ok_clip}/512")
        print("Hardest combinations (Back, Mid, Front) by Back distance needed:", "; ".join("%s/%s/%s %d" % (c[0][-2:], c[1][-2:], c[2][-2:], u) for u, c in worst[:6]))

if __name__ == "__main__":
    main()
