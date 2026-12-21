#!/usr/bin/env python3
"""ART readability test v5 (PROPOSED; art-readiness assessment, NOT approval of the final battlefield). All 8 enhanced Beasts, designated size classes,
Front/Mid/Back row scales 0.8/0.64/0.52, background A. 0 credits. Run from this folder: python3 make_v5_readability.py
Scale rule: on-screen scale = base * rowscale / 420 applied to the native battler (so the 360/420/480 size classes keep their ratio). Desktop base 300 (1920x1080), Android base 290 (2340x1080)."""
import os, sys, json, subprocess, io
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(HERE, "..", "ui"); sys.path.insert(0, UI)
import make_v3_battle as M
import make_v4_battlefield as V4
from make_v3_battle import *
R = M.R; RS = {"Front": .8, "Mid": .64, "Back": .52}
NAME = V4.NAME; ELEM = V4.ELEM; IDS = ["01", "02", "03", "04", "05", "06", "07", "08"]
CLS = {"01": 360, "02": 420, "03": 420, "04": 360, "05": 420, "06": 420, "07": 480, "08": 480}
def new(n): return Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__battler.png").convert("RGBA")
SCR = "/tmp/claude-0/s/831887272466/scratchpad"
def old(n):   # approved pre-enhancement battlers, saved before the rebuilds (git history has them too)
    p = f"{SCR}/old02/beast_ph_02__battler.png" if n == "02" else f"{SCR}/old_roster/beast_ph_{n}__battler.png"
    return Image.open(p).convert("RGBA")
def scaled(sp, base, rn): s = base * RS[rn] / 420; return sp.resize((max(1, round(sp.width * s)), max(1, round(sp.height * s))), Image.LANCZOS)
def lab(rgb):
    c = np.asarray(rgb, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    X = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / np.array([.95047, 1, 1.08883]); f = np.where(X > .008856, np.cbrt(X), 7.787 * X + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def stage_bg(W, H, android=False):
    M.SR = f"{R}/documentation/art/concepts/battle_bg/battle_bg_concept_a.png"; img = M.bg(W, H); dock = H - (190 if android else 170); V4.shade(img, ([0, 110, int(H * .40), dock, H], [55, 0, 0, 35, 60])); return img, dock
def edge_contrast(img, sp, cx, feet):
    """mean/10th-percentile Lab delta-E between the sprite's inner rim (4 px) and the background ring just outside it (4-10 px), on the real stage."""
    a = np.asarray(sp.getchannel("A")) > 128; from scipy import ndimage as ndi
    inner = a & ~ndi.binary_erosion(a, iterations=4); outer = ndi.binary_dilation(a, iterations=10) & ~ndi.binary_dilation(a, iterations=4)
    x0, y0 = cx - sp.width // 2, feet - sp.height; bgc = img.copy(); full = np.asarray(img.convert("RGB")); H, W = full.shape[:2]
    pad = np.zeros((H, W), bool); ys, xs = np.where(outer); ok = (ys + y0 >= 0) & (ys + y0 < H) & (xs + x0 >= 0) & (xs + x0 < W)
    ob = full[ys[ok] + y0, xs[ok] + x0]; sprgb = np.asarray(sp.convert("RGB")); ys2, xs2 = np.where(inner); ib = sprgb[ys2, xs2]
    L1 = lab(ib); L2 = lab(ob); mi = np.median(L1, 0); d = np.sqrt(((L2 - mi) ** 2).sum(1)); return float(np.mean(d)), float(np.percentile(d, 10)), float((d < 20).mean() * 100), float((np.abs(L2[:, 0] - mi[0]) < 10).mean() * 100)
def silhouette_iou(a, b):
    def n(im): al = np.asarray(im.getchannel("A")) > 128; ys, xs = np.where(al); c = Image.fromarray((al[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype("uint8")).resize((256, 256)); return np.asarray(c) > 128
    A, B = n(a), n(b); return float((A & B).sum() / (A | B).sum())
def detail(sp):   # mean gradient magnitude inside the body (fine-detail energy) at the displayed size
    g = np.asarray(sp.convert("L")).astype(float); al = np.asarray(sp.getchannel("A")) > 200; gy, gx = np.gradient(g); m = np.hypot(gx, gy); return float(m[al].mean())
# ---------- 1. per-Beast sheet ----------
def sheet():
    W, H = 1920, 1080; base, dock = stage_bg(W, H); cw, ch = 330, 290; cols = ["OLD Front", "NEW Front", "NEW Mid", "NEW Back", "NEW Back silhouette", "NEW Back, 50% blur (distance test)"]
    out = Image.new("RGB", (190 + cw * len(cols), 60 + ch * 8), (245, 243, 234)); d = ImageDraw.Draw(out); rows = []
    for j, c in enumerate(cols): tx(out, (190 + j * cw + cw // 2, 30), c, 15, "#183B2E", "mm", kind="bold")
    for i, n in enumerate(IDS):
        y0 = 60 + i * ch; tx(out, (10, y0 + 10), f"{n} {NAME[n]}", 18, "#183B2E", kind="bold"); tx(out, (10, y0 + 36), f"{ELEM[n]} - class {CLS[n]} px", 14, "#26352E", kind="sans")
        feet = 520; xs = 560 + (i % 3) * 0   # sample ground region (stage, left-centre)
        spn, spo = new(n), old(n); cells = [scaled(spo, 300, "Front"), scaled(spn, 300, "Front"), scaled(spn, 300, "Mid"), scaled(spn, 300, "Back")]
        for j in range(6):
            crop = base.crop((700, 470 - 40, 700 + cw, 470 - 40 + ch)).convert("RGBA"); fy = ch - 28
            if j < 4: crop.alpha_composite(cells[j], (cw // 2 - cells[j].width // 2, fy - cells[j].height))
            elif j == 4:
                s = cells[3]; sil = Image.new("RGBA", s.size, (24, 40, 33, 255)); sil.putalpha(s.getchannel("A")); crop = Image.new("RGBA", crop.size, (232, 236, 228, 255)); crop.alpha_composite(sil, (cw // 2 - s.width // 2, fy - s.height))
            else:
                from PIL import ImageFilter; t = crop.copy(); t.alpha_composite(cells[3], (cw // 2 - cells[3].width // 2, fy - cells[3].height)); t = t.resize((cw // 2, ch // 2), Image.LANCZOS).resize((cw, ch), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)); crop = t
            out.paste(crop.convert("RGB"), (190 + j * cw, y0))
        # metrics at real stage positions (three x positions, Front row, desktop)
        m = []
        for xf in (.12, .37, .63, .9):
            img, _ = stage_bg(W, H); sp = scaled(spn, 300, "Front"); cx = int(W * xf); feet = 840; img.alpha_composite(sp, (cx - sp.width // 2, feet - sp.height)); m.append(edge_contrast(img, sp, cx, feet))
        sp_old = scaled(spo, 300, "Back"); sp_new = scaled(spn, 300, "Back")
        rows.append({"id": n, "name": NAME[n], "elem": ELEM[n], "cls": CLS[n], "new_px": spn.size, "old_px": spo.size, "edge_dE_mean_min": round(min(a for a, b, c, e in m), 1), "edge_dE_p10_min": round(min(b for a, b, c, e in m), 1), "edge_pct_below_dE20_max": round(max(c for a, b, c, e in m), 1), "edge_pct_lightness_diff_below_10_max": round(max(e for a, b, c, e in m), 1),
                     "iou_vs_old": round(silhouette_iou(spn, spo), 2), "detail_back_new": round(detail(sp_new), 1), "detail_back_old": round(detail(sp_old), 1),
                     "front_px": scaled(spn, 300, "Front").size, "back_px": sp_new.size})
    out.save(os.path.join(HERE, "readability_sheet_v5.png")); return rows
# ---------- 2. scenes ----------
COMBOS = {"c1": (["05", "03", "06"], ["02", "01", "04"], "C1 warm/brown clash: Sparkeel, Hoodfang, Scalewall vs Mudhorn, Sprigdeer, Sailback"),
          "c2": (["08", "07", "04"], ["03", "05", "06"], "C2 cool/dark clash: Stinkbloom, Glimmerbat, Sailback vs Hoodfang, Sparkeel, Scalewall"),
          "c3": (["01", "02", "07"], ["05", "08", "03"], "C3 wide silhouettes: Sprigdeer, Mudhorn, Glimmerbat vs Sparkeel, Stinkbloom, Hoodfang")}
def scene(W, H, pm, em, android, caption, basev=None):
    img, dock = stage_bg(W, H, android); gtop = int(H * .4); base = basev or (290 if android else 300)
    cols = {"p": {"Back": .10, "Mid": .215, "Front": .37}, "e": {"Front": .63, "Mid": .785, "Back": .90}}; fy0 = dock - 70; stag = {"Front": 0, "Mid": 40, "Back": 75}; boxes = []
    for side, combo in (("p", pm), ("e", em)):
        for rn, n in zip(["Back", "Mid", "Front"] if side == "p" else ["Front", "Mid", "Back"], combo if side == "p" else combo):
            sp = scaled(new(n), base, rn); sp = sp.transpose(Image.FLIP_LEFT_RIGHT) if side == "e" else sp; cx = int(W * cols[side][rn]); fy = fy0 - stag[rn]
            sh = Image.new("RGBA", (sp.width + 80, 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((20, 14, sp.width + 60, 46), fill=(10, 25, 18, 90)); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)) if False else sh, (cx - sp.width // 2 - 40, fy - 28))
            img.alpha_composite(sp, (cx - sp.width // 2, fy - sp.height)); boxes.append((side, rn, n, (cx - sp.width // 2, fy - sp.height, cx + sp.width // 2, fy), sp))
    for side in ("p", "e"):
        for rn, cx in cols[side].items(): V4.label(img, int(W * cx), gtop + 6, rn.upper(), 15 if not android else 20)
    V4.target_mark(img, [b for b in boxes if b[0] == "e" and b[1] == "Front"][0][3], True, 14 if not android else 20)
    dark_panel(img, (0, dock, W, H), 0, alpha=244, ticks=False); tx(img, (40, dock + 12), caption, 17 if not android else 24, D["gold_light"], kind="bold")
    tx(img, (40, dock + 48), "READABILITY TEST - PROPOSED - not final UI, not a combat rule; Android view is a simulation, unverified until a physical-device test", 14 if not android else 20, D["text_on_dark2"], kind="sans")
    # overlap report
    rep = []
    for side in ("p", "e"):
        bs = [b for b in boxes if b[0] == side]
        for a in range(3):
            for b in range(a + 1, 3):
                A, Bq = bs[a], bs[b]; ox = max(0, min(A[3][2], Bq[3][2]) - max(A[3][0], Bq[3][0])); oy = max(0, min(A[3][3], Bq[3][3]) - max(A[3][1], Bq[3][1]))
                m1 = Image.new("L", (W, H), 0); m1.paste(A[4].getchannel("A"), (A[3][0], A[3][1])); m2 = Image.new("L", (W, H), 0); m2.paste(Bq[4].getchannel("A"), (Bq[3][0], Bq[3][1]))
                inter = int(((np.asarray(m1) > 128) & (np.asarray(m2) > 128)).sum()); small = min(int((np.asarray(m1) > 128).sum()), int((np.asarray(m2) > 128).sum()))
                rep.append({"bbox_x_overlap_px": int(ox), "side": side, "pair": f"{A[1]} {NAME[A[2]]} / {Bq[1]} {NAME[Bq[2]]}", "silhouette_overlap_pct_of_smaller": round(100 * inter / small, 1)})
    return img, rep, boxes
def run():
    rows = sheet(); rep = {"rows": rows, "overlaps": {}}
    for k, (pm, em, cap) in COMBOS.items():
        img, o, _ = scene(1920, 1080, pm, em, False, "VS-1 desktop 1920x1080 - " + cap); img.convert("RGB").save(os.path.join(HERE, f"readability_vs1_desktop_{k}.png")); rep["overlaps"][k] = o
    img, o, _ = scene(2340, 1080, *COMBOS["c1"][:2], True, "VS-1 Android landscape 2340x1080 (simulated) - " + COMBOS["c1"][2]); img.convert("RGB").save(os.path.join(HERE, "readability_vs1_android_c1.png"))
    img, o, _ = scene(2340, 1080, *COMBOS["c3"][:2], True, "VS-1 Android landscape 2340x1080 (simulated) - " + COMBOS["c3"][2]); img.convert("RGB").save(os.path.join(HERE, "readability_vs1_android_c3.png"))
    img, o, _ = scene(1920, 1080, *COMBOS["c1"][:2], False, "SCALE TEST B: native class px x row scale (DES section 6 arithmetic), base 420 - " + COMBOS["c1"][2], 420); img.convert("RGB").save(os.path.join(HERE, "readability_vs1_desktop_c1_nativescale.png")); rep["overlaps"]["c1_native_scale"] = o
    img, o, _ = scene(1920, 1080, *COMBOS["c2"][:2], False, "SCALE TEST B: native class px x row scale, base 420 - " + COMBOS["c2"][2], 420); rep["overlaps"]["c2_native_scale"] = o
    # 3x3 stress test (separate, not an approved configuration): v4 stage with size-class scaling patched in
    orig = M.place
    def place2(img, sp, cx, feet, scale=1.0, flip=False, maxw=None, h=None):
        if h: h = h * (sp.height - 16) / 420
        return orig(img, sp, cx, feet, scale, flip, maxw, h)
    M.place = place2
    try:
        V4.stage(1920, 1080, True).convert("RGB").save(os.path.join(HERE, "readability_3x3_desktop_stress.png")); V4.stage(2340, 1080, True, True).convert("RGB").save(os.path.join(HERE, "readability_3x3_android_stress.png"))
    finally: M.place = orig
    # size-class lineup + Android physical size estimate (6.5 in, 2340x1080 -> ~156 px/cm)
    W = 2000; img, dock = stage_bg(1920, 1080); lu = Image.new("RGB", (1920, 520)); lu.paste(img.crop((0, 500, 1920, 1020)).convert("RGB"), (0, 0)); lul = lu.convert("RGBA"); x = 60
    for n in IDS:
        sp = scaled(new(n), 300, "Front"); lul.alpha_composite(sp, (x, 430 - sp.height)); tx(lul, (x + sp.width // 2, 470), f"{n} {NAME[n]} ({CLS[n]})", 14, "#FFFFFF", "mm", kind="bold"); x += sp.width + 18
    lul.convert("RGB").save(os.path.join(HERE, "readability_lineup_v5.png"))
    pxcm = 156.0; ph = {}
    for r in rows:
        n = r["id"]; sp = new(n); ph[n] = {rn: round(sp.height * 290 * RS[rn] / 420 / pxcm, 2) for rn in RS}; r["android_height_cm"] = ph[n]; r["android_width_cm"] = {rn: round(sp.width * 290 * RS[rn] / 420 / pxcm, 2) for rn in RS}
    json.dump(rep, open(os.path.join(HERE, "readability_metrics_v5.json"), "w"), indent=1); return rep
if __name__ == "__main__":
    from PIL import ImageFilter
    r = run()
    for x in r["rows"]: print(x["id"], x["name"], "dE mean/p10/%<20", x["edge_dE_mean_min"], x["edge_dE_p10_min"], x["edge_pct_below_dE20_max"], "L<10%", x["edge_pct_lightness_diff_below_10_max"], "iou", x["iou_vs_old"], "detail new/old", x["detail_back_new"], x["detail_back_old"], "cm back", x["android_height_cm"]["Back"])
    for k, o in r["overlaps"].items(): print(k, [(a["pair"], a["silhouette_overlap_pct_of_smaller"], a["bbox_x_overlap_px"]) for a in o if a["bbox_x_overlap_px"] > 0])
