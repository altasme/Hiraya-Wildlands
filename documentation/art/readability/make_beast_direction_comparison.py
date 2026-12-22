#!/usr/bin/env python3
"""Controlled comparison: approved production Beasts vs the director's exaggeration study (H-ART-0086). 0 credits.
Reads client/assets battlers (unchanged) and documentation/art/concepts/beast_direction/beast_exaggeration_study_sheet_v1.png.
Same 64 px method as make_beast_readability_check.py. Study cells are cut from the director's sheet (row 1), background removed by border flood fill."""
import os, json, colorsys, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EL = {"Flora": "#5FA83A", "Terra": "#9A6B3F", "Venom": "#8BC34A", "Aqua": "#2FA3B8", "Volt": "#8FC8FF", "Mecha": "#8E98A3", "Arcane": "#6A4FD0"}
BEAST = {1: ("Sprigdeer", "Flora"), 2: ("Mudhorn", "Terra"), 3: ("Hoodfang", "Venom"), 4: ("Sailback", "Aqua"), 5: ("Sparkeel", "Volt"), 6: ("Scalewall", "Mecha"), 7: ("Glimmerbat", "Arcane"), 8: ("Stinkbloom", "Flora")}
COLS = [(21, 232), (240, 448), (449, 646), (655, 855), (864, 1065), (1067, 1288), (1289, 1494), (1502, 1701)]
Y0, Y1 = 47, 276
rgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
def lab(c):
    c = np.array(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x, y, z = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]) @ c / np.array([.95047, 1, 1.08883])
    f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    return np.array([116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))])
def approved(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
SHEET = Image.open(f"{ROOT}/documentation/art/concepts/beast_direction/beast_exaggeration_study_sheet_v1.png").convert("RGB")
def study(k):
    x0, x1 = COLS[k - 1]; cell = np.array(SHEET.crop((x0, Y0, x1, Y1))).astype(int)
    h, w, _ = cell.shape; edge = np.concatenate([cell[0], cell[-1], cell[:, 0], cell[:, -1]]); bgc = np.median(edge, 0)
    near = np.abs(cell - bgc).sum(2) < 60
    lab_, n = ndi.label(near); border = set(np.unique(np.concatenate([lab_[0], lab_[-1], lab_[:, 0], lab_[:, -1]]))) - {0}
    bg = np.isin(lab_, list(border)); fg = ~bg; fg = ndi.binary_opening(fg, iterations=1); fg = ndi.binary_fill_holes(fg)
    l2, n2 = ndi.label(fg); 
    if n2: sizes = ndi.sum(fg, l2, range(1, n2 + 1)); keep = [i + 1 for i, s in enumerate(sizes) if s > 0.01 * fg.sum()]; fg = np.isin(l2, keep)
    l3, n3 = ndi.label(fg)
    for j in range(1, n3 + 1):   # drop pale stray parts of the sheet (title text overlay), not Beast anatomy
        comp = l3 == j
        if comp.sum() < 0.15 * fg.sum() and cell[comp].mean() > 205: fg = fg & ~comp
    alpha = ndi.gaussian_filter(fg.astype(float), 0.8); alpha = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    out = np.dstack([cell.astype(np.uint8), alpha]); im = Image.fromarray(out, "RGBA"); bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return im.crop(bb)
def crop_bbox(im): bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox(); return im.crop(bb)
def at64(im):
    s = 64 / max(im.size); sm = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    m = np.array(sm)[..., 3] > 100; c = np.zeros((64, 64), bool); oy, ox = (64 - m.shape[0]) // 2, (64 - m.shape[1]) // 2; c[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m
    return sm, c
def metrics(im, mask, el):
    a = np.array(im); al = a[..., 3] > 40; body = a[al][:, :3].astype(float); mean = body.mean(0)
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in body[::9]]); sat = hs[:, 1] > .25
    hist = np.histogram(hs[sat, 0] * 360, bins=36, range=(0, 360), weights=hs[sat, 1])[0] if sat.any() else np.zeros(36)
    dom = int(np.argmax(hist) * 10 + 5) if sat.any() else None; eh = colorsys.rgb_to_hsv(*[v / 255 for v in rgb(EL[el])])[0] * 360
    dh = None if dom is None else int(min(abs(dom - eh), 360 - abs(dom - eh)))
    near = float(((np.minimum(abs(hs[:, 0] * 360 - eh), 360 - abs(hs[:, 0] * 360 - eh)) < 40) & (hs[:, 1] > .25)).sum() / len(hs))
    op = ndi.binary_opening(mask, iterations=1)
    return dict(dominant_hue=dom, hue_diff=dh, share_near_accent_hue=round(near, 2), mean_dE=round(float(np.linalg.norm(lab(mean) - lab(rgb(EL[el])))), 1), fill=round(float(mask.mean()), 2), thin_loss=round(float(1 - op.sum() / max(1, mask.sum())), 3), components=int(ndi.label(mask)[1]), aspect=round(im.width / im.height, 2), mean_rgb=[int(v) for v in mean])
S = {}
for name, getter in (("approved", lambda i: crop_bbox(approved(i))), ("study", study)):
    S[name] = {}
    for i in BEAST:
        im = getter(i); sm, mask = at64(im); S[name][i] = dict(im=im, sm=sm, mask=mask, m=metrics(im, mask, BEAST[i][1]))
def iou(A, B): return float((A & B).sum() / max(1, (A | B).sum()))
res = {}
for name in S:
    pairs = {f"{a}-{b}": round(iou(S[name][a]["mask"], S[name][b]["mask"]), 2) for a, b in itertools.combinations(BEAST, 2)}
    res[name] = dict(beasts={BEAST[i][0]: S[name][i]["m"] for i in BEAST}, iou=pairs, worst5=sorted(pairs.items(), key=lambda kv: -kv[1])[:5], mean_iou=round(float(np.mean(list(pairs.values()))), 3), max_iou=max(pairs.values()))
# cross-set: does the study keep each Beast's identity? silhouette overlap of study vs approved (low overlap = changed shape; informational only)
res["study_vs_approved_iou"] = {BEAST[i][0]: round(iou(S["approved"][i]["mask"], S["study"][i]["mask"]), 2) for i in BEAST}
json.dump(res, open(f"{HERE}/beast_direction_comparison_v1.json", "w"), indent=1, default=int)
F = ImageFont.load_default(); BG = "#F5F3EA"
def paste64(sheet, d, im64, mask, x, y, mode):
    box = Image.new("RGBA", (128, 128), "#CFD8CB" if mode == "c" else "#808080" if mode == "g" else "white")
    big = im64.resize((im64.width * 2, im64.height * 2), Image.NEAREST); pos = ((128 - big.width) // 2, (128 - big.height) // 2)
    if mode == "s":
        blk = Image.new("RGBA", big.size, "black"); box.paste(blk, pos, big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
    else:
        box.alpha_composite(big, pos)
        if mode == "g": box = box.convert("L").convert("RGBA")
    sheet.paste(box.convert("RGB"), (x, y))
# sheet 1: all eight, both sets
ROWS = [("Approved, colour", "approved", "c"), ("Study, colour", "study", "c"), ("Approved, silhouette", "approved", "s"), ("Study, silhouette", "study", "s"), ("Approved, greyscale", "approved", "g"), ("Study, greyscale", "study", "g")]
W = 150 + 8 * 140 + 10; H = 40 + len(ROWS) * 134 + 2 * 66 + 40; sheet = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(sheet)
d.text((10, 8), "Beast direction comparison, all eight at 64 px (longest side), shown at 2x nearest-neighbour. Study = director's exaggeration sheet (visual direction only, not approved).", fill="black", font=F)
for k, i in enumerate(BEAST): d.text((160 + k * 140, 24), f"{i:02d} {BEAST[i][0]} ({BEAST[i][1]})", fill="black", font=F)
for r, (lab_, nm, mode) in enumerate(ROWS):
    y = 40 + r * 134; d.text((8, y + 56), lab_, fill="black", font=F)
    for k, i in enumerate(BEAST): paste64(sheet, d, S[nm][i]["sm"], S[nm][i]["mask"], 150 + k * 140, y, mode)
y = 40 + len(ROWS) * 134
for r, (lab_, nm) in enumerate((("Element chip | mean body colour (approved)", "approved"), ("Element chip | mean body colour (study)", "study"))):
    yy = y + r * 66; d.text((8, yy + 22), "Accent | mean, " + nm, fill="black", font=F)
    for k, i in enumerate(BEAST):
        x = 150 + k * 140; d.rectangle((x, yy, x + 62, yy + 56), fill=rgb(EL[BEAST[i][1]])); d.rectangle((x + 66, yy, x + 128, yy + 56), fill=tuple(S[nm][i]["m"]["mean_rgb"]))
sheet.save(f"{HERE}/beast_direction_comparison_all8_v1.png")
# sheet 2: the six priorities at larger size (approved vs study side by side, same height)
PRI = [(6, "1 Scalewall (Mecha) mechanical redesign"), (2, "2 Mudhorn (vs Scalewall)"), (3, "3 Hoodfang hood and head"), (5, "4 Sparkeel electric anatomy"), (7, "5 Glimmerbat wing silhouette"), (8, "6 Stinkbloom petals and plant")]
TH = 300; cells = []
for i, t in PRI:
    pair = []
    for nm in ("approved", "study"):
        im = S[nm][i]["im"]; s = TH / im.height; im2 = im.resize((max(1, round(im.width * s)), TH), Image.LANCZOS); pair.append(im2)
    cells.append((t, pair))
cw = max(p[0].width + p[1].width + 30 for _, p in cells); W2 = cw * 3 + 40; H2 = 2 * (TH + 70) + 40; s2 = Image.new("RGB", (W2, H2), BG); d2 = ImageDraw.Draw(s2)
d2.text((10, 8), "Priority comparison (left: approved production battler, right: study). Same height, not to production scale.", fill="black", font=F)
for n, (t, (a_, b_)) in enumerate(cells):
    cx = 10 + (n % 3) * (cw + 10); cy = 30 + (n // 3) * (TH + 70); d2.text((cx, cy), t, fill="black", font=F)
    for j, im2 in enumerate((a_, b_)):
        box = Image.new("RGBA", (im2.width + 10, TH + 10), "#CFD8CB"); box.alpha_composite(im2, (5, 5)); s2.paste(box.convert("RGB"), (cx + j * (a_.width + 20), cy + 16))
    d2.text((cx, cy + TH + 30), "approved", fill="black", font=F); d2.text((cx + a_.width + 20, cy + TH + 30), "study", fill="black", font=F)
s2.save(f"{HERE}/beast_direction_comparison_priorities_v1.png")
for nm in ("approved", "study"): print(nm, "mean IoU", res[nm]["mean_iou"], "max", res[nm]["max_iou"], res[nm]["worst5"])
print("study vs approved", res["study_vs_approved_iou"])
for i in BEAST: print(i, BEAST[i][0], "A", {k: S["approved"][i]["m"][k] for k in ("hue_diff", "share_near_accent_hue", "mean_dE", "fill", "thin_loss", "components")}, "S", {k: S["study"][i]["m"][k] for k in ("hue_diff", "share_near_accent_hue", "mean_dE", "fill", "thin_loss", "components")})
