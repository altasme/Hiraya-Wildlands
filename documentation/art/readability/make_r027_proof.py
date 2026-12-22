#!/usr/bin/env python3
"""R-ART-027 proof (H-ART-0091). 0 credits, approved assets read-only. DES ruling (D-DES-046, director-approved): B-3 = every Beast distinguishable at the 64 px proxy by
silhouette PLUS value (greyscale) contrast and material; element from the UI cue, not body hue; overlap number is information only (no pass/fail); a 3-tester human reader test decides.
Outputs: r027_pair_evidence_sheet_v1.png, r027_all_pairs_v1.json, r027_reader_test/ (pack, NOT conducted)."""
import os, json, random, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
F = ImageFont.load_default(); BG = "#F5F3EA"
BEAST = {1: "Sprigdeer", 2: "Mudhorn", 3: "Hoodfang", 4: "Sailback", 5: "Sparkeel", 6: "Scalewall", 7: "Glimmerbat", 8: "Stinkbloom"}
def appr(i):
    im = Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA"); return im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
V2 = Image.open(f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v2/beast_ph_06__battler_v2_candidate.png").convert("RGBA")
IM = {i: appr(i) for i in BEAST}; IM["6v2"] = V2
NAME = dict(BEAST); NAME["6v2"] = "Scalewall v2 ref"
def at64(im):
    s = 64 / max(im.size); return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
def canvas64(sm):   # centred on a 64x64 canvas: returns (mask, grey, rgb)
    m = np.zeros((64, 64), bool); g = np.zeros((64, 64)); c = np.zeros((64, 64, 3)); a = np.array(sm); oy, ox = (64 - a.shape[0]) // 2, (64 - a.shape[1]) // 2
    mm = a[..., 3] > 100; m[oy:oy + a.shape[0], ox:ox + a.shape[1]] = mm
    rgb = a[..., :3].astype(float); grey = rgb @ np.array([.2126, .7152, .0722])
    g[oy:oy + a.shape[0], ox:ox + a.shape[1]] = grey; c[oy:oy + a.shape[0], ox:ox + a.shape[1]] = rgb; return m, g, c
T = {k: canvas64(at64(im)) for k, im in IM.items()}
def iou(a, b): return float((a & b).sum() / max(1, (a | b).sum()))
def val_stats(k):
    m, g, _ = T[k]; v = g[m]; return dict(mean=float(v.mean()), std=float(v.std()), p10=float(np.percentile(v, 10)), p90=float(np.percentile(v, 90)))
def material_stats(k):
    """Material proxy at native resolution, inside the body mask: edge density and straight-edge share (plates) vs soft high-frequency (fur)."""
    im = IM[k]; a = np.array(im); m = ndi.binary_erosion(a[..., 3] > 200, iterations=6); g = a[..., :3].astype(float) @ np.array([.2126, .7152, .0722])
    gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0); mag = np.hypot(gx, gy)[m]; ang = np.arctan2(gy, gx)[m]
    edge = float((mag > 60).mean()); strong = mag > 60
    # share of strong edges whose direction is close to horizontal, vertical or 45 deg (constructed, straight-edged forms)
    q = np.abs(((np.degrees(ang[strong]) + 180) % 45)); q = np.minimum(q, 45 - q); straight = float((q < 8).mean()) if strong.any() else 0.0
    lap = float(ndi.laplace(g)[m].var())
    return dict(edge_density=round(edge, 3), straight_edge_share=round(straight, 3), laplacian_var=round(lap, 1), mean_grad=round(float(mag.mean()), 1))
def value_pattern_diff(a, b):
    """Mean absolute difference of 64 px greyscale over the union of the two silhouettes (0..255), background counted as mid-grey 128."""
    ma, ga, _ = T[a]; mb, gb, _ = T[b]; u = ma | mb; A = np.where(ma, ga, 128.); B = np.where(mb, gb, 128.); return float(np.abs(A - B)[u].mean())
keys = list(BEAST) + ["6v2"]
res = {"method": "64 px = longest side of the cropped battler downscaled to 64 px (image-analysis proxy, not a device size; DES R-ART-027 answer 4). Overlap is information only (no pass/fail, DES).", "values": {NAME[k]: val_stats(k) for k in keys}, "material": {NAME[k]: material_stats(k) for k in keys}}
pairs = {}
for a, b in itertools.combinations(list(BEAST), 2):
    pairs[f"{BEAST[a]}-{BEAST[b]}"] = dict(iou_64px=round(iou(T[a][0], T[b][0]), 3), value_pattern_diff=round(value_pattern_diff(a, b), 1), mean_value_diff=round(abs(val_stats(a)["mean"] - val_stats(b)["mean"]), 1), edge_density_diff=round(abs(material_stats(a)["edge_density"] - material_stats(b)["edge_density"]), 3), straight_edge_diff=round(abs(material_stats(a)["straight_edge_share"] - material_stats(b)["straight_edge_share"]), 3))
for b in (6, "6v2"):
    pairs[f"Mudhorn-{NAME[b]}"] = pairs.get("Mudhorn-Scalewall") if b == 6 else dict(iou_64px=round(iou(T[2][0], T[b][0]), 3), value_pattern_diff=round(value_pattern_diff(2, b), 1), mean_value_diff=round(abs(val_stats(2)["mean"] - val_stats(b)["mean"]), 1), edge_density_diff=round(abs(material_stats(2)["edge_density"] - material_stats(b)["edge_density"]), 3), straight_edge_diff=round(abs(material_stats(2)["straight_edge_share"] - material_stats(b)["straight_edge_share"]), 3))
res["pairs"] = pairs; allp = {k: v for k, v in pairs.items() if k.count("-") == 1 and "v2" not in k}
rank_iou = sorted(allp, key=lambda k: -allp[k]["iou_64px"]); rank_val = sorted(allp, key=lambda k: allp[k]["value_pattern_diff"])
res["mudhorn_scalewall_rank"] = {"by_overlap_most_similar_first_of_28": rank_iou.index("Mudhorn-Scalewall") + 1, "by_value_pattern_most_similar_first_of_28": rank_val.index("Mudhorn-Scalewall") + 1, "most_similar_by_overlap_top5": rank_iou[:5], "most_similar_by_value_pattern_top5": rank_val[:5]}
json.dump(res, open(f"{HERE}/r027_all_pairs_v1.json", "w"), indent=1)
# colour-vision simulation (Machado 2009, severity 1.0) of the 64 px colour thumbnails
MACH = {"protanopia": np.array([[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]]), "deuteranopia": np.array([[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]]), "tritanopia": np.array([[1.255528, -.076749, -.178779], [-.078411, .930809, .147602], [.004733, .691367, .303900]])}
def sim(k, kind):
    sm = at64(IM[k]); a = np.array(sm).astype(float) / 255; rgb = a[..., :3]; lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4); o = np.clip(lin @ MACH[kind].T, 0, 1)
    srgb = np.where(o <= .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055); out = np.dstack([srgb * 255, a[..., 3] * 255]).astype(np.uint8); return Image.fromarray(out, "RGBA")
def tile(im, mode, size=136):
    box = Image.new("RGBA", (size, size), "#CFD8CB" if mode == "c" else "#808080" if mode == "g" else "white")
    big = im.resize((im.width * 2, im.height * 2), Image.NEAREST); pos = ((size - big.width) // 2, (size - big.height) // 2)
    if mode == "s": box.paste(Image.new("RGBA", big.size, "black"), pos, big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
    else:
        box.alpha_composite(big, pos)
        if mode == "g": box = box.convert("L").convert("RGBA")
    return box.convert("RGB")
# evidence sheet: the pair (approved Mudhorn, approved Scalewall, Scalewall v2 reference)
cols = [2, 6, "6v2"]; W, H = 1180, 1010; sh = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(sh)
d.text((10, 8), "R-ART-027 pair evidence: Mudhorn vs Scalewall at the 64 px proxy (2x nearest-neighbour). ART review; the human reader test decides B-3 (not yet conducted).", fill="black", font=F)
for j, k in enumerate(cols): d.text((150 + j * 330, 26), NAME[k] + (" (approved)" if k != "6v2" else " (reference only, not final)"), fill="black", font=F)
rows = [("Colour", "c"), ("Silhouette", "s"), ("Greyscale (value)", "g")]
for r, (lab, mode) in enumerate(rows):
    y = 42 + r * 146; d.text((8, y + 60), lab, fill="black", font=F)
    for j, k in enumerate(cols): sh.paste(tile(at64(IM[k]), mode), (150 + j * 330, y))
y = 42 + 3 * 146; d.text((8, y + 40), "Colour-vision\nsimulation\n(protan, deutan,\ntritan)", fill="black", font=F)
for j, k in enumerate(cols):
    for n, kind in enumerate(MACH): sh.paste(tile(sim(k, kind), "c", 104), (150 + j * 330 + n * 108, y))
y += 118; d.text((8, y + 20), "Material close-up\n(native crop of\nthe body)", fill="black", font=F)
for j, k in enumerate(cols):
    im = IM[k]; w, h = im.size; c = im.crop((int(w * .30), int(h * .22), int(w * .30) + 200, int(h * .22) + 200)); bgp = Image.new("RGBA", c.size, "#CFD8CB"); bgp.alpha_composite(c); sh.paste(bgp.convert("RGB").resize((150, 150)), (150 + j * 330, y))
y += 168; d.text((10, y), "Measured at 64 px (value in 0..255, edge figures at native size inside the body):", fill="black", font=F)
hdr = f"{'':26s}{'mean value':>11s}{'value std':>11s}{'edge density':>14s}{'straight-edge share':>21s}"; d.text((10, y + 16), hdr, fill="black", font=F)
for n, k in enumerate(cols):
    v = res["values"][NAME[k]]; m = res["material"][NAME[k]]; d.text((10, y + 32 + n * 14), f"{NAME[k]:26s}{v['mean']:>11.0f}{v['std']:>11.0f}{m['edge_density']:>14.3f}{m['straight_edge_share']:>21.3f}", fill="black", font=F)
P = res["pairs"]; y += 80
for lab, key in (("Mudhorn vs Scalewall (approved)", "Mudhorn-Scalewall"), ("Mudhorn vs Scalewall v2 reference", "Mudhorn-Scalewall v2 ref")):
    p = P[key]; d.text((10, y), f"{lab}: overlap {p['iou_64px']} (information only) | value-pattern difference {p['value_pattern_diff']} | mean-value difference {p['mean_value_diff']} | straight-edge share difference {p['straight_edge_diff']}", fill="black", font=F); y += 14
rk = res["mudhorn_scalewall_rank"]; d.text((10, y + 4), f"Of the 28 approved pairs, Mudhorn-Scalewall is #{rk['by_overlap_most_similar_first_of_28']} most similar by overlap and #{rk['by_value_pattern_most_similar_first_of_28']} most similar by value pattern (1 = most similar).", fill="black", font=F)
d.text((10, y + 22), "Not claimed: B-3 pass. No human has read these images yet. 64 px is an analysis proxy (about 0.62 cm on the nominal Redmi 14C, unmeasured), not a device size.", fill="#A00000", font=F)
sh.save(f"{HERE}/r027_pair_evidence_sheet_v1.png")
# ---- reader test pack (NOT conducted) ----
RT = f"{HERE}/r027_reader_test"; os.makedirs(RT, exist_ok=True); rnd = random.Random(2701); key = {}
def test_sheet(cond, order, path):
    cells = [("approved" if (cond == "A" or k != 6) else "v2") if True else "" for k in order]
    sh = Image.new("RGB", (4 * 150 + 20, 2 * 150 + 50), "#808080"); d = ImageDraw.Draw(sh); d.text((10, 8), f"Reader test sheet {os.path.basename(path)[:-4]}: name each creature (1-8). Keep this window at 100 % zoom. Each image is 64 px on its longest side.", fill="white", font=F)
    for n, k in enumerate(order):
        im = at64(V2 if (cond == "B" and k == 6) else IM[k]); x = 10 + (n % 4) * 150; y = 40 + (n // 4) * 150; cell = Image.new("RGBA", (128, 128), (128, 128, 128, 255)); cell.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2)); sh.paste(cell.convert("RGB"), (x + 10, y + 10)); d.text((x, y + 4), str(n + 1), fill="white", font=F)
    sh.save(path)
for t in (1, 2, 3):
    conds = ["A", "B"]; rnd.shuffle(conds); key[f"tester_{t}"] = {}
    for cond in conds:
        order = list(BEAST); rnd.shuffle(order); p = f"{RT}/tester_{t}_sheet_{cond}.png"; test_sheet(cond, order, p); key[f"tester_{t}"][cond] = {str(n + 1): BEAST[k] for n, k in enumerate(order)}
    key[f"tester_{t}"]["order_of_conditions"] = conds
json.dump(key, open(f"{RT}/ANSWER_KEY_do_not_show_testers.json", "w"), indent=1)
# familiarisation sheet (names with larger images, shown before the test)
fam = Image.new("RGB", (4 * 230 + 20, 2 * 250 + 40), "#F5F3EA"); d = ImageDraw.Draw(fam); d.text((10, 8), "Familiarisation (shown first, 60 s, then removed): the eight creatures and their names.", fill="black", font=F)
for n, k in enumerate(BEAST):
    im = IM[k]; s = 200 / max(im.size); r = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS); box = Image.new("RGBA", (210, 210), "#CFD8CB"); box.alpha_composite(r, ((210 - r.width) // 2, (210 - r.height) // 2)); x = 10 + (n % 4) * 230; y = 30 + (n // 4) * 250; fam.paste(box.convert("RGB"), (x, y)); d.text((x, y + 214), BEAST[k], fill="black", font=F)
fam.save(f"{RT}/familiarisation_sheet.png")
open(f"{RT}/answer_sheet.csv", "w").write("tester,condition,position,named_species\n" + "\n".join(f"tester_{t},{c},{n},"  for t in (1, 2, 3) for c in key[f"tester_{t}"]["order_of_conditions"] for n in range(1, 9)) + "\n")
print(json.dumps({k: res[k] for k in ("mudhorn_scalewall_rank",)}, indent=1)); print({k: res["pairs"][k] for k in ("Mudhorn-Scalewall", "Mudhorn-Scalewall v2 ref")}); print(res["values"]["Mudhorn"], res["values"]["Scalewall"], res["values"]["Scalewall v2 ref"]); print(res["material"]["Mudhorn"], res["material"]["Scalewall"], res["material"]["Scalewall v2 ref"])
