#!/usr/bin/env python3
"""Batch 1: portrait (512x512, 4 px transparent edge) and card (512x720) candidates for all eight Beasts from the selected concepts (0 credits).
Portrait is cropped from the full-resolution cleaned cut-out (no upscaling). Card backgrounds are PLACEHOLDERS (ART proposed battle_bg concepts / procedural cave) until the habitat backdrops exist.
Never writes to client/."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scalewall")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
import make_production_battler as mp
from make_battlers import SRC, SEL, ROOT, HERE
SRC = dict(SRC); SRC[6] = None
BGDIR = f"{ROOT}/documentation/art/concepts/battle_bg"; HAB = {1: "forest", 2: "forest", 3: "forest", 4: "river", 5: "river", 6: "cave", 7: "cave", 8: "forest"}
# portrait box as fractions (x0, y0, x1, y1) of the cleaned silhouette bbox: head and upper body, facing right
BOX = {1: (0.30, 0.00, 1.00, 0.52), 2: (0.40, 0.00, 1.00, 0.80), 3: (0.00, 0.00, 1.00, 0.60), 4: (0.40, 0.00, 1.00, 0.62), 5: (0.50, 0.00, 1.00, 0.50), 6: (0.55, 0.08, 1.00, 0.85), 7: (0.28, 0.00, 1.00, 0.80), 8: (0.00, 0.00, 1.00, 0.62)}
def cleaned(n):
    p = f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3/refined_A_face2.png" if n == 6 else f"{SEL}/{SRC[n]}.png"
    im = Image.open(p).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()); rgb, a = mp.stage_alpha(im)
    ys, xs = np.nonzero(a > 0.02); return rgb[ys.min():ys.max()+1, xs.min():xs.max()+1], a[ys.min():ys.max()+1, xs.min():xs.max()+1]
def to_img(rgb, a): return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), np.round(a*255).astype(np.uint8)]), "RGBA")
def clean_alpha(img):
    a = np.array(img.getchannel("A")); a[a < 8] = 0; l, k = ndi.label(a > 0); s = ndi.sum(a > 0, l, range(1, k+1)); a[~np.isin(l, [i+1 for i, v in enumerate(s) if v >= 60])] = 0; img.putalpha(Image.fromarray(a)); return img
def resize_p(rgb, a, w, h):
    pm = rgb*a[..., None]; ch = [np.array(Image.fromarray(pm[..., c].astype(np.float32)).resize((w, h), Image.LANCZOS)) for c in range(3)]; ar = np.clip(np.array(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.LANCZOS)), 0, 1)
    return np.clip(np.stack(ch, -1)/np.maximum(ar[..., None], 1e-4), 0, 255), ar
def portrait(n, rgb, a):
    H, W = a.shape; x0, y0, x1, y1 = BOX[n]; r = rgb[int(y0*H):int(y1*H), int(x0*W):int(x1*W)]; q = a[int(y0*H):int(y1*H), int(x0*W):int(x1*W)]
    fw = max(8, int(0.07*max(q.shape))); q = q.copy(); t = np.clip(np.arange(fw)/fw, 0, 1); t = t*t*(3-2*t)   # soft fade where the crop cuts through the body (left and bottom), not a hard slice
    if x0 > 0: q[:, :fw] *= t[None, :]
    if y1 < 1: q[-fw:, :] *= t[::-1][:, None]
    side = max(q.shape); sq_rgb = np.zeros((side, side, 3), np.float32); sq_a = np.zeros((side, side), np.float32); ox = (side-q.shape[1])//2; sq_rgb[:q.shape[0], ox:ox+q.shape[1]] = r; sq_a[:q.shape[0], ox:ox+q.shape[1]] = q
    r2, a2 = resize_p(sq_rgb, sq_a, 504, 504); a8 = np.round(a2*255).astype(np.uint8); a8[a8 < 8] = 0
    out = np.zeros((512, 512, 4), np.uint8); out[4:508, 4:508, :3] = np.round(r2).astype(np.uint8); out[4:508, 4:508, 3] = a8; out[out[..., 3] == 0, :3] = 0; return Image.fromarray(out, "RGBA"), side
def cave_bg():
    y = np.linspace(0, 1, 720)[:, None]; x = np.linspace(-1, 1, 512)[None, :]; base = np.zeros((720, 512, 3), np.float32)
    base[..., 0] = 26 + 22*(1-y) + 0*x; base[..., 1] = 34 + 30*(1-y); base[..., 2] = 40 + 34*(1-y); v = 1 - 0.35*(x**2)
    rng = np.random.default_rng(6); n = ndi.gaussian_filter(rng.normal(0, 1, (720, 512)), 6)*7
    return Image.fromarray(np.clip(base*v[..., None] + n[..., None], 0, 255).astype(np.uint8), "RGB").convert("RGBA")
def card(n, rgb, a):
    hab = HAB[n]
    if hab == "cave": bg = cave_bg()
    else:
        g = Image.open(f"{BGDIR}/battle_bg_concept_{'a' if hab == 'forest' else 'b'}.png").convert("RGBA"); gw, gh = g.size; cw = int(gh*512/720); bg = g.crop(((gw-cw)//2, 0, (gw-cw)//2+cw, gh)).resize((512, 720), Image.LANCZOS)
    H, W = a.shape; sc = min(470/H, 480/W); w, h = round(W*sc), round(H*sc); r2, a2 = resize_p(rgb, a, w, h); cb = to_img(r2, a2); cb = clean_alpha(cb)
    ax = (512-w)//2; ay = 40 + (470-h) + 10; sh = np.zeros((720, 512), np.uint8); sh[ay+h-14:ay+h+14, ax+w//8:ax+w*7//8] = 110
    sl = Image.new("RGBA", (512, 720), (0, 0, 0, 0)); sl.putalpha(Image.fromarray(sh, "L").filter(ImageFilter.GaussianBlur(10))); bg.alpha_composite(sl); bg.alpha_composite(cb, (ax, ay)); return bg
if __name__ == "__main__":
    rep = []
    for n in range(1, 9):
        bid = f"beast_ph_0{n}"; d = f"{HERE}/{bid}"; os.makedirs(d, exist_ok=True); rgb, a = cleaned(n)
        p, side = portrait(n, rgb, a); p.save(f"{d}/{bid}__portrait_v2.png", optimize=True); c = card(n, rgb, a); c.save(f"{d}/{bid}__card_v2.png", optimize=True)
        pa = np.array(p.getchannel("A")); rep.append(dict(beast=bid, portrait=[512, 512], card=[512, 720], portrait_source_crop_px=side, portrait_upscale=round(504/side, 2), portrait_border4_transparent=bool((pa[:4] == 0).all() and (pa[-4:] == 0).all() and (pa[:, :4] == 0).all() and (pa[:, -4:] == 0).all()), card_habitat_placeholder=HAB[n]))
        print(rep[-1])
    json.dump(rep, open(f"{HERE}/batch1_portrait_card_checks_v1.json", "w"), indent=1)
