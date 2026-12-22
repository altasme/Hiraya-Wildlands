#!/usr/bin/env python3
"""Scalewall pilot review sheets and checks (0 credits). Reads beast_ph_06__battler_v2.png and the concept; read-only on everything else."""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
F = ImageFont.load_default(); BGC = "#F5F3EA"
PROD = Image.open(f"{HERE}/beast_ph_06__battler_v2.png").convert("RGBA")
CONC = Image.open(f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3/refined_A_face2.png").convert("RGBA")
BG = {k: f"{ROOT}/documentation/art/concepts/battle_bg/battle_bg_concept_{k}.png" for k in "abc"}
def crop(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 0 else 0).getbbox())
def fith(im, h): return im.resize((max(1, round(im.width*h/im.height)), h), Image.LANCZOS)
res = {}
# ---------- numeric checks ----------
a = np.array(PROD.getchannel("A")); rgb = np.array(PROD.convert("RGB")).astype(float); H, W = a.shape
pc = crop(PROD); res["file"] = dict(name="beast_ph_06__battler_v2.png", size_px=[W, H], mode=PROD.mode, silhouette_h_px=pc.height, silhouette_w_px=pc.width, padding_px=8, bytes=os.path.getsize(f"{HERE}/beast_ph_06__battler_v2.png"))
bt = int(8); border_ok = bool((a[:bt] == 0).all() and (a[-bt:] == 0).all() and (a[:, :bt] == 0).all() and (a[:, -bt:] == 0).all()); res["checks"] = dict(border_8px_fully_transparent=border_ok, size_class_M_silhouette_420=(pc.height == 420), mode_RGBA_8bit=(PROD.mode == "RGBA"))
solid = a > 127; lab, n = ndi.label(solid); sz = ndi.sum(solid, lab, range(1, n+1)); res["checks"]["opaque_components"] = int(n); res["checks"]["stray_islands_lt_100px"] = int((sz < 100).sum())
any_a = a > 0; l2, n2 = ndi.label(any_a); res["checks"]["any_alpha_components"] = int(n2)
ring = (a > 0) & (a < 255); res["checks"]["semi_transparent_px"] = int(ring.sum()); 
dist = ndi.distance_transform_edt(~(a == 0)); inside = a > 0
edge_depth = ndi.distance_transform_edt(a > 0)    # distance from nothing; use ring thickness proxy below
ring_thick = float(ring.sum()/max(1, (ndi.binary_dilation(a > 127)^ndi.binary_erosion(a > 127)).sum()/2*2)); res["checks"]["ring_to_boundary_ratio"] = round(ring_thick, 2)
core = (a == 255); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); near = rgb[idx[0], idx[1]]
dev = np.abs(rgb-near).sum(2)[ring]/3; res["checks"]["edge_colour_mean_abs_diff_to_nearest_solid_p95"] = round(float(np.percentile(dev, 95)), 1) if ring.any() else 0; res["checks"]["edge_colour_mean_abs_diff_to_nearest_solid_mean"] = round(float(dev.mean()), 1)
mag = ring & (rgb[..., 0] > rgb[..., 1]+35) & (rgb[..., 2] > rgb[..., 1]+35); res["checks"]["magenta_tinted_edge_px"] = int(mag.sum())
bright = (a > 0)&(a < 255)&(rgb.sum(2) > 600); res["checks"]["very_bright_semi_transparent_px"] = int(bright.sum())
hidden = (a == 0) & (rgb.sum(2) > 0); res["checks"]["colour_under_zero_alpha_px"] = int(hidden.sum())
import cv2
hsv = cv2.cvtColor((rgb[a > 200]/255.0).astype(np.float32).reshape(-1, 1, 3), cv2.COLOR_RGB2HSV).reshape(-1, 3); h_, s_, v_ = hsv[:, 0], hsv[:, 1], hsv[:, 2]
res["colour"] = dict(bright_orange_share=round(float(((h_ > 12) & (h_ < 38) & (s_ > 0.65) & (v_ > 0.7)).mean()), 4), orange_hued_any_brightness=round(float(((h_ > 12) & (h_ < 38) & (s_ > 0.65)).mean()), 3), low_sat_grey=round(float((s_ < 0.25).mean()), 3), very_dark=round(float((v_ < 0.25).mean()), 3))
# ---------- concept vs production ----------
cs = fith(crop(CONC), 420); ps = crop(PROD); cw = cs.size; pw = ps.size
W2 = max(cs.width, ps.width); cc = Image.new("RGBA", (W2, 420)); pp = Image.new("RGBA", (W2, 420)); cc.paste(cs, ((W2-cs.width)//2, 0)); pp.paste(ps, ((W2-ps.width)//2, 0))
ca, pa = np.array(cc.getchannel("A")) > 127, np.array(pp.getchannel("A")) > 127; iou = float((ca & pa).sum()/(ca | pa).sum())
both = (np.array(cc.getchannel("A")) > 250) & (np.array(pp.getchannel("A")) > 250); cd = np.abs(np.array(cc.convert("RGB")).astype(float)-np.array(pp.convert("RGB")).astype(float)).mean(2)
res["vs_concept"] = dict(concept_native_px=list(crop(CONC).size), production_px=list(ps.size), alpha_iou=round(iou, 4), concept_area_vs_production_area=round(float(ca.sum()/pa.sum()), 4), mean_abs_colour_diff_interior=round(float(cd[both].mean()), 2), p95_colour_diff_interior=round(float(np.percentile(cd[both], 95)), 1),
    mean_luma_concept=round(float(np.array(cc.convert("L"))[both].mean()), 1), mean_luma_production=round(float(np.array(pp.convert("L"))[both].mean()), 1))
# ---------- readability at display size ----------
rd = {}
def eye_px(im):
    r = np.array(im.convert("RGB")).astype(int); aa = np.array(im.getchannel("A")); hot = (r[..., 0] > 200) & (r[..., 1] > 110) & (r[..., 2] < 110) & (aa > 200); hot[:, :int(im.width*0.8)] = False; hot[int(im.height*0.7):] = False
    l, k = ndi.label(hot); 
    if k == 0: return 0
    s = ndi.sum(hot, l, range(1, k+1)); return int(s.max())
for name, hh in (("file 1:1 (420)", 420), ("device floor Front 284", 284), ("device floor Mid 231", 231), ("mockup Front 240", 240), ("device floor Back 184", 184)):
    s = fith(pc, hh); rd[name] = dict(silhouette_px=[s.width, s.height], eye_glow_area_px=eye_px(s), nominal_cm=round(hh/153.7, 2))
res["display_size_readability"] = rd; res["note_display"] = "Nominal Redmi 14C: 153.7 game px per cm (unmeasured). Rows scale/heights are ENG/DES-owned; the real battle scale is unmeasured."
json.dump(res, open(f"{HERE}/scalewall_pilot_checks_v1.json", "w"), indent=1)
# ---------- sheets ----------
def over(bgim, im, pos): t = bgim.convert("RGBA"); t.alpha_composite(im, pos); return t.convert("RGB")
# 1 full size
s1 = Image.new("RGB", (W*3+60, H*2+60), BGC); d = ImageDraw.Draw(s1); d.text((10, 6), f"Production candidate beast_ph_06__battler_v2.png, {W}x{H} px, RGBA. Left: 1:1 on mid grey. Right: 2x nearest-neighbour crop of the head (pixel truth). CONCEPT-derived production CANDIDATE, not imported.", fill="black", font=F)
g = Image.new("RGBA", (W, H), (128, 128, 128, 255)); g.alpha_composite(PROD); s1.paste(g.convert("RGB"), (20, 30))
hd = PROD.crop((int(W*0.62), int(H*0.18), W, int(H*0.80))); hd = hd.resize((hd.width*2, hd.height*2), Image.NEAREST); gg = Image.new("RGBA", hd.size, (128, 128, 128, 255)); gg.alpha_composite(hd); s1.paste(gg.convert("RGB"), (W+40, 30))
s1 = s1.crop((0, 0, W+40+gg.width+20, max(H+60, gg.height+60))); s1.save(f"{HERE}/scalewall_pilot_fullsize_v1.png")
# 2 display sizes on a 2460x1080 game canvas (1:1 game px), nominal
bgim = Image.open(BG["a"]).convert("RGB").resize((2460, 1080), Image.LANCZOS); cv = bgim.convert("RGBA"); d = ImageDraw.Draw(cv)
rows = [("Back 184", 184, 560, 560), ("Mid 231", 231, 1010, 700), ("Front 284", 284, 1560, 800)]
for n_, hh, x, ybot in rows: s = fith(pc, hh); cv.alpha_composite(s, (x, ybot-hh)); d.text((x, ybot+6), f"{n_} px high (nominal device floor)", fill="white", font=F)
cv.alpha_composite(fith(pc, 420), (60, 300)); d.text((60, 726), "file size 420 (1:1 file pixels)", fill="white", font=F)
cv = cv.convert("RGB"); crops = Image.new("RGB", (2460, 380), BGC); x = 10; cd_ = ImageDraw.Draw(crops)
for lab, hh in (("Front 284", 284), ("Mid 231", 231), ("Back 184", 184)):
    s = fith(pc, hh); parts = {"face and eye": (0.62, 0.15, 1.0, 0.72), "tail": (0.0, 0.0, 0.34, 0.55), "gears and plates": (0.28, 0.30, 0.66, 0.86)}
    for pn, (x0, y0, x1, y1) in parts.items():
        c = s.crop((int(s.width*x0), int(s.height*y0), int(s.width*x1), int(s.height*y1))); gg = Image.new("RGBA", c.size, (120, 126, 120, 255)); gg.alpha_composite(c); crops.paste(gg.convert("RGB"), (x, 28)); cd_.text((x, 8), f"{lab}: {pn} (1:1 game px)", fill="black", font=F); x += c.width + 14
s2 = Image.new("RGB", (2460, 1080+380+60), BGC); d2 = ImageDraw.Draw(s2); d2.text((10, 6), "Actual game-canvas scale (2460x1080 game px = 1 px each here), NOMINAL Redmi 14C (153.7 px/cm, unmeasured). Backdrop A is ART's PROPOSED concept, not an approved background. 64 px proxy at the right.", fill="black", font=F)
s2.paste(cv, (0, 24)); s2.paste(crops, (0, 1080+40))
p64 = fith(pc, 64); box = Image.new("RGBA", (180, 120), (207, 216, 203, 255)); box.alpha_composite(p64, (10, 28)); s2.paste(box.convert("RGB"), (2260, 40)); d2.text((2262, 30), "64 px proxy", fill="black", font=F)
s2.save(f"{HERE}/scalewall_pilot_display_size_v1.png")
# 3 backgrounds
tiles = []
for n_, p in (("A mossy clearing (PROPOSED)", BG["a"]), ("B riverbank dusk (PROPOSED)", BG["b"]), ("C meadow (PROPOSED)", BG["c"])):
    tiles.append((n_, over(Image.open(p).convert("RGB").resize((900, 540), Image.LANCZOS), fith(pc, 380), (260, 540-380-50))))
for n_, col in (("Light (#F2F2EC)", "#F2F2EC"), ("Dark UI teal", "#1F2A2C"), ("Mid grey", "#808080")):
    tiles.append((n_, over(Image.new("RGB", (900, 540), col), fith(pc, 380), (260, 110))))
s3 = Image.new("RGB", (900*3+40, 540*2+60), BGC); d3 = ImageDraw.Draw(s3); d3.text((10, 6), "Production candidate at 380 px high on light, dark and representative backdrops (A/B/C are ART's PROPOSED concepts, not approved game backgrounds)", fill="black", font=F)
for k, (n_, t) in enumerate(tiles): xx, yy = 10+(k % 3)*910, 24+(k//3)*552; s3.paste(t, (xx, yy)); d3.text((xx+4, yy+4), n_, fill="white", font=F, stroke_width=2, stroke_fill="black")
s3.save(f"{HERE}/scalewall_pilot_backgrounds_v1.png")
# 4 edge and transparency
def matte(col): t = Image.new("RGBA", PROD.size, col); t.alpha_composite(PROD); return t.convert("RGB")
chk = Image.new("RGBA", PROD.size); cdr = ImageDraw.Draw(chk)
for yy in range(0, H, 16):
    for xx in range(0, W, 16): cdr.rectangle([xx, yy, xx+15, yy+15], fill="#BBBBBB" if (xx//16+yy//16) % 2 else "#EEEEEE")
chk.alpha_composite(PROD); alpha_view = Image.fromarray(np.array(PROD.getchannel("A"))).convert("RGB")
mt = [("Checker", chk.convert("RGB")), ("White matte", matte("white")), ("Black matte", matte("black")), ("Magenta matte (leak test)", matte("#FF00FF")), ("Alpha channel", alpha_view)]
ringimg = np.zeros((H, W, 3), np.uint8); ringimg[a == 255] = (60, 60, 60); ringimg[(a > 0) & (a < 255)] = (255, 80, 0); mt.append(("Partial-alpha pixels (orange)", Image.fromarray(ringimg)))
s4 = Image.new("RGB", (W*3+40, H*2+40+420), BGC); d4 = ImageDraw.Draw(s4)
for k, (n_, t) in enumerate(mt): xx, yy = 10+(k % 3)*(W+10), 14+(k//3)*(H+10); s4.paste(t, (xx, yy)); d4.text((xx+4, yy+4), n_, fill="red" if "leak" in n_ else "black", font=F)
zooms = [("head and eye 4x", (int(W*0.78), int(H*0.28), int(W*0.98), int(H*0.50))), ("tail tip 4x", (int(W*0.02), int(H*0.02), int(W*0.22), int(H*0.20))), ("front foot 4x", (int(W*0.44), int(H*0.84), int(W*0.64), int(H*1.0))), ("stack top 4x", (int(W*0.38), int(H*0.04), int(W*0.58), int(H*0.20)))]
xx = 10
for n_, bx in zooms:
    for bgcol in ("#F2F2EC", "#1F2A2C"):
        t = Image.new("RGBA", PROD.size, bgcol); t.alpha_composite(PROD); c = t.crop(bx).resize(((bx[2]-bx[0])*4//2*1, (bx[3]-bx[1])*4//2*1), Image.NEAREST).convert("RGB"); 
        if xx+c.width < s4.width: s4.paste(c, (xx, H*2+30)); d4.text((xx, H*2+20), f"{n_} ({'light' if bgcol[1]=='F' else 'dark'})", fill="black", font=F); xx += c.width+8
s4.save(f"{HERE}/scalewall_pilot_edges_v1.png")
# 5 vs concept
dm = np.clip(cd*4, 0, 255).astype(np.uint8); heat = np.array(Image.fromarray(dm).convert("RGB")); heat[..., 1:] //= 2; adiff = np.zeros((420, W2, 3), np.uint8); adiff[ca & ~pa] = (255, 0, 0); adiff[pa & ~ca] = (0, 120, 255); adiff[ca & pa] = (50, 50, 50)
s5 = Image.new("RGB", (W2*4+50, 420+40), BGC); d5 = ImageDraw.Draw(s5)
for k, (n_, t) in enumerate((("Concept (refined_A_face2) at 420 px high", Image.alpha_composite(Image.new("RGBA", (W2, 420), (128, 128, 128, 255)), cc).convert("RGB")), ("Production candidate", Image.alpha_composite(Image.new("RGBA", (W2, 420), (128, 128, 128, 255)), pp).convert("RGB")), ("Colour difference x4 (interior)", Image.fromarray(heat)), ("Silhouette: red = concept only, blue = production only", Image.fromarray(adiff)))):
    s5.paste(t, (10+k*(W2+10), 24)); d5.text((10+k*(W2+10), 8), n_, fill="black", font=F)
s5.save(f"{HERE}/scalewall_pilot_vs_concept_v1.png"); print(json.dumps(res, indent=1))
