#!/usr/bin/env python3
"""ART local refinement (0 credits, non-generative; H-ART-0070): Sprigdeer ground/background contrast and Sparkeel gold/electric accents at Back-row scale.
Silhouette/alpha is NOT changed (all edits are colour/value inside the existing alpha). Inputs enh_01.png, enh_05.png (v1) -> outputs enh_01_r1.png, enh_05_r1.png."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def rgb2hsv(a):
    import colorsys
    mx = a.max(-1); mn = a.min(-1); d = mx - mn; h = np.zeros_like(mx)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = d > 1e-6
    h[m & (mx == r)] = (((g - b)[m & (mx == r)] / d[m & (mx == r)]) % 6) / 6
    h[m & (mx == g)] = (((b - r)[m & (mx == g)] / d[m & (mx == g)]) + 2) / 6
    h[m & (mx == b)] = (((r - g)[m & (mx == b)] / d[m & (mx == b)]) + 4) / 6
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); return h, s, mx
def edge_dist(al, n=12):
    return ndi.distance_transform_edt(al > .5)
def sprigdeer(src, dst):
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32) / 255; rgb = im[..., :3].copy(); al = im[..., 3]
    h, s, v = rgb2hsv(rgb)
    coat = (h > .03) & (h < .13) & (s > .25) & (v > .35)                  # tan/brown coat and legs (orange-brown hues), not leaves (green) or cream chest (low s)
    w = ndi.gaussian_filter(coat.astype(np.float32), 2.0)
    out = rgb * (1 - w[..., None] * .30)                                   # value down about 30 % on the coat -> clear lightness gap from the mid-value green ground
    mx = out.mean(-1, keepdims=True); out = mx + (out - mx) * (1 + .22 * w[..., None])   # keep the hue identity: slight saturation lift
    d = edge_dist(al); rim = np.clip(1 - d / 5.0, 0, 1) * (al > .5)        # 5 px inner rim (cutout px) darker, warm-brown, applies to leaves, coat and chest alike
    rimc = np.array([.20, .12, .07]); out = out * (1 - .55 * rim[..., None]) + rimc * .55 * rim[..., None] * .5 + out * 0
    out = np.clip(out, 0, 1); Image.fromarray((np.dstack([out, al]) * 255).astype(np.uint8), "RGBA").save(dst)
def sparkeel(src, dst):
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32) / 255; rgb = im[..., :3].copy(); al = im[..., 3]
    h, s, v = rgb2hsv(rgb); lum = rgb @ np.array([.299, .587, .114], np.float32)
    body = ndi.gaussian_filter(lum, 14)
    gold = (h > .08) & (h < .16) & (s > .22) & (v > .62)                  # pale-gold accent
    white = (lum - body > .12) & (s < .35) & (lum > .62)                  # white-blue electric lines (brighter than local body)
    acc = (gold | white) & (al > .5)
    acc = ndi.binary_closing(acc, iterations=1)
    halo = ndi.gaussian_filter(ndi.binary_dilation(acc, iterations=9).astype(np.float32), 5.0) * (al > .5)
    out = rgb.copy()
    out = out * (1 - .08 * (al[..., None]))                                # base body 8 % darker: lifts the accents and separates body from the grey-green ground
    goldc = np.array([.96, .78, .38]); elec = np.array([.86, .96, 1.0])
    gmask = ndi.gaussian_filter(ndi.binary_dilation(gold & (al > .5), iterations=2).astype(np.float32), 1.2)
    emask = ndi.gaussian_filter(ndi.binary_dilation(white & (al > .5), iterations=3).astype(np.float32), 1.2)
    out = out * (1 - .55 * emask[..., None]) + (np.clip(out * 1.5 + .25, 0, 1) * .5 + elec * .5) * .55 * emask[..., None]
    out = out * (1 - .50 * gmask[..., None]) + (np.clip(out * 1.25 + .06, 0, 1) * .45 + goldc * .55) * .50 * gmask[..., None]
    out += halo[..., None] * np.array([.10, .16, .22]) * .6                 # soft cool glow, inside the silhouette only
    d = edge_dist(al); rim = np.clip(1 - d / 4.0, 0, 1) * (al > .5)
    out = out * (1 - .35 * rim[..., None]) + np.array([.06, .08, .12]) * .35 * rim[..., None]
    out = np.clip(out, 0, 1); Image.fromarray((np.dstack([out, al]) * 255).astype(np.uint8), "RGBA").save(dst)
if __name__ == "__main__":
    sprigdeer("enh_01.png", "enh_01_r1.png"); sparkeel("enh_05.png", "enh_05_r1.png"); print("ok")
