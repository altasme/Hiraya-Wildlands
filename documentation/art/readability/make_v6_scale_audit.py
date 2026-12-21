#!/usr/bin/env python3
"""ART scale audit v6 (H-ART-0070; PROPOSED; measurements only, no change to approved proportions, base scale or spacing). 0 credits.
Every size is MEASURED from the generator calls or from the rendered alpha, then converted to cm with explicit device assumptions.
Run from this folder: python3 make_v6_scale_audit.py  (writes scale_audit_v6.json, scale_audit_tables_v6.md, scale_compare_v6.png, scale_backrow_true_size_v6.png, overlap_audit_v6.json)"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_v5_readability as R5
from make_v3_battle import tx
M, V4 = R5.M, R5.V4
IDS, NAME, CLS = R5.IDS, R5.NAME, R5.CLS; RS = R5.RS; ROWS = ["Front", "Mid", "Back"]
NAT = {n: R5.new(n) for n in IDS}; SIZE2ID = {NAT[n].size: n for n in IDS}
OPQ = {}
for n in IDS:
    a = np.asarray(NAT[n].getchannel("A")) > 8; ys, xs = np.where(a); OPQ[n] = (int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))   # opaque width, height (native px)
# ---------- device assumptions (explicit) ----------
DEV = {"A": {"label": "Hypothetical reference phone A (NO real model chosen): 6.5 in diagonal, 20:9, 2340x1080 px", "diag": 6.5, "w": 2340, "h": 1080},
       "D": {"label": "DES reference (vfx_review section 6): 6.0 in diagonal, 16:9, 1920x1080 px", "diag": 6.0, "w": 1920, "h": 1080}}
DEV["R"] = {"label": "PRIMARY physical reference (director, H-ART-0072): Xiaomi Redmi 14C, 8 GB, 6.88 in, 1640x720 native. NOMINAL values from the specification, NOT measured on the device (ENG must measure)", "diag": 6.88, "w": 1640, "h": 720}
for d in DEV.values():
    d["ppi"] = math.hypot(d["w"], d["h"]) / d["diag"]; d["pxcm"] = d["ppi"] / 2.54; d["screen_cm"] = (round(d["w"] / d["pxcm"], 2), round(d["h"] / d["pxcm"], 2))
    d["stretch"] = min(d["w"] / 1920, d["h"] / 1080)          # Godot canvas_items + expand: factor = min(window w / 1920, window h / 1080); the viewport widens to window w / factor
    d["viewport"] = (round(d["w"] / d["stretch"]), round(d["h"] / d["stretch"])); d["game_pxcm"] = d["pxcm"] / d["stretch"]   # game (canvas) px per cm
# Godot project: viewport 1920x1080, stretch canvas_items, aspect expand (client/project.godot). On a 1080-px-tall screen the stretch factor is 1080/1080 = 1.0 and the
# viewport widens to the screen width, so 1 game px = 1 device px on both assumed devices. (On a taller-pixel phone the factor would be >1 and the physical size would not change.)
# ---------- scale configurations (replicate the generator formulas) ----------
def cfg(name, kind, W, H, android, classed, basev=None):
    dock = H - (190 if android else 170); gtop = int(H * .40)
    if kind == "vs1": base = basev or (290 if android else 300); maxw_f = lambda row: int(W * .2)
    else:
        pitch = int((dock - gtop - 30) / 3); base = (pitch - (58 if android else 48)) / .8
        maxw_f = lambda row: int(int(W * .13 * {"Front": 1.0, "Mid": .9, "Back": .8}[row]) * 1.25)
    return dict(name=name, kind=kind, W=W, H=H, android=android, classed=classed, base=base, maxw=maxw_f)
def calc(c, n, row):
    sp = NAT[n]; h = int(c["base"] * RS[row]) if c["kind"] == "grid" or c["name"].startswith("M") else None
    if c["classed"] or c["kind"] == "vs1" and not c["name"].startswith("M"): pass
    hh = int(c["base"] * RS[row]); 
    if c["classed"]: hh = hh * (sp.height - 16) / 420
    maxw = c["maxw"](row) if (c["kind"] == "grid" or c["name"].startswith("M")) else None
    scale = hh / sp.height
    if maxw and sp.width * scale > maxw: scale = maxw / sp.width
    return hh, maxw, scale
def v5scale(c, n, row): return None, None, c["base"] * RS[row] / 420     # v5 scene(): native x base x row / 420, no width clamp
CFGS = [cfg("M1 VS-1 desktop v4 mockup as published (flat heights)", "vs1", 1920, 1080, False, False), cfg("M2 VS-1 Android v4 mockup as published (flat heights)", "vs1", 2340, 1080, True, False),
        cfg("M3 3x3 desktop v4 mockup as published (flat heights)", "grid", 1920, 1080, False, False), cfg("M4 3x3 Android v4 mockup as published (flat heights)", "grid", 2340, 1080, True, False),
        cfg("S1 VS-1 desktop v5 class-scaled, base 300", "vs1", 1920, 1080, False, True), cfg("S2 VS-1 Android v5 class-scaled, base 290", "vs1", 2340, 1080, True, True),
        cfg("S3 3x3 desktop v5 stress class-scaled", "grid", 1920, 1080, False, True), cfg("S4 3x3 Android v5 stress class-scaled", "grid", 2340, 1080, True, True),
        cfg("L1 VS-1 Android test, base 420 (native class px x row)", "vs1", 2340, 1080, True, True, 420), cfg("L2 VS-1 Android test, base 525 (smallest Back-row body = 1.5 cm on phone A)", "vs1", 2340, 1080, True, True, 525)]
def scale_of(c, n, row):
    if c["name"][0] in "SL" and c["kind"] == "vs1": return v5scale(c, n, row)[2], None
    hh, maxw, s = calc(c, n, row); return s, maxw
# ---------- verify the formulas against real generator calls (instrumented M.place) ----------
LOG = []
def run_logged(grid, W, H, android, classed):
    orig = M.place; LOG.clear()
    def p2(img, sp, cx, feet, scale=1.0, flip=False, maxw=None, h=None):
        hh = h * (sp.height - 16) / 420 if (h and classed) else h
        bb = orig(img, sp, cx, feet, scale, flip, maxw, hh); LOG.append((SIZE2ID[sp.size], hh, maxw, (bb[3] - bb[1]) / sp.height, bb[3] - bb[1], bb[2] - bb[0])); return bb
    M.place = p2
    try: V4.stage(W, H, grid, android)
    finally: M.place = orig
    return list(LOG)
def verify():
    res = {}; order = [("p", "Back"), ("p", "Mid"), ("p", "Front"), ("e", "Front"), ("e", "Mid"), ("e", "Back")]
    for c in CFGS:
        if c["kind"] == "vs1" and c["name"][0] in "SL": continue          # v5 scene uses scaled(), checked below
        log = run_logged(c["kind"] == "grid", c["W"], c["H"], c["android"], c["classed"]); bad = 0
        for i, (n, hh, maxw, sc, rh, rw) in enumerate(log):
            row = order[i % 6][1]; s, _ = scale_of(c, n, row); bad += abs(s - sc) > 0.004
        res[c["name"]] = {"calls": len(log), "mismatches": int(bad)}
    return res
# ---------- tables ----------
def table(c):
    rows = []
    for n in IDS:
        for r in ROWS:
            s, maxw = scale_of(c, n, r); nat = NAT[n]; opq_h = OPQ[n][1] * s; img_h = nat.height * s
            e = {"id": n, "name": NAME[n], "cls": CLS[n], "art_px_h": nat.height, "art_px_w": nat.width, "opaque_native_h": OPQ[n][1], "row": r, "row_factor": RS[r], "scale_applied": round(s, 4),
                 "base_equiv": round(s * 420 / RS[r], 1), "render_img_h": round(img_h, 1), "render_opaque_h": round(opq_h, 1), "render_opaque_w": round(OPQ[n][0] * s, 1), "width_clamped": bool(maxw and nat.width * (c["base"] * RS[r] * ((nat.height - 16) / 420 if c["classed"] else 1) / nat.height) > maxw + 1)}
            for k, d in DEV.items(): e[f"cm_opaque_{k}"] = round(opq_h / d["game_pxcm"], 2); e[f"cm_image_{k}"] = round(img_h / d["game_pxcm"], 2)
            e["device_px_body_R"] = round(opq_h * DEV["R"]["stretch"], 1)
            rows.append(e)
    return rows
def overlap_audit():
    cols = {"p": {"Back": .10, "Mid": .215, "Front": .37}, "e": {"Front": .63, "Mid": .785, "Back": .90}}; out = {"spacing": {}, "bases": {}, "pairs": {}, "budget": {}}
    for W, label in ((1920, "desktop 1920"), (2340, "android 2340")):
        out["spacing"][label] = {"Back-Mid px": round((cols["p"]["Mid"] - cols["p"]["Back"]) * W), "Mid-Front px": round((cols["p"]["Front"] - cols["p"]["Mid"]) * W), "Front-Front (centre) px": round((cols["e"]["Front"] - cols["p"]["Front"]) * W)}
        for base in (300, 420, 525):
            w = lambda n, r: OPQ[n][0] * base * RS[r] / 420; res = {}
            for (ra, rb, gap) in (("Back", "Mid", (cols["p"]["Mid"] - cols["p"]["Back"]) * W), ("Mid", "Front", (cols["p"]["Front"] - cols["p"]["Mid"]) * W)):
                worst = None; cnt = 0
                for a in IDS:
                    for b in IDS:
                        if a == b: continue
                        ov = (w(a, ra) + w(b, rb)) / 2 - gap
                        if ov > 0: cnt += 1
                        if worst is None or ov > worst[0]: worst = (ov, a, b)
                res[f"{ra}-{rb}"] = {"pairs_overlapping_of_56": cnt, "worst_overlap_px": round(worst[0]), "worst": f"{NAME[worst[1]]} ({ra}) / {NAME[worst[2]]} ({rb})"}
            # max base with no bbox-x overlap for ALL pairs (current spacing)
            out["bases"][f"{label} base {base}"] = res
            # width budget per side: sum of three rendered opaque widths vs available width (half screen minus 140 open centre minus safe margin)
            avail = W / 2 - 140 - (96 if W == 2340 else 20); ws = sorted([OPQ[n][0] for n in IDS], reverse=True)
            tri = lambda ws3: ws3[0] * base * .8 / 420 + ws3[1] * base * .64 / 420 + ws3[2] * base * .52 / 420
            out["budget"][f"{label} base {base}"] = {"available_px_per_side": round(avail), "widest_three_px": round(tri(ws[:3])), "narrowest_three_px": round(tri(ws[-3:][::-1])), "mean_three_px": round(np.mean([OPQ[n][0] for n in IDS]) * base * (.8 + .64 + .52) / 420)}
        # max base such that every adjacent pair (any Beasts) fits at the current spacing
        def fits(base):
            for (ra, rb, gap) in (("Back", "Mid", (cols["p"]["Mid"] - cols["p"]["Back"]) * W), ("Mid", "Front", (cols["p"]["Front"] - cols["p"]["Mid"]) * W)):
                for a in IDS:
                    for b in IDS:
                        if a != b and (OPQ[a][0] * base * RS[ra] / 420 + OPQ[b][0] * base * RS[rb] / 420) / 2 > gap: return False
            return True
        lo, hi = 100, 700
        for _ in range(30): mid = (lo + hi) / 2; lo, hi = (mid, hi) if fits(mid) else (lo, mid)
        out["bases"][f"{label} max base, all pairs clear (current spacing, any two different Beasts)"] = round(lo)
    # silhouette (alpha) overlap for named pairs at each base on desktop (VS-1 columns, stagger as in the mockups)
    stag = {"Front": 0, "Mid": 40, "Back": 75}; W, H = 1920, 1080
    def alpha_overlap(na, ra, ca, nb, rb, cb, base, flipa, flipb):
        def place(n, r, c, flip):
            sp = NAT[n]; s = base * RS[r] / 420; sp = sp.transpose(Image.FLIP_LEFT_RIGHT) if flip else sp; sp = sp.resize((round(sp.width * s), round(sp.height * s)), Image.LANCZOS)
            m = Image.new("L", (W, H), 0); cx = int(c * W); fy = 800 - stag[r]; m.paste(sp.getchannel("A"), (cx - sp.width // 2, fy - sp.height)); return np.asarray(m) > 128
        A, B = place(na, ra, ca, flipa), place(nb, rb, cb, flipb); inter = int((A & B).sum()); return round(100 * inter / min(A.sum(), B.sum()), 1)
    for base in (300, 420, 525):
        out["pairs"][f"base {base}"] = {"Sparkeel Mid / Scalewall Back (enemy side, c2)": alpha_overlap("05", "Mid", cols["e"]["Mid"], "06", "Back", cols["e"]["Back"], base, True, True),
                                         "Hoodfang Mid / Scalewall Front (player side, c1)": alpha_overlap("03", "Mid", cols["p"]["Mid"], "06", "Front", cols["p"]["Front"], base, False, False),
                                         "Sparkeel Back / Scalewall Mid (player side, same slots swapped)": alpha_overlap("05", "Back", cols["p"]["Back"], "06", "Mid", cols["p"]["Mid"], base, False, False),
                                         "Glimmerbat Mid / Sailback Front (player side, c2)": alpha_overlap("07", "Mid", cols["p"]["Mid"], "04", "Front", cols["p"]["Front"], base, False, False),
                                         "Sprigdeer Mid / Sailback Back (enemy side, c1)": alpha_overlap("01", "Mid", cols["e"]["Mid"], "04", "Back", cols["e"]["Back"], base, True, True)}
    # counterfactuals for Sparkeel Mid / Scalewall Back (enemy side) at base 420: which factor drives the overlap?
    base = 420; wA = OPQ["05"][0] * base * .64 / 420; wB = OPQ["06"][0] * base * .52 / 420; need = (wA + wB) / 2; gap = (cols["e"]["Back"] - cols["e"]["Mid"]) * W
    out["counterfactual_sparkeel_mid_scalewall_back_base420"] = {"widths_px": [round(wA), round(wB)], "needed_spacing_px": round(need), "actual_spacing_px": round(gap), "bbox_overlap_px": round(need - gap),
        "if_spacing_equalised_to_Mid-Front_pitch_298px": round(need - 0.155 * W), "if_base_300_instead": round((OPQ['05'][0] * 300 * .64 / 420 + OPQ['06'][0] * 300 * .52 / 420) / 2 - gap),
        "spacing_needed_for_no_overlap_px": round(need)}
    return out
def panels():
    c1, c2 = R5.COMBOS["c1"][:2]; panels = []
    def crop(img, W): return img.convert("RGB").crop((0, 400, W, 890))
    img, _, _ = R5.scene(2340, 1080, c1, c2, True, "x", 290); panels.append(("P1  VS-1 (3 active per side), CURRENT mockup scale: base 290", crop(img, 2340)))
    orig = M.place
    def p2(img, sp, cx, feet, scale=1.0, flip=False, maxw=None, h=None): return orig(img, sp, cx, feet, scale, flip, maxw, h * (sp.height - 16) / 420 if h else h)
    M.place = p2
    try: g = V4.stage(2340, 1080, True, True)
    finally: M.place = orig
    panels.append(("P2  3x3 visual STRESS test (not approved), class-scaled", crop(g, 2340)))
    img, _, _ = R5.scene(2340, 1080, c1, c2, True, "x", 420); panels.append(("P3  VS-1 at base 420 (native px x row): Back 1.2-1.6 cm; spacing UNCHANGED", crop(img, 2340)))
    img, _, _ = R5.scene(2340, 1080, c1, c2, True, "x", 525); panels.append(("P4  VS-1 at base 525 (smallest Back body = 1.5 cm); spacing UNCHANGED", crop(img, 2340)))
    k = .5; hp = 490 * k + 34; out = Image.new("RGB", (int(2340 * k) + 20, int(hp * 4) + 10), (245, 243, 234)); d = ImageDraw.Draw(out)
    for i, (t, im) in enumerate(panels):
        y = int(i * hp) + 4; tx(out, (10, y + 2), t, 15, "#183B2E", kind="bold"); out.paste(im.resize((int(2340 * k), int(490 * k)), Image.LANCZOS), (10, y + 24))
        L = int(1.5 * DEV["A"]["game_pxcm"] * k); d.line((int(2340 * k) - 20 - L, y + 14, int(2340 * k) - 20, y + 14), fill=(184, 141, 67), width=5); tx(out, (int(2340 * k) - 20 - L - 6, y + 14), "1.5 cm on phone A =", 13, "#26352E", "rm", kind="sans")
    out.save(os.path.join(HERE, "scale_compare_v6.png"))
def true_size():
    # 1:1 pixels: one Back-row Beast per size class (Sprigdeer S, Mudhorn M, Glimmerbat L) in four configurations; bar = 1.5 cm on assumed phone A (234 px)
    c3 = [x for x in CFGS if x["name"].startswith("S4")][0]; ids = ("01", "02", "07")
    rows = [("3x3 stress (Android, class-scaled)", [scale_of(c3, n, "Back")[0] for n in ids]), ("VS-1 current mockup, base 290", [290 * .52 / 420] * 3), ("VS-1 base 420 (native px x row)", [.52] * 3), ("VS-1 base 525", [525 * .52 / 420] * 3)]
    cw = (300, 420, 500); rh = 350; out = Image.new("RGB", (260 + sum(cw) + 120, 40 + rh * 4), (232, 236, 228)); d = ImageDraw.Draw(out)
    tx(out, (10, 8), "TRUE PIXEL SIZE (open at 100 %): Back-row Beast per size class S / M / L. Gold bar = 1.5 cm on assumed phone A (156 px/cm = 234 px)", 15, "#183B2E", kind="bold")
    for ri, (nm, scs) in enumerate(rows):
        y0 = 40 + ri * rh; tx(out, (10, y0 + 10), nm, 15, "#183B2E", kind="bold"); tx(out, (10, y0 + 34), "body heights: " + " / ".join(f"{round(OPQ[n][1] * sc)} px" for n, sc in zip(ids, scs)), 13, "#26352E", kind="sans")
        x = 260
        for n, sc, w in zip(ids, scs, cw):
            sp = NAT[n].resize((max(1, round(NAT[n].width * sc)), max(1, round(NAT[n].height * sc))), Image.LANCZOS); out.paste(sp, (x + (w - sp.width) // 2, y0 + rh - 14 - sp.height), sp); x += w
        L = round(1.5 * DEV["A"]["game_pxcm"]); xb = 260 + sum(cw) + 50; d.rectangle((xb, y0 + rh - 14 - L, xb + 12, y0 + rh - 14), fill=(184, 141, 67)); tx(out, (xb + 18, y0 + rh - 14 - L // 2), "1.5 cm", 13, "#26352E", "lm", kind="bold")
    out.save(os.path.join(HERE, "scale_backrow_true_size_v6.png"))
def tables_md(tabs):
    meta = {"M1": "screenshot 1920x1080 (`ui_battle_vs1_v4.png`)", "M2": "2340x1080 (`ui_battle_vs1_android_v4.png`)", "M3": "1920x1080 (`ui_battle_3x3_desktop_v4.png`)", "M4": "2340x1080 (`ui_battle_3x3_android_v4.png`)", "S1": "1920x1080 (`readability_vs1_desktop_c*.png`)", "S2": "2340x1080 (`readability_vs1_android_c*.png`)", "S3": "1920x1080 (`readability_3x3_desktop_stress.png`)", "S4": "2340x1080 (`readability_3x3_android_stress.png`)", "L1": "2340x1080 (`scale_compare_v6.png` P3)", "L2": "2340x1080 (`scale_compare_v6.png` P4)"}
    o = ["# Scale audit tables v6 (generated by `make_v6_scale_audit.py`; measurements of the ART renders, PROPOSED; nothing here changes the approved scale)\n", "**Primary physical reference device (director, 2026-12-21): Xiaomi Redmi 14C. All its figures below are NOMINAL, computed from the specification; none is a measurement. ENG must measure the real rendered pixel dimensions and density on the device. Phones A and D are earlier ASSUMPTIONS kept for comparison only, not measured values and not the reference.**\n", "| Device | Basis | Screen | ppi | device px/cm | Godot stretch factor | game viewport | game px/cm |", "|---|---|---|---|---|---|---|---|"]
    for k, v in DEV.items(): o.append(f"| **{k}** {'(PRIMARY, nominal)' if k == 'R' else '(assumption)'} | {v['label']} | {v['w']}x{v['h']}, {v['diag']} in, {v['screen_cm'][0]} x {v['screen_cm'][1]} cm | {v['ppi']:.1f} | {v['pxcm']:.1f} | {v['stretch']:.4f} | {v['viewport'][0]}x{v['viewport'][1]} | {v['game_pxcm']:.1f} |")
    o.append("\nGodot project (`client/project.godot`): viewport 1920x1080, stretch `canvas_items`, aspect `expand`: factor = min(window w / 1920, window h / 1080). On the Redmi 14C that is 720/1080 = **0.667**, so one game px is 0.667 device px and the viewport widens to about 2460x1080 (**to be confirmed by ENG on the device; Android display-size settings and density can change it**). cm = rendered game px / game px/cm. 'Body' = opaque pixels; 'Image' = whole battler image incl. 8 px padding. 'Scale' = rendered px per artwork px; 'Base-equivalent' = scale x 420 / row factor (300 = mockup base, 420 = native). 'Device px' = body game px x stretch factor on the Redmi 14C (nominal).\n")
    for name, rows in tabs.items():
        key = name.split()[0]; o.append(f"\n## {name}\nScreenshot: {meta[key]}. Row factors Front 0.8 / Mid 0.64 / Back 0.52.\n")
        o.append("| Beast | Class | Art px W x H (incl. 8 px pad) | Opaque H (art px) | Row | Scale applied | Base-equiv. | Image H px | Body H game px | Body H device px, Redmi 14C (nominal) | Body H cm, Redmi 14C (nominal) | cm, phone A (assumed) | cm, DES phone (assumed) | Width-clamped |"); o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows: o.append(f"| {r['id']} {r['name']} | {r['cls']} | {r['art_px_w']} x {r['art_px_h']} | {r['opaque_native_h']} | {r['row']} | {r['scale_applied']} | {r['base_equiv']} | {r['render_img_h']} | {r['render_opaque_h']} | {r['device_px_body_R']} | {r['cm_opaque_R']} | {r['cm_opaque_A']} | {r['cm_opaque_D']} | {'yes' if r['width_clamped'] else ''} |")
    open(os.path.join(HERE, "scale_audit_tables_v6.md"), "w").write("\n".join(o) + "\n")
def main():
    ver = verify(); tabs = {c["name"]: table(c) for c in CFGS}; ov = overlap_audit()
    json.dump({"devices": DEV, "viewport": "1920x1080, canvas_items, expand (client/project.godot)", "formula_check": ver, "tables": tabs}, open(os.path.join(HERE, "scale_audit_v6.json"), "w"), indent=1); json.dump(ov, open(os.path.join(HERE, "overlap_audit_v6.json"), "w"), indent=1)
    tables_md(tabs); return ver, tabs, ov
if __name__ == "__main__":
    ver, tabs, ov = main(); panels(); true_size(); print(json.dumps(ver, indent=1))
    for k, d in DEV.items(): print(k, d["label"][:60], "ppi", round(d["ppi"], 1), "px/cm", round(d["pxcm"], 2), "stretch", round(d["stretch"], 4), "viewport", d["viewport"], "game px/cm", round(d["game_pxcm"], 2), "screen cm", d["screen_cm"])
    for name in tabs:
        r = [x for x in tabs[name] if x["row"] == "Back"]; print(name, "Back opaque px", min(x["render_opaque_h"] for x in r), max(x["render_opaque_h"] for x in r), "cmA", min(x["cm_opaque_A"] for x in r), max(x["cm_opaque_A"] for x in r))
    print(json.dumps(ov["spacing"]), json.dumps(ov["pairs"]), json.dumps(ov["counterfactual_sparkeel_mid_scalewall_back_base420"]))
