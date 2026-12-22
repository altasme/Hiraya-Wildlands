#!/usr/bin/env python3
"""Scalewall Candidate A + Face 2: final concept presentation (0 credits). Reads refined_A_face2.png and approved battlers (read-only); writes only into scalewall_v3/final/ and readability/scalewall_final_*."""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CD = f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3"; OUT = f"{CD}/final"; F = ImageFont.load_default(); BG = "#F5F3EA"
NAMES = ["Sprigdeer", "Mudhorn", "Hoodfang", "Sailback", "Sparkeel", "Scalewall", "Glimmerbat", "Stinkbloom"]
CLS = {1: 360, 4: 360, 2: 420, 3: 420, 5: 420, 6: 420, 7: 480, 8: 480}
def appr(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
def crop(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
def fit(im, h): return im.resize((max(1, round(im.width*h/im.height)), h), Image.LANCZOS)
src = crop(Image.open(f"{CD}/refined_A_face2.png").convert("RGBA"))
res = {}
# ---- 1. contract-size previews (feet to top of silhouette = class height; 8 px padding), NOT in client/assets ----
for tag, h in (("M420", 420), ("L480", 480)):
    a = fit(src, h); out = Image.new("RGBA", (a.width+16, a.height+16)); out.alpha_composite(a, (8, 8)); out.save(f"{OUT}/scalewall_face2_battler_preview_{tag}.png"); res[f"preview_{tag}_px"] = list(out.size)
src.save(f"{OUT}/scalewall_face2_concept_fullres.png"); res["fullres_px"] = list(src.size)
# body height vs silhouette height: body = rows from the top of the torso plates to the feet; measure by the column profile of the torso region
A = np.array(src.getchannel("A")) > 100; H, W = A.shape; cols = A.sum(0); heights = np.array([np.nonzero(A[:, x])[0].max()-np.nonzero(A[:, x])[0].min() if A[:, x].any() else 0 for x in range(W)])
res["silhouette_h_px"] = H; res["silhouette_aspect"] = round(W/H, 3)
mud = np.array(crop(appr(2)).getchannel("A")) > 100; res["mudhorn_aspect"] = round(mud.shape[1]/mud.shape[0], 3)
res["scalewall_visible_body_mass_vs_mudhorn_at_M420"] = round(float(A.sum()*(420/H)**2 / (mud.sum()*(420/mud.shape[0])**2)), 3)
res["scalewall_visible_body_mass_vs_mudhorn_at_L480"] = round(float(A.sum()*(480/H)**2 / (mud.sum()*(420/mud.shape[0])**2)), 3)
# ---- 2. anchors (fractions of the contract-size M420 file) ----
a = fit(src, 420); m = np.array(a.getchannel("A")) > 100; h2, w2 = m.shape; yb = h2-1; low = m[int(h2*0.97):]; gx = np.nonzero(low.any(0))[0].mean()/w2
ys, xs = np.nonzero(m); res["anchors_M420_file_fractions"] = dict(ground=[round(float(gx+8/(w2+16)), 2), round((h2+8-1)/(h2+16), 3)], body=[round(float((xs.mean()+8)/(w2+16)), 2), round(float((ys.mean()+8)/(h2+16)), 2)], cast_eye=None)
eye = np.array(a.convert("RGB")).astype(int); hot = (eye[..., 0] > 200) & (eye[..., 1] > 120) & (eye[..., 2] < 90); hy, hx = np.nonzero(hot & (np.arange(w2)[None, :] > 0.8*w2) & (np.arange(h2)[:, None] < 0.6*h2))
if len(hx): res["anchors_M420_file_fractions"]["cast_eye"] = [round(float((hx.mean()+8)/(w2+16)), 2), round(float((hy.mean()+8)/(h2+16)), 2)]
# ---- 3. edge inspection ----
al = np.array(src.getchannel("A")).astype(float)/255; rgb = np.array(src.convert("RGB")).astype(int)
ring = (al > 0.04) & (al < 0.96); mag = ring & (rgb[..., 0] > rgb[..., 1]+35) & (rgb[..., 2] > rgb[..., 1]+35)
lab, n = ndi.label(al > 0.5); sz = ndi.sum(al > 0.5, lab, range(1, n+1)); holes = ndi.binary_fill_holes(al > 0.5) & ~(al > 0.5); hl, hn = ndi.label(holes)
res["edge"] = dict(semi_transparent_ring_px=int(ring.sum()), ring_px_with_magenta_tint=int(mag.sum()), opaque_components=int(n), largest_component_share=round(float(sz.max()/sz.sum()), 4), stray_islands_under_100px=int((sz < 100).sum()),
                   interior_holes=int(hn), largest_hole_px=int(ndi.sum(holes, hl, range(1, hn+1)).max()) if hn else 0)
# ---- 4. presentation sheet A: full-size scaling and 64 px ----
def sheet_full(h_sca, label, path):
    ims = []
    for i in range(1, 9): ims.append(fit(src, h_sca) if i == 6 else fit(crop(appr(i)), CLS[i]))
    W = max(sum(s.width for s in ims[:4]), sum(s.width for s in ims[4:])) + 100; sh = Image.new("RGB", (W, 1090), BG); d = ImageDraw.Draw(sh)
    d.text((10, 6), f"Full size, feet to top of silhouette = size class (spec 3.0). Scalewall = Candidate A + Face 2 at {label} (CONCEPT). Others approved, unchanged.", fill="black", font=F)
    for row, grp in enumerate((ims[:4], ims[4:])):
        x = 20
        for j, s in enumerate(grp):
            sh.paste(s, (x, 30+row*530+500-s.height), s); d.text((x, 30+row*530+506), NAMES[row*4+j], fill="black", font=F); x += s.width + 20
    sh.save(path)
sheet_full(420, "M 420", f"{HERE}/scalewall_final_fullsize_M420_v1.png"); sheet_full(480, "L 480 (option)", f"{HERE}/scalewall_final_fullsize_L480_option_v1.png")
# ---- 5. backgrounds and edge crops ----
bgs = [("Concept A mossy clearing (PROPOSED backdrop)", f"{ROOT}/documentation/art/concepts/battle_bg/battle_bg_concept_a.png"), ("Concept B riverbank dusk (PROPOSED)", f"{ROOT}/documentation/art/concepts/battle_bg/battle_bg_concept_b.png"), ("Concept C meadow (PROPOSED)", f"{ROOT}/documentation/art/concepts/battle_bg/battle_bg_concept_c.png")]
tiles = []
sc = fit(src, 420)
for n_, p in bgs:
    b = Image.open(p).convert("RGB").resize((960, 540), Image.LANCZOS); t = b.convert("RGBA"); t.alpha_composite(sc, (330, 540-60-420+30)); tiles.append((n_, t.convert("RGB")))
flat = Image.new("RGB", (960, 540), "#808080"); t = flat.convert("RGBA"); t.alpha_composite(sc, (330, 90)); tiles.append(("Neutral grey (value check)", t.convert("RGB")))
dark = Image.new("RGB", (960, 540), "#1F2A2C"); t = dark.convert("RGBA"); t.alpha_composite(sc, (330, 90)); tiles.append(("Dark UI teal", t.convert("RGB")))
chk = Image.new("RGB", (960, 540)); cd = ImageDraw.Draw(chk)
for yy in range(0, 540, 20):
    for xx in range(0, 960, 20): cd.rectangle([xx, yy, xx+19, yy+19], fill="#BBBBBB" if (xx//20+yy//20) % 2 else "#EEEEEE")
t = chk.convert("RGBA"); t.alpha_composite(sc, (330, 90)); tiles.append(("Checker (alpha edge)", t.convert("RGB")))
sh = Image.new("RGB", (960*3+40, 2*(540+24)+70+640), BG); d = ImageDraw.Draw(sh); d.text((10, 6), "Cut-out on representative backgrounds at 1x (420 px high). Backdrops A/B/C are ART's PROPOSED concepts, not approved game backgrounds.", fill="black", font=F)
for k, (n_, t) in enumerate(tiles): x, y = 10 + (k % 3)*970, 24 + (k//3)*564; sh.paste(t, (x, y)); d.text((x+4, y+4), n_, fill="white", font=F, stroke_width=2, stroke_fill="black")
# 4x edge crops from the full-res art over three backdrops: head and eye, tail tip, rear foot
def over(bgp, box_src, scale=2):
    bgim = Image.open(bgp).convert("RGB").resize((src.width, src.height)) if not bgp.startswith("#") else Image.new("RGB", src.size, bgp); t = bgim.convert("RGBA"); t.alpha_composite(src); return t.crop(box_src).convert("RGB")
W0, H0 = src.size; boxes = {"head and eye": (int(W0*0.68), int(H0*0.12), int(W0*0.99), int(H0*0.62)), "tail tip": (int(W0*0.0), int(H0*0.0), int(W0*0.30), int(H0*0.30)), "rear foot and stack base": (int(W0*0.08), int(H0*0.72), int(W0*0.40), int(H0*1.0))}
y0 = 2*564+50; x = 10
for (name, bx), bgp in zip(boxes.items(), [bgs[0][1], bgs[1][1], "#808080"]):
    c = over(bgp, bx); c.thumbnail((310*3//1, 600)); c = c.resize((int(c.width*0.98), int(c.height*0.98))); sh.paste(c, (x, y0+14)); d.text((x, y0), f"2x-ish edge crop: {name}", fill="black", font=F); x += c.width + 15
sh.crop((0, 0, sh.width, y0+640)).save(f"{HERE}/scalewall_final_backgrounds_edges_v1.png")
# ---- 6. 64 px eight-Beast sheet with correct scaling (size class applies to the full silhouette) ----
def at64(im): s = 64/max(im.size); return im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), Image.LANCZOS)
ims = [src if i == 6 else crop(appr(i)) for i in range(1, 9)]; sh2 = Image.new("RGB", (30+8*150, 40+4*150), BG); d = ImageDraw.Draw(sh2)
d.text((10, 6), "Final Scalewall (Candidate A + Face 2) among all eight at 64 px (shown 2x). Rows: colour, silhouette, greyscale, on dark. Concept only.", fill="black", font=F)
for r in range(4):
    for k, im in enumerate(ims):
        s = at64(im); t = Image.new("RGBA", (64, 64)); t.paste(s, ((64-s.width)//2, (64-s.height)//2), s); big = t.resize((128, 128), Image.NEAREST)
        box = Image.new("RGBA", (140, 140), ["#CFD8CB", "white", "#808080", "#2B3A3C"][r])
        if r == 1: box.paste(Image.new("RGBA", big.size, "black"), (6, 6), big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
        else:
            box.alpha_composite(big, (6, 6))
            if r == 2: box = box.convert("L").convert("RGBA")
        sh2.paste(box.convert("RGB"), (15+k*150, 30+r*150))
        if r == 0: d.text((15+k*150, 18), NAMES[k], fill="black", font=F)
sh2.save(f"{HERE}/scalewall_final_eight_beasts_64px_v1.png")
json.dump(res, open(f"{HERE}/scalewall_final_presentation_metrics_v1.json", "w"), indent=1); print(json.dumps(res, indent=1))
