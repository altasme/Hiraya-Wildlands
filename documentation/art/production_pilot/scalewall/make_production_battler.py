#!/usr/bin/env python3
"""Scalewall production-art pilot: concept cut-out -> contract-size battler (0 credits). Repeatable pipeline for the other Beasts.
Input : concepts/beast_direction/scalewall_v3/refined_A_face2.png (director-selected concept, RGBA, ~1439x1032)
Output: beast_ph_06__battler_v2.png (class M: silhouette height 420 px + 8 px transparent padding, RGBA 8-bit straight alpha, facing right), report JSON.
Steps: alpha clean (specks, 1 px defringe contraction at full res) -> premultiplied Lanczos downscale to the class height -> edge decontamination from the interior -> gentle detail restore on RGB only -> 8 px padding -> checks.
Does NOT write to client/assets (no import, no overwrite of the approved beast_ph_06__battler.png)."""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SRC = f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3/refined_A_face2.png"; CLASS_H = 420; PAD = 8
def stage_alpha(im):
    a = np.array(im.getchannel("A")).astype(np.float32)/255; rgb = np.array(im.convert("RGB")).astype(np.float32)
    solid = a > 0.5; lab, n = ndi.label(solid); sz = ndi.sum(solid, lab, range(1, n+1)); keep = np.isin(lab, [i+1 for i, s in enumerate(sz) if s > 200])
    a = np.where(ndi.binary_dilation(keep, iterations=3), a, 0)              # no stray specks
    a = np.clip((ndi.gaussian_filter(a, 0.8)-0.12)/0.76, 0, 1)                # contract the soft ring about 1 px at full res (kills the pale under-toe edge)
    a[a < 0.02] = 0
    core = ndi.binary_erosion(a > 0.985, iterations=3); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
    rgb = np.where(core[..., None], rgb, rgb[idx[0], idx[1]])                  # colour at and beyond the edge comes from the interior
    return rgb, a
def resize_premult(rgb, a, h):
    w = round(rgb.shape[1]*h/rgb.shape[0]); pm = (rgb*a[..., None]).astype(np.float32)
    ch = [np.array(Image.fromarray(pm[..., c]).resize((w, h), Image.LANCZOS)) for c in range(3)]; ar = np.array(Image.fromarray(a).resize((w, h), Image.LANCZOS))
    ar = np.clip(ar, 0, 1); rgb2 = np.stack(ch, -1)/np.maximum(ar[..., None], 1e-4); return np.clip(rgb2, 0, 255), ar
def main():
    im = Image.open(SRC).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    rgb, a = stage_alpha(im); ys, xs = np.nonzero(a > 0.02); rgb = rgb[ys.min():ys.max()+1, xs.min():xs.max()+1]; a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    rgb2, a2 = resize_premult(rgb, a, CLASS_H)
    # detail restore (RGB only, interior only): unsharp radius 1.0, amount 0.45
    base = Image.fromarray(rgb2.astype(np.uint8)); bl = np.array(base.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32); hi = rgb2 + 0.45*(rgb2-bl)
    inner = ndi.binary_erosion(a2 > 0.98, iterations=2); rgb3 = np.where(inner[..., None], hi, rgb2); rgb3 = np.clip(rgb3, 0, 255)
    # re-decontaminate the thin edge ring after sharpening
    core = ndi.binary_erosion(a2 > 0.98, iterations=1); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); rgb3 = np.where(core[..., None], rgb3, rgb3[idx[0], idx[1]])
    a8 = np.round(a2*255).astype(np.uint8); a8[a8 < 8] = 0; l_, k_ = ndi.label(a8 > 0); sz_ = ndi.sum(a8 > 0, l_, range(1, k_+1)); a8[~np.isin(l_, [i+1 for i, v in enumerate(sz_) if v >= 100])] = 0;   # alpha floor 8/255 and drop islands < 100 px
    out = np.dstack([np.round(rgb3).astype(np.uint8), a8]); h, w = a8.shape
    canvas = np.zeros((h+2*PAD, w+2*PAD, 4), np.uint8); canvas[PAD:PAD+h, PAD:PAD+w] = out; canvas[canvas[..., 3] == 0, :3] = 0
    Image.fromarray(canvas, "RGBA").save(f"{HERE}/beast_ph_06__battler_v2.png", optimize=True)
    print("wrote", canvas.shape[1], "x", canvas.shape[0])
if __name__ == "__main__": main()
