#!/usr/bin/env python3
"""DES composition search v3 (R-ENG-015): can approved sizes be kept by changing the composition instead of shrinking?
Per party (Back/Mid/Front species) it searches feet-line triples (vertical row separation) and computes the smallest feet distances
(horizontal placement) with the same gap rules as pitch_v2.py, at the CURRENT row scales 0.80/0.64/0.52 and stage scale k = 1.
Families:  C1 cascade (Front lowest, Mid higher, Back highest, large steps)  |  C2 pyramid (Front and Back low, Mid raised between them).
Run: python3 -I composition_v3.py --assets <repo>/client/assets/beasts"""
import argparse, itertools, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_model as pm, pitch_v2 as v2

BASE = {"front": 0.8, "mid": 0.64, "back": 0.52}
STAGES = {  # name: canvas width, usable height, label line height, label width
    "1920x1080 (16:9)": dict(w=1920.0, h=776.0, L=20.0, sw=203.0),
    "1640x720 (phone 2460)": dict(w=2460.0, h=742.0, L=26.0, sw=262.0),
    "2340 (19.5:9)": dict(w=2340.0, h=742.0, L=26.0, sw=262.0),
    "2580x1080 (21:9)": dict(w=2580.0, h=776.0, L=20.0, sw=203.0),
    "3840x1080 (32:9)": dict(w=3840.0, h=776.0, L=20.0, sw=203.0),
}
def families():
    out = {"C1 cascade": [], "C2 pyramid": []}
    for gm in np.arange(0.40, 0.91, 0.05):
        for gb in np.arange(0.25, 0.86, 0.05):
            if 0.97 - gm >= 0.06 and gm - gb >= 0.06: out["C1 cascade"].append({"front": 0.97, "mid": round(float(gm), 2), "back": round(float(gb), 2)})
    for gm in np.arange(0.30, 0.66, 0.05):
        for gb in (0.97, 0.92, 0.87):
            out["C2 pyramid"].append({"front": 0.97, "mid": round(float(gm), 2), "back": gb})
    gs = (0.97, 0.88, 0.79, 0.70, 0.61, 0.52, 0.43, 0.34)
    out["C3 free"] = [{"front": gf, "mid": gm, "back": gb} for gf in (0.97, 0.85) for gm in gs for gb in gs if gm != gb]
    return out
_oc = {}
def objects(stg, d, sp, row):
    key = (sp, row, round(stg.G[row], 1), stg.k, stg.w, stg.sw)
    if key not in _oc: _oc[key] = stg.objects(d, sp, row)
    return _oc[key]
def need(stg, d, combo):
    ob, om, of = (objects(stg, d, sp, row) for sp, row in zip(combo, ("back", "mid", "front")))
    uf = max(of["ei_max"] + v2.GAP_C / 2, stg.sw / 2 + 8)
    um = uf + max(v2.sep(of, om, v2.PAIRS), 0.0)
    ub = max(um + max(v2.sep(om, ob, v2.PAIRS), 0.0), uf + max(v2.sep(of, ob, v2.PAIRS), 0.0))
    edge = lambda o: max(o["eo_max"] + v2.MARGIN_E, stg.sw / 2 + 8)
    half = max(uf + edge(of), um + edge(om), ub + edge(ob))
    top_ok = min(of["ymin"], om["ymin"], ob["ymin"]) >= 4.0
    return (uf, um, ub), half, top_ok, (edge(of), edge(om), edge(ob))
def best(stg_dict, d, combo, fam, k=1.0):
    st = stg_dict; res = None
    for g in fam:
        stg = v2.Stage(st, st["sw"], g, k); u, half, top_ok, ed = need(stg, d, combo)
        if not top_ok: continue
        if res is None or half < res[0]: res = (half, g, u, ed)
    return res
ORDER = ("C1 cascade", "C2 pyramid", "C3 free")
SPREAD = (0.1, 0.4, 0.4)           # share of the unused width given to: all rows outward, Mid, Back (0.9 in total; 10 % stays as edge room)
def solve_party(st, d, combo, fams, ks=(1.0,)):
    """calmest composition that fits: families in ORDER, scale k only if no family fits (last resort). Returns dict or None"""
    for k in ks:
        for fn in ORDER:
            r = best(st, d, combo, fams[fn], k)
            if r is not None and r[0] <= st["w"] / 2:
                half, g, u, ed = r
                cap = st["w"] / 2 - ed[2]; slack = max(0.0, cap - u[2]); a, b, c = (x * slack for x in SPREAD)
                uu = (u[0] + a, u[1] + a + b, u[2] + a + b + c)
                return dict(family=fn, g=g, k=k, u_min=u, u=uu, half=half)
    return None
def chain(a):
    d = pm.load(a.assets); pm.ROW_SCALE.update(BASE); fams = families()
    ks = tuple(round(1.0 - 0.05 * i, 2) for i in range(0, 11))
    for name in a.stages:
        st = STAGES[name]; cnt = {}; kneed = []; res = {}
        for combo in itertools.product(pm.SPECIES, repeat=3):
            r = solve_party(st, d, combo, fams, ks)
            res[combo] = r
            key = "none" if r is None else (r["family"] if r["k"] == 1.0 else "scaled")
            cnt[key] = cnt.get(key, 0) + 1
            if r is not None and r["k"] < 1.0: kneed.append((r["k"], combo))
        ok1 = sum(v for kk, v in cnt.items() if kk.startswith("C"))
        print(f"\n## {name}: parties clean at CURRENT sizes by the calmest family: {ok1}/512 {cnt}")
        if kneed:
            kk = sorted(kneed); print("   needing display scale (last resort): %d parties; k min %.2f, median %.2f; worst: %s" % (len(kk), kk[0][0], float(np.median([x[0] for x in kk])), ["/".join(x[-2:] for x in c) + "@%.2f" % k for k, c in kk[:6]]))
        import pickle; pickle.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_solutions_" + name.split()[0] + ".pkl"), "wb"))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); ap.add_argument("--chain", action="store_true"); ap.add_argument("--stages", nargs="*", default=["1920x1080 (16:9)", "1640x720 (phone 2460)"]); a = ap.parse_args()
    if a.chain: return chain(a)
    d = pm.load(a.assets); pm.ROW_SCALE.update(BASE); fams = families()
    print("# v3 composition search at CURRENT sizes (rows .80/.64/.52, k = 1); gaps: silhouettes %g, art-to-label/marker %g, edge %g px" % (v2.GAP_S, v2.MARGIN, v2.MARGIN_E))
    for name, st in STAGES.items():
        print(f"\n## {name}: half-width {st['w']/2:.0f}")
        for fn, fam in fams.items():
            ok = okd = 0; worst = []
            for combo in itertools.product(pm.SPECIES, repeat=3):
                r = best(st, d, combo, fam)
                fits = r is not None and r[0] <= st["w"] / 2
                ok += fits; okd += fits and len(set(combo)) == 3
                if not fits: worst.append(("/".join(x[-2:] for x in combo), None if r is None else round(r[0] - st["w"] / 2)))
            print(f"{fn}: clean at k=1 {ok}/512 (distinct-species {okd}/336); not fitting e.g. {worst[:6]}")
if __name__ == "__main__": main()
