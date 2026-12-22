#!/usr/bin/env python3
"""Body height vs silhouette height (0 credits, read-only). Body = torso mass: the alpha mask opened with a disc of 9 % of silhouette height removes tails, stacks, antlers, crests and thin limbs;
body height = vertical extent of the opened mask's largest part (feet row to top of that mass). ART's operational proxy for the director's 'body height, not tail or decoration' rule; NOT a ruled definition."""
import sys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def measure(im, frac=0.09):
    if im.height > 300: im = im.resize((max(1, round(im.width*300/im.height)), 300), Image.LANCZOS)   # speed; shares are ratios, heights are then in 300 px units
    a = np.array(im.getchannel("A")) > 100; ys, xs = np.nonzero(a); a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]; H, W = a.shape
    r = max(3, int(H*frac)); yy, xx = np.ogrid[-r:r+1, -r:r+1]; disc = (xx**2 + yy**2) <= r*r
    o = ndi.binary_opening(np.pad(a, r), structure=disc)[r:-r, r:-r]; lab, n = ndi.label(o)
    if n == 0: return dict(silhouette_h=H, body_h=None)
    sz = ndi.sum(o, lab, range(1, n+1)); m = lab == (1+int(np.argmax(sz))); by = np.nonzero(m.any(1))[0]
    return dict(silhouette_h=int(H), silhouette_w=int(W), body_h=int(by.max()-by.min()+1), body_share=round(float((by.max()-by.min()+1)/H), 3), body_area_share=round(float(m.sum()/a.sum()), 3))
if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    out = {}
    for i in range(1, 9): out[f"beast_ph_0{i}"] = measure(Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA"))
    out["scalewall_face2_concept"] = measure(Image.open(f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3/refined_A_face2.png").convert("RGBA"))
    for k, v in out.items(): print(k, v)
    json.dump(out, open(f"{os.path.dirname(__file__)}/body_height_measure_v1.json", "w"), indent=1)
