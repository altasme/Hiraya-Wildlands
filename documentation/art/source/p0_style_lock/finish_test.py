#!/usr/bin/env python3
"""Zero-credit painted-finish test (ART). Deterministic Kuwahara painterly filter + brush-direction noise + paper grain on EXISTING cut sprites (R2 home, tree).
Output: documentation/art/overworld/p0_style_lock/finish_test_before_after.png (gameplay scale 1.7647x of logical, crops at 100%)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = ROOT + "/documentation/art/overworld/p0_style_lock"; K = 1920 / 1088
def kuwahara(img, r):
    f = img.astype(np.float32); g = f.mean(2); k = r + 1; res = np.zeros_like(f); best = np.full(g.shape, 1e18, np.float32)
    def box(a, x0, y0):   # mean over window offset
        M = np.float32([[1, 0, x0], [0, 1, y0]]); return cv2.warpAffine(cv2.blur(a, (k, k)), M, (a.shape[1], a.shape[0]), borderMode=cv2.BORDER_REFLECT)
    for dx, dy in ((-r // 2, -r // 2), (r // 2, -r // 2), (-r // 2, r // 2), (r // 2, r // 2)):
        m = np.stack([box(f[..., c], dx, dy) for c in range(3)], 2); m2 = box(g * g, dx, dy); mg = box(g, dx, dy); v = m2 - mg * mg
        sel = v < best; best = np.where(sel, v, best); res = np.where(sel[..., None], m, res)
    return res
def paint(rgba, seed=3, r=5, brush=0.07, grain=0.035):
    rgb = rgba[..., :3]; a = rgba[..., 3:]; kw = kuwahara(rgb, r)
    rng = np.random.default_rng(seed); n = rng.standard_normal(rgb.shape[:2]).astype(np.float32)
    s = cv2.GaussianBlur(n, (0, 0), 1.2); ang = cv2.GaussianBlur(n, (0, 0), 14)
    st = cv2.GaussianBlur(cv2.warpAffine(s, cv2.getRotationMatrix2D((rgb.shape[1] / 2, rgb.shape[0] / 2), 28, 1), (rgb.shape[1], rgb.shape[0])), (9, 1), 0)   # directional streaks
    st = st / (st.std() + 1e-6); gr = n / (n.std() + 1e-6)
    out = kw * (1 + brush * st[..., None] + grain * gr[..., None])
    # keep crisp key edges: blend 25% of the original back for detail (windows, door frame)
    out = out * 0.78 + rgb.astype(np.float32) * 0.22
    return np.dstack([np.clip(out, 0, 255), a]).astype(np.uint8)
def load(n): return np.asarray(Image.open(f"{HERE}/cut/p0_{n}.png").convert("RGBA"))
font = ImageFont.load_default(); panels = []
for n, h_log, crop in (("home", 494, (120, 520, 560, 480)), ("tree", 403, (40, 80, 520, 400))):
    src = load(n); new = paint(src); s = h_log * K / src.shape[0]
    sz = (round(src.shape[1] * s), round(src.shape[0] * s))
    A = Image.fromarray(src).resize(sz, Image.LANCZOS); B = Image.fromarray(new).resize(sz, Image.LANCZOS); Image.fromarray(new).save(f"{HERE}/cut/p0_{n}_painted_finish_test.png")
    x, y, w, hh = crop; x = min(x, sz[0] - 10); w = min(w, sz[0] - x); hh = min(hh, sz[1] - y)
    for im, lab in ((A, "current"), (B, "zero-credit painted-finish pass")):
        bg = Image.new("RGBA", (w, hh + 18), (205, 214, 190, 255)); c = im.crop((x, y, x + w, y + hh)); bg.alpha_composite(c, (0, 18)); ImageDraw.Draw(bg).text((4, 3), f"{n}: {lab} (100% of the gameplay-scale 1920x1080 view)", fill=(0, 0, 0, 255), font=font); panels.append(bg)
W = max(p.width for p in panels[:2]) + max(p.width for p in panels[2:]); 
sheet = Image.new("RGB", (max(panels[0].width * 2, panels[2].width * 2), panels[0].height + panels[2].height), (255, 255, 255))
sheet.paste(panels[0].convert("RGB"), (0, 0)); sheet.paste(panels[1].convert("RGB"), (panels[0].width, 0)); sheet.paste(panels[2].convert("RGB"), (0, panels[0].height)); sheet.paste(panels[3].convert("RGB"), (panels[2].width, panels[0].height))
sheet.save(f"{OUT}/finish_test_before_after.png", optimize=True); print(sheet.size)
