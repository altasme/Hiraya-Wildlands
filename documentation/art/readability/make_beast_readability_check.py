#!/usr/bin/env python3
"""B-3 check (DES acceptance): does each Beast read at 64 px (silhouette) and by element colour? ART review script, 0 credits, reads existing battlers only."""
import os, json, colorsys, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EL = {"Flora": "#5FA83A", "Terra": "#9A6B3F", "Venom": "#8BC34A", "Aqua": "#2FA3B8", "Volt": "#8FC8FF", "Mecha": "#8E98A3", "Arcane": "#6A4FD0"}
BEAST = {1: ("Sprigdeer", "Flora"), 2: ("Mudhorn", "Terra"), 3: ("Hoodfang", "Venom"), 4: ("Sailback", "Aqua"), 5: ("Sparkeel", "Volt"), 6: ("Scalewall", "Mecha"), 7: ("Glimmerbat", "Arcane"), 8: ("Stinkbloom", "Flora")}
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def srgb2lab(c):
    c = np.array(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]); x, y, z = M @ c / np.array([.95047, 1, 1.08883])
    f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    return np.array([116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))])
def hue_deg(c): h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c]); return h * 360, s, v
def load(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
res = {}; thumbs = {}; masks = {}
for i, (nm, el) in BEAST.items():
    im = load(i); a = np.array(im); al = a[..., 3] > 40
    # 64 px: scale so the longest side is 64 (the smallest size at which a Beast is shown as an icon), keep aspect
    s = 64 / max(im.size); sm = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS); thumbs[i] = sm
    m = np.array(sm)[..., 3] > 100; canvas = np.zeros((64, 64), bool); oy, ox = (64 - m.shape[0]) // 2, (64 - m.shape[1]) // 2; canvas[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m; masks[i] = canvas
    body = a[al][:, :3].astype(float); mean = tuple(body.mean(0)); lum = body @ np.array([.2126, .7152, .0722])
    # dominant hue by weighted hue histogram over saturated pixels
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in body[::7]]); sat = hs[:, 1] > .25
    hist = np.histogram(hs[sat, 0] * 360, bins=36, range=(0, 360), weights=hs[sat, 1])[0] if sat.any() else np.zeros(36)
    dom = int(np.argmax(hist) * 10 + 5) if sat.any() else None
    eh = hue_deg(rgb(EL[el]))[0]; dh = None if dom is None else int(min(abs(dom - eh), 360 - abs(dom - eh)))
    dE = float(np.linalg.norm(srgb2lab(mean) - srgb2lab(rgb(EL[el]))))
    # share of body pixels within 40 degrees of the element accent hue (saturated pixels only)
    near = float(((np.minimum(abs(hs[:, 0] * 360 - eh), 360 - abs(hs[:, 0] * 360 - eh)) < 40) & (hs[:, 1] > .25)).sum() / len(hs))
    # silhouette quality at 64 px: fill ratio and fine-detail loss (area lost by a 1 px opening)
    fill = float(canvas.sum() / (canvas.shape[0] * canvas.shape[1]))
    from scipy import ndimage as ndi
    opened = ndi.binary_opening(canvas, iterations=1); loss = float(1 - opened.sum() / max(1, canvas.sum()))
    comps = int(ndi.label(canvas)[1])
    res[i] = dict(name=nm, element=el, dominant_hue=dom, element_hue=round(eh), hue_diff=dh, mean_dE_to_accent=round(dE, 1), share_near_accent_hue=round(near, 2), px_at_64=int(canvas.sum()), fill=round(fill, 2), thin_detail_loss=round(loss, 3), components=comps)
# pairwise silhouette similarity (IoU) at 64 px, aligned on the canvas centre
iou = {}
for a_, b_ in itertools.combinations(BEAST, 2):
    A, B = masks[a_], masks[b_]; iou[f"{a_}-{b_}"] = round(float((A & B).sum() / max(1, (A | B).sum())), 2)
worst = sorted(iou.items(), key=lambda kv: -kv[1])[:5]
# contact sheet: silhouettes (black on white), real colour at 64 px and 32 px greyscale, labelled
W = 8 * 150 + 30; H = 4 * 150 + 60; sheet = Image.new("RGB", (W, H), "#F5F3EA"); d = ImageDraw.Draw(sheet); f = ImageFont.load_default()
d.text((10, 6), "B-3 check, 64 px (longest side): row 1 colour, row 2 silhouette, row 3 greyscale, row 4 element accent chip vs mean colour", fill="black", font=f)
for k, i in enumerate(BEAST):
    x = 15 + k * 150; t = thumbs[i]
    bg = Image.new("RGBA", (128, 128), "#CFD8CB"); bg.alpha_composite(t.resize((t.width * 2, t.height * 2), Image.NEAREST), ((128 - t.width * 2) // 2, (128 - t.height * 2) // 2)); sheet.paste(bg.convert("RGB"), (x, 30))
    sil = Image.new("RGB", (128, 128), "white"); m = Image.new("L", t.size, 0); m.paste(t.getchannel("A").point(lambda v: 255 if v > 100 else 0)); blk = Image.new("RGB", t.size, "black"); sil.paste(blk.resize((t.width * 2, t.height * 2), Image.NEAREST), ((128 - t.width * 2) // 2, (128 - t.height * 2) // 2), m.resize((t.width * 2, t.height * 2), Image.NEAREST)); sheet.paste(sil, (x, 165))
    g = Image.new("RGBA", (128, 128), "#808080"); g.alpha_composite(t.resize((t.width * 2, t.height * 2), Image.NEAREST), ((128 - t.width * 2) // 2, (128 - t.height * 2) // 2)); sheet.paste(g.convert("L").convert("RGB"), (x, 300))
    a = np.array(load(i)); al = a[..., 3] > 40; mc = tuple(int(v) for v in a[al][:, :3].mean(0))
    d.rectangle((x, 440, x + 60, 500), fill=rgb(EL[BEAST[i][1]])); d.rectangle((x + 64, 440, x + 124, 500), fill=mc); d.text((x, 506), f"{i:02d} {BEAST[i][0]} ({BEAST[i][1]})", fill="black", font=f)
sheet.save(os.path.join(os.path.dirname(__file__), "beast_readability_b3_sheet_v1.png"))
json.dump(dict(results=res, silhouette_iou_top5=worst), open(os.path.join(os.path.dirname(__file__), "beast_readability_b3_v1.json"), "w"), indent=1)
for i, r in res.items(): print(i, r)
print("worst IoU", worst)
