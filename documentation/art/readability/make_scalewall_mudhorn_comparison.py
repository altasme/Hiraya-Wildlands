#!/usr/bin/env python3
"""Scalewall vs Mudhorn controlled comparison (H-ART-0087). 0 credits, approved assets read-only.
Usage: make_scalewall_mudhorn_comparison.py [path/to/scalewall_candidate.png]
The candidate must be an INDIVIDUAL full-size image of the proposed Scalewall (RGBA, or a plain background that is removed by border flood fill),
right-facing like the approved battlers. Without it only the approved baseline is produced and the candidate column says so."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
F = ImageFont.load_default(); BG = "#F5F3EA"
def approved(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
def load_candidate(p):
    im = Image.open(p).convert("RGBA"); a = np.array(im)
    if (a[..., 3] < 250).mean() < 0.02:   # no real alpha: remove a plain background
        rgb = a[..., :3].astype(int); edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]); bgc = np.median(edge, 0)
        near = np.abs(rgb - bgc).sum(2) < 60; lab, n = ndi.label(near)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        fg = ~np.isin(lab, list(border)); fg = ndi.binary_fill_holes(ndi.binary_opening(fg))
        a[..., 3] = (ndi.gaussian_filter(fg.astype(float), 0.8) * 255).astype(np.uint8); im = Image.fromarray(a, "RGBA")
    return im
def crop(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
def mask(im): return np.array(im.getchannel("A")) > 100
def at64(im):
    s = 64 / max(im.size); sm = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    m = np.array(sm.getchannel("A")) > 100; c = np.zeros((64, 64), bool); oy, ox = (64 - m.shape[0]) // 2, (64 - m.shape[1]) // 2; c[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m
    return sm, c
def iou(A, B): return float((A & B).sum() / max(1, (A | B).sum()))
def to_scale(im, height):   # same size class (M = 436 px high battler): scale to the same height, keep aspect
    s = height / im.height; return im.resize((max(1, round(im.width * s)), height), Image.LANCZOS)
def aligned_iou(a, b, shifts=range(-60, 61, 4)):
    """True relative scale, ground-aligned (bottoms), best horizontal shift (does not favour either alignment). Returns (centred, best)."""
    ma, mb = mask(a), mask(b); W = max(ma.shape[1], mb.shape[1]) + 140; H = max(ma.shape[0], mb.shape[0])
    def place(m, dx):
        c = np.zeros((H, W), bool); ox = (W - m.shape[1]) // 2 + dx; oy = H - m.shape[0]; c[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m; return c
    A = place(ma, 0); cen = iou(A, place(mb, 0)); best = max(iou(A, place(mb, dx)) for dx in shifts); return cen, best
def view(im64, mode, size=128):
    box = Image.new("RGBA", (size, size), "#CFD8CB" if mode == "c" else "#808080" if mode == "g" else "white")
    big = im64.resize((im64.width * 2, im64.height * 2), Image.NEAREST); pos = ((size - big.width) // 2, (size - big.height) // 2)
    if mode == "s": box.paste(Image.new("RGBA", big.size, "black"), pos, big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
    else:
        box.alpha_composite(big, pos)
        if mode == "g": box = box.convert("L").convert("RGBA")
    return box.convert("RGB")
mud = crop(approved(2)); sca = crop(approved(6)); cand = None
if len(sys.argv) > 1 and os.path.exists(sys.argv[1]): cand = crop(load_candidate(sys.argv[1]))
res = {"candidate_provided": cand is not None}
sets = [("Mudhorn (approved)", mud), ("Scalewall (approved)", sca)] + ([("Scalewall (proposed)", cand)] if cand else [])
th = {n: at64(im) for n, im in sets}
def pair(n, a, b):
    s64 = iou(th[a][1], th[b][1]); h = 436; cen, best = aligned_iou(to_scale(dict(sets)[a], h), to_scale(dict(sets)[b], h))
    res[n] = dict(iou_64px_normalised=round(s64, 3), iou_true_scale_ground_aligned_centred=round(cen, 3), iou_true_scale_ground_aligned_best_shift=round(best, 3))
pair("Mudhorn_vs_Scalewall_approved", "Mudhorn (approved)", "Scalewall (approved)")
if cand: pair("Mudhorn_vs_Scalewall_proposed", "Mudhorn (approved)", "Scalewall (proposed)"); pair("Scalewall_proposed_vs_approved", "Scalewall (approved)", "Scalewall (proposed)")
res["sizes_px"] = {n: list(im.size) for n, im in sets}
json.dump(res, open(f"{HERE}/scalewall_mudhorn_comparison_v1.json", "w"), indent=1)
cols = len(sets) + 1; W = 150 + cols * 140 + 160; H = 40 + 3 * 134 + 150; sh = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(sh)
d.text((10, 8), "Scalewall vs Mudhorn, 64 px (longest side), 2x nearest-neighbour. Candidate = individual full-size image; none supplied" if not cand else "Scalewall vs Mudhorn, 64 px (longest side), 2x nearest-neighbour. Proposed Scalewall = individual full-size image", fill="black", font=F)
for k, (n, _) in enumerate(sets): d.text((160 + k * 140, 24), n, fill="black", font=F)
d.text((160 + len(sets) * 140, 24), "overlap (true scale)", fill="black", font=F)
for r, (lab_, mode) in enumerate((("Colour", "c"), ("Silhouette", "s"), ("Greyscale", "g"))):
    y = 40 + r * 134; d.text((8, y + 56), lab_, fill="black", font=F)
    for k, (n, _) in enumerate(sets): sh.paste(view(th[n][0], mode), (150 + k * 140, y))
# overlap overlay at true relative scale: Mudhorn red, Scalewall (candidate if given else approved) blue, overlap black
tgt = ("Scalewall (proposed)", cand) if cand else ("Scalewall (approved)", sca)
a_, b_ = to_scale(mud, 436), to_scale(tgt[1], 436); ma, mb = mask(a_), mask(b_); Wd = max(ma.shape[1], mb.shape[1]); Hd = 436
ov = np.full((Hd, Wd, 3), 255, np.uint8)
def put(m): c = np.zeros((Hd, Wd), bool); ox = (Wd - m.shape[1]) // 2; c[Hd - m.shape[0]:, ox:ox + m.shape[1]] = m; return c
A, B = put(ma), put(mb); ov[A & ~B] = (220, 70, 70); ov[B & ~A] = (60, 100, 220); ov[A & B] = (40, 40, 40)
ovim = Image.fromarray(ov).resize((130, round(130 * Hd / Wd))); sh.paste(ovim, (150 + len(sets) * 140, 40 + 20))
d.text((150 + len(sets) * 140, 40 + 20 + ovim.height + 6), f"red Mudhorn, blue {tgt[0]}", fill="black", font=F)
y = 40 + 3 * 134 + 8
for key in [k for k in res if k.startswith("Mudhorn_vs") or k.startswith("Scalewall_proposed")]:
    v = res[key]; d.text((8, y), f"{key}: 64px {v['iou_64px_normalised']}, true scale centred {v['iou_true_scale_ground_aligned_centred']}, best shift {v['iou_true_scale_ground_aligned_best_shift']}", fill="black", font=F); y += 16
if not cand: d.text((8, y + 6), "Proposed Scalewall: NOT PRODUCED (no individual image supplied; no credits authorised). Baseline only.", fill="#A00000", font=F)
sh.save(f"{HERE}/scalewall_mudhorn_comparison_v1.png"); print(json.dumps(res, indent=1))
