#!/usr/bin/env python3
"""Independent check and model renderings for the v2 proposal (zero overlap, zero clipping).
The check re-places the real alpha masks from the computed feet distances and tests them directly (not through the extent tables):
 silhouette-to-silhouette distance, silhouette-to-label/badge/marker distance, screen-edge and centre-line margins.
Policy (PROPOSED): rows scale ROWS_V2, feet lines GROUND_V2, per-party pitch; stage scale k = 1.0 on the phone (A1 floor), the largest k in
{1.0, 0.95, ... 0.5} that clears the party on the desktop. Beast art is never modified.
Run: python3 -I verify_render_v2.py --assets <repo>/client/assets/beasts --out mockups_v2 [--no-render]"""
import argparse, itertools, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_model as pm, pitch_v2 as v2

ROWS_V2 = {"front": 0.64, "mid": 0.58, "back": 0.52}
GROUND_V2 = {"front": 0.97, "mid": 0.88, "back": 0.79}
SW = {"1920x1080": 203.0, "1640x720": 262.0}
KSTEPS = [round(1.0 - 0.05 * i, 2) for i in range(0, 11)]
NAMES = {f"beast_ph_0{i}": n for i, n in enumerate(["Sprigdeer", "Mudhorn", "Hoodfang", "Sailback", "Sparkeel", "Scalewall", "Glimmerbat", "Stinkbloom"], 1)}
_dil = {}

def choose(d, name, combo, floor_bound):
    """returns (k, u_front, u_mid, u_back, fits)"""
    st = pm.STAGES[name]
    ks = [1.0] if floor_bound else KSTEPS
    for k in ks:
        stg = v2.Stage(st, SW[name], GROUND_V2, k); r = v2.side_need(stg, d, combo)
        if r[3] <= st["w"] / 2 and r[4]: return k, r[0], r[1], r[2], True
    stg = v2.Stage(st, SW[name], GROUND_V2, ks[-1]); r = v2.side_need(stg, d, combo)
    return ks[-1], r[0], r[1], r[2], False

def placed(d, name, combo, k, us):
    st = pm.STAGES[name]; stg = v2.Stage(st, SW[name], GROUND_V2, k); out = []
    for sp, row, u in zip(combo, ("back", "mid", "front"), (us[2], us[1], us[0])):
        s = pm.ROW_SCALE[row] * k
        m = mask(d, sp, s); gxp = d[sp]["gx"] * m.shape[1]
        H = m.shape[0] / pm.HALF
        yb = stg.G[row] - stg.below - (pm.FLIER_HOVER * s if sp == "beast_ph_07" else 0.0)
        out.append(dict(sp=sp, row=row, u=u, m=m, ox=int(round((-u) * pm.HALF - gxp)), oy=int(round((yb - H) * pm.HALF)), yb=yb, G=stg.G[row], s=s, H=H, gxp=gxp))
    return out, stg

_mask = {}
def mask(d, sp, s):
    key = (sp, round(s, 4))
    if key not in _mask: _mask[key] = pm.scaled(d, sp, s)
    return _mask[key]

def dil(m, r):
    key = (m.shape, int(m.sum()), int(np.nonzero(m)[0].sum()), int(np.nonzero(m)[1].sum()), r)     # content key, never an object id
    if key not in _dil:
        im = Image.fromarray(m.astype("uint8") * 255).filter(ImageFilter.MaxFilter(2 * r + 1)); _dil[key] = np.array(im) > 0
    return _dil[key]

def overlap(ma, oxa, oya, mb, oxb, oyb):
    x0, x1 = max(oxa, oxb), min(oxa + ma.shape[1], oxb + mb.shape[1]); y0, y1 = max(oya, oyb), min(oya + ma.shape[0], oyb + mb.shape[0])
    if x1 <= x0 or y1 <= y0: return 0
    return int((ma[y0 - oya:y1 - oya, x0 - oxa:x1 - oxa] & mb[y0 - oyb:y1 - oyb, x0 - oxb:x1 - oxb]).sum())

def rect_hit(m, ox, oy, rx0, rx1, ry0, ry1):
    a, b = int(round(rx0 * pm.HALF)) - ox, int(round(rx1 * pm.HALF)) - ox; c, e = int(round(ry0 * pm.HALF)) - oy, int(round(ry1 * pm.HALF)) - oy
    a, c = max(a, 0), max(c, 0); b, e = min(b, m.shape[1]), min(e, m.shape[0])
    return int(m[c:e, a:b].sum()) if b > a and e > c else 0

def check(d, name, combo, k, us):
    st = pm.STAGES[name]; P, stg = placed(d, name, combo, k, us); sw = SW[name]; L = st["L"]; bad = []
    for i, p in enumerate(P):
        top = p["oy"] / pm.HALF + float(np.nonzero(p["m"].any(1))[0][0]) / pm.HALF
        p["zone"] = (-p["u"] - sw / 2, -p["u"] + sw / 2, p["yb"] + 6, p["G"] + 32)
        p["mark"] = (-p["u"] - 45, -p["u"] + 45, top - (L + 8), top - 4)
        cols = np.nonzero(p["m"].any(0))[0]
        left = (p["ox"] + cols[0]) / pm.HALF; right = (p["ox"] + cols[-1]) / pm.HALF
        if left < -st["w"] / 2 + v2.MARGIN_E - 1: bad.append(("edge", p["row"], round(left + st["w"] / 2)))
        if -p["u"] - sw / 2 < -st["w"] / 2 + 8 - 1: bad.append(("label_edge", p["row"]))
        if p["row"] == "front" and right > -v2.GAP_C / 2 + 1: bad.append(("centre", round(right)))
    for i, a in enumerate(P):
        for j, b in enumerate(P):
            if i >= j: continue
            if overlap(dil(a["m"], int(v2.GAP_S * pm.HALF / 2)), a["ox"], a["oy"], dil(b["m"], int(v2.GAP_S * pm.HALF / 2)), b["ox"], b["oy"]):    # both dilated by half the gap
                bad.append(("beast_gap", a["row"], b["row"]))
    for i, a in enumerate(P):
        for j, b in enumerate(P):
            if i == j: continue
            md = dil(b["m"], int(v2.MARGIN * pm.HALF))
            for key in ("zone", "mark"):
                if key == "mark" and i == j: continue
                r = a[key]
                if rect_hit(md, b["ox"], b["oy"], *r): bad.append((key, a["row"], "covered by", b["row"]))
    return bad

def font(n):
    try: return ImageFont.load_default(size=n)
    except TypeError: return ImageFont.load_default()

def render(assets, d, name, combo, k, us, title, old=False):
    st = pm.STAGES[name]; w, h, L, sw = int(st["w"]), st["h"], st["L"], SW[name]
    img = Image.new("RGBA", (w, int(h + 70)), (32, 38, 44, 255)); dr = ImageDraw.Draw(img); f = font(int(L * 0.8))
    dr.line([(w // 2, 0), (w // 2, img.height)], fill=(70, 78, 86, 255), width=1)
    if old:
        cur, rs, grd = pm.CURRENT, {"front": .8, "mid": .64, "back": .52}, pm.CURRENT["ground"]
        u3 = {r: cur["col"][r] * st["w"] for r in cur["col"]}; kk = 1.0
    else: rs, grd, kk = ROWS_V2, GROUND_V2, k; u3 = {"front": us[0], "mid": us[1], "back": us[2]}
    below = 28 + 2 * L
    for side in ("player", "enemy"):
        for sp, row in zip(combo, ("back", "mid", "front")):
            s = rs[row] * kk; im = Image.open(f"{assets}/{sp}/{sp}__battler.png").convert("RGBA")
            nw, nh = round(im.width * s), round(im.height * s); im = im.resize((nw, nh), Image.LANCZOS)
            gx = 0.5 if old else d[sp]["gx"]
            G = grd[row] * h; yb = G - below - (pm.FLIER_HOVER * s if sp == "beast_ph_07" else 0.0); u = u3[row]
            if side == "player": cx = w / 2 - u; x0 = cx - gx * nw
            else: im = ImageOps.mirror(im); cx = w / 2 + u; x0 = cx - (1 - gx) * nw
            img.alpha_composite(im, (int(round(x0)), int(round(yb - nh))))
            d2 = ImageDraw.Draw(img); lx = cx - sw / 2
            d2.text((lx, yb + 6), f"{row.capitalize()} · {NAMES[sp]}", fill=(230, 230, 230, 255), font=f)
            d2.rectangle([lx, yb + 6 + L + 2, lx + sw, yb + 6 + L + 20], fill=(130, 130, 134, 255)); d2.rectangle([lx, yb + 6 + L + 2, lx + sw * 0.8, yb + 6 + L + 20], fill=(110, 190, 120, 255))
            d2.text((lx, yb + 6 + L + 22), "HP 82/82  AP 2", fill=(230, 230, 230, 255), font=f)
            d2.rectangle([lx, G + 2, lx + 30, G + 30], outline=(200, 180, 90, 255), width=2)
            if old: top = G - (3 * L + 26 + 440 * rs[row]); 
            else:
                a = np.array(Image.open(f"{assets}/{sp}/{sp}__battler.png").convert("RGBA"))[:, :, 3] > 8
                top = yb - nh + float(np.nonzero(a.any(1))[0][0]) * s - (L + 8) + 4
            d2.polygon([(cx - 8, top + 4), (cx + 8, top + 4), (cx, top + 16)], fill=(255, 216, 106, 255)); d2.text((cx + 12, top), "Target", fill=(255, 216, 106, 255), font=f)
    ImageDraw.Draw(img).text((10, 6), title, fill=(255, 255, 255, 255), font=font(24))
    return img

TRIPLES = {"A_L_front_mid": ("beast_ph_04", "beast_ph_08", "beast_ph_07"), "B_hardest_distinct": ("beast_ph_04", "beast_ph_06", "beast_ph_07"),
           "C_widest": ("beast_ph_02", "beast_ph_06", "beast_ph_04"), "D_duplicates_three_Sailback": ("beast_ph_04", "beast_ph_04", "beast_ph_04")}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); ap.add_argument("--out", required=True); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--rows", help="front,mid,back row scales (default .64,.58,.52)"); ap.add_argument("--stage"); ap.add_argument("--k1", action="store_true", help="force stage scale 1.0 on every stage"); a = ap.parse_args()
    if a.rows: ROWS_V2.update(dict(zip(("front", "mid", "back"), [float(x) for x in a.rows.split(",")])))
    pm.ROW_SCALE.update(ROWS_V2); d = pm.load(a.assets); os.makedirs(a.out, exist_ok=True)
    print("# v2 verification (independent mask check) and renderings; rows", ROWS_V2, "feet lines", GROUND_V2)
    for name in ([a.stage] if a.stage else pm.STAGES):
        floor_bound = name == "1640x720" or a.k1
        nfit = nclean = 0; ks = []; fails = []; dist_ok = dist_n = 0
        for combo in itertools.product(pm.SPECIES, repeat=3):
            k, uf, um, ub, fits = choose(d, name, combo, floor_bound)
            bad = check(d, name, combo, k, (uf, um, ub)) if fits else ["model_does_not_fit"]
            nfit += fits; nclean += (fits and not bad); ks.append(k)
            if len(set(combo)) == 3: dist_n += 1; dist_ok += (fits and not bad)
            if bad: fails.append(("/".join(x[-2:] for x in combo), k, bad[:2]))
        print(f"\n## {name}: clean (zero overlap, zero clipping, all gaps kept) {nclean}/512 parties; distinct-species parties {dist_ok}/{dist_n}; stage scale k min {min(ks):.2f} median {np.median(ks):.2f}")
        for f_ in fails[:12]: print("  not clean:", f_)
        if a.no_render: continue
        for tn, combo in TRIPLES.items():
            k, uf, um, ub, fits = choose(d, name, combo, floor_bound)
            before = render(a.assets, d, name, combo, 1.0, None, f"BEFORE: current layout (rows .80/.64/.52), {name}, {tn} (model, not a client screenshot)", old=True)
            note = "" if fits else "  RESIDUAL: does not fit without overlap or cut"
            after = render(a.assets, d, name, combo, k, (uf, um, ub), f"AFTER (proposed v2): rows {ROWS_V2["front"]:g}/{ROWS_V2["mid"]:g}/{ROWS_V2["back"]:g}, stage scale k={k:.2f}, feet {uf:.0f}/{um:.0f}/{ub:.0f} px{note}")
            out = Image.new("RGBA", (before.width, before.height * 2 + 6), (0, 0, 0, 255)); out.paste(before, (0, 0)); out.paste(after, (0, before.height + 6))
            out.convert("RGB").save(f"{a.out}/v2_before_after_{name}_{tn}.jpg", quality=86)
if __name__ == "__main__": main()
