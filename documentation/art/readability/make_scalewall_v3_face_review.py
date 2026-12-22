#!/usr/bin/env python3
"""Scalewall exaggerated candidates A/B/C: silhouette, 64 px and 8-Beast readability review. 0 credits; approved assets read-only; writes only scalewall_v3_* files.
Metrics are ART measurements, not pass/fail (DES ruling: no overlap threshold; B-3 open)."""
import os, json, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CD = f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3"
F = ImageFont.load_default(); BG = "#F5F3EA"
NAMES = ["Sprigdeer", "Mudhorn", "Hoodfang", "Sailback", "Sparkeel", "Scalewall", "Glimmerbat", "Stinkbloom"]
def approved(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
def crop(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
def mask(im): return np.array(im.getchannel("A")) > 100
def at64(im):
    s = 64 / max(im.size); return im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), Image.LANCZOS)
def tile(im, size=64):
    t = Image.new("RGBA", (size, size)); t.paste(im, ((size-im.width)//2, (size-im.height)//2), im); return t
def iou(A, B): return float((A & B).sum() / max(1, (A | B).sum()))
def norm64(im):
    m = mask(at64(im)); c = np.zeros((64, 64), bool); oy, ox = (64-m.shape[0])//2, (64-m.shape[1])//2; c[oy:oy+m.shape[0], ox:ox+m.shape[1]] = m; return c
def grey64(im):
    s = at64(im); g = np.array(s.convert("RGBA").convert("L"), float); a = mask(s); c = np.full((64, 64), 128.0); oy, ox = (64-g.shape[0])//2, (64-g.shape[1])//2
    c[oy:oy+g.shape[0], ox:ox+g.shape[1]] = np.where(a, g, 128.0); return c
def true_best(a, b, h=436):
    f = lambda im: im.resize((max(1, round(im.width*h/im.height)), h), Image.LANCZOS); ma, mb = mask(f(a)), mask(f(b)); W = max(ma.shape[1], mb.shape[1]) + 140
    def place(m, dx): c = np.zeros((h, W), bool); ox = (W-m.shape[1])//2 + dx; c[h-m.shape[0]:, ox:ox+m.shape[1]] = m; return c
    A = place(ma, 0); return max(iou(A, place(mb, dx)) for dx in range(-60, 61, 4))
def colour_shares(im):
    a = np.array(im.convert("RGBA")); m = a[..., 3] > 200; rgb = a[..., :3][m] / 255.0; hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb[::7]])
    h, s, v = hsv[:, 0]*360, hsv[:, 1], hsv[:, 2]
    return dict(bright_orange=round(float(((h > 12) & (h < 38) & (s > 0.65) & (v > 0.7)).mean()), 3), low_sat_grey=round(float((s < 0.25).mean()), 3), very_dark=round(float((v < 0.25).mean()), 3))
base = {i: crop(approved(i)) for i in range(1, 9)}
cands = {k: crop(Image.open(f"{CD}/refined_A_face{k}.png").convert("RGBA")) for k in "12"}
res = {"note": "ART measurement, not a pass/fail; sizes are generated-concept sizes, not production battler sizes"}
def metrics(im):
    others = {i: base[i] for i in range(1, 9) if i != 6}; n = norm64(im); g = grey64(im)
    sil = {NAMES[i-1]: round(iou(n, norm64(o)), 3) for i, o in others.items()}; tb = {NAMES[i-1]: round(true_best(im, o), 3) for i, o in others.items()}
    val = {NAMES[i-1]: round(float(np.abs(g-grey64(o)).mean()), 1) for i, o in others.items()}
    return dict(silhouette_iou_64_vs_other_seven=sil, max_silhouette_overlap=max(sil.values()), most_similar=max(sil, key=sil.get), mudhorn_true_scale_best_shift=tb["Mudhorn"], max_true_scale_overlap=max(tb.values()),
                value_pattern_diff_vs_mudhorn=val["Mudhorn"], min_value_pattern_diff=min(val.values()), colour=colour_shares(im), aspect_w_over_h=round(im.width/im.height, 2))
res["approved_scalewall"] = metrics(base[6]); res["approved_scalewall"]["colour"] = colour_shares(base[6])
for k, im in cands.items(): res[f"candidate_{k}"] = metrics(im)
json.dump(res, open(f"{HERE}/scalewall_v3_face_metrics_v1.json", "w"), indent=1)
def eight_sheet(label, sc, path):
    ims = [base[i] if i != 6 else sc for i in range(1, 9)]; W = 30 + 8*150; sh = Image.new("RGB", (W, 40 + 4*150), BG); d = ImageDraw.Draw(sh)
    d.text((10, 6), f"{label}: all eight Beasts at 64 px (shown 2x nearest). Rows: colour on field, silhouette, greyscale, colour on dark. Concept only, not a production asset.", fill="black", font=F)
    for r in range(4):
        for k, im in enumerate(ims):
            t = tile(at64(im)); box = Image.new("RGBA", (140, 140), ["#CFD8CB", "white", "#808080", "#2B3A3C"][r]); big = t.resize((128, 128), Image.NEAREST)
            if r == 1: box.paste(Image.new("RGBA", big.size, "black"), (6, 6), big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
            else:
                box.alpha_composite(big, (6, 6))
                if r == 2: box = box.convert("L").convert("RGBA")
            sh.paste(box.convert("RGB"), (15 + k*150, 30 + r*150))
            if r == 0: d.text((15 + k*150, 18 + 0), NAMES[k] + (" (" + label + ")" if k == 5 else ""), fill="black", font=F)
    sh.save(path)
for k, im in cands.items(): eight_sheet(f"Scalewall A face {k}", im, f"{HERE}/scalewall_v3_face{k}_eight_beasts_64px_v1.png")
# candidate vs Mudhorn full-size silhouette sheet
H = 420; cols = [("Mudhorn (approved)", base[2]), ("Scalewall (approved)", base[6])] + [(f"A + face {k}", im) for k, im in cands.items()]
sc = [(n, im.resize((max(1, round(im.width*H/im.height)), H), Image.LANCZOS)) for n, im in cols]
W = sum(i.width for _, i in sc) + 30*(len(sc)+1); sh = Image.new("RGB", (W, 2*H + 90), BG); d = ImageDraw.Draw(sh); x = 30
for n, i in sc:
    sh.paste(i, (x, 30), i); sil = Image.new("RGBA", i.size, "black"); sh.paste(sil.convert("RGB"), (x, 60+H), i.getchannel("A").point(lambda v: 255 if v > 100 else 0)); d.text((x, 12), n + " (same height, true aspect)", fill="black", font=F); x += i.width + 30
sh.save(f"{HERE}/scalewall_v3_face_vs_mudhorn_v1.png")
print(json.dumps({k: {x: v[x] for x in ("max_silhouette_overlap", "most_similar", "mudhorn_true_scale_best_shift", "value_pattern_diff_vs_mudhorn", "colour", "aspect_w_over_h")} for k, v in res.items() if k != "note"}, indent=1))
# full-size eight-Beast line-up (size classes S 360 / M 420 / L 480 body height), one sheet per face option
CLS = {1: 360, 4: 360, 2: 420, 3: 420, 5: 420, 6: 420, 7: 480, 8: 480}
for k, im in cands.items():
    ims = [base[i] if i != 6 else im for i in range(1, 9)]; scaled = []
    for i, x in zip(range(1, 9), ims):
        h = CLS[i]; scaled.append(x.resize((max(1, round(x.width*h/x.height)), h), Image.LANCZOS))
    W = sum(s.width for s in scaled[:4]) + 5*20; W2 = sum(s.width for s in scaled[4:]) + 5*20; W = max(W, W2); sh = Image.new("RGB", (W, 2*520+50), BG); d = ImageDraw.Draw(sh)
    d.text((10, 6), f"Eight Beasts at full size, size classes S 360 / M 420 / L 480 px body height. Scalewall = Candidate A + face {k} (concept, not production). Others = approved battlers, unchanged.", fill="black", font=F)
    for row, grp in enumerate((scaled[:4], scaled[4:])):
        x = 20
        for j, s in enumerate(grp):
            n = NAMES[row*4 + j]; sh.paste(s, (x, 30 + row*520 + 500 - s.height), s); d.text((x, 30 + row*520 + 504), n, fill="black", font=F); x += s.width + 20
    sh.save(f"{HERE}/scalewall_v3_face{k}_eight_beasts_fullsize_v1.png")
