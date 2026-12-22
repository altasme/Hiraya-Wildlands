#!/usr/bin/env python3
"""Batch 1: the seven remaining Beasts, selected concept -> contract-size battler candidate (0 credits). Uses the Scalewall pilot functions.
Output: batch1/beast_ph_0N/beast_ph_0N__battler_v2.png (+ checks JSON). Never writes to client/."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scalewall"))
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
import make_production_battler as mp
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SEL = f"{ROOT}/documentation/art/concepts/beast_direction/phase2/selected"
SRC = {1: "beast_ph_01__concept_selected_a", 2: "beast_ph_02__concept_selected_a", 3: "beast_ph_03__concept_selected_expr", 4: "beast_ph_04__concept_selected_expr", 5: "beast_ph_05__concept_selected_expr", 7: "beast_ph_07__concept_selected_expr", 8: "beast_ph_08__concept_selected_a"}
CLS = {1: 360, 2: 420, 3: 420, 4: 360, 5: 420, 6: 420, 7: 480, 8: 480}
def build(n, tint_kill=False):
    bid = f"beast_ph_0{n}"; im = Image.open(f"{SEL}/{SRC[n]}.png").convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    rgb, a = mp.stage_alpha(im); ys, xs = np.nonzero(a > 0.02); rgb = rgb[ys.min():ys.max()+1, xs.min():xs.max()+1]; a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    H = CLS[n]; rgb2, a2 = mp.resize_premult(rgb, a, H)
    bl = np.array(Image.fromarray(np.clip(rgb2, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32); hi = rgb2 + 0.35*(rgb2-bl)
    inner = ndi.binary_erosion(a2 > 0.98, iterations=2); rgb3 = np.clip(np.where(inner[..., None], hi, rgb2), 0, 255)
    core = ndi.binary_erosion(a2 > 0.98, iterations=1); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); rgb3 = np.where(core[..., None], rgb3, rgb3[idx[0], idx[1]])
    a8 = np.round(a2*255).astype(np.uint8); a8[a8 < 8] = 0; l_, k_ = ndi.label(a8 > 0); sz_ = ndi.sum(a8 > 0, l_, range(1, k_+1)); a8[~np.isin(l_, [i+1 for i, v in enumerate(sz_) if v >= 100])] = 0
    out = np.dstack([np.round(rgb3).astype(np.uint8), a8]); h, w = a8.shape; P = 8
    cv = np.zeros((h+2*P, w+2*P, 4), np.uint8); cv[P:P+h, P:P+w] = out; cv[cv[..., 3] == 0, :3] = 0
    d = f"{HERE}/{bid}"; os.makedirs(d, exist_ok=True); Image.fromarray(cv, "RGBA").save(f"{d}/{bid}__battler_v2.png", optimize=True)
    A = cv[..., 3]; yy, xx = np.nonzero(A > 0); lab, nc = ndi.label(A > 0)
    r = dict(beast=bid, source=SRC[n], size=[cv.shape[1], cv.shape[0]], silhouette_h=int(yy.max()-yy.min()+1), class_h=H, components=int(nc), min_alpha=int(A[A > 0].min()),
             border8_transparent=bool((A[:8] == 0).all() and (A[-8:] == 0).all() and (A[:, :8] == 0).all() and (A[:, -8:] == 0).all()),
             magenta_tint_edge_px=int(((A > 0) & (A < 255) & (cv[..., 0].astype(int) > cv[..., 1]+35) & (cv[..., 2].astype(int) > cv[..., 1]+35)).sum()), bytes=os.path.getsize(f"{d}/{bid}__battler_v2.png"))
    return r
if __name__ == "__main__":
    res = [build(n) for n in SRC]; json.dump(res, open(f"{HERE}/batch1_battler_checks_v1.json", "w"), indent=1)
    for r in res: print(r)
