#!/usr/bin/env python3
"""ART: Terra ground-ring texture `vfx_ringground.png` (H-ART-0054). Grey + alpha, NOT pure white: the dark outer band and
bright rim survive a tint (modulate multiplies), so the ring keeps an outline on light AND dark battlefields.
Use NORMAL blend (not additive: additive vanishes on light grounds). Run from repo root. 0 credits."""
import os, random
import numpy as np
from PIL import Image
random.seed(11); np.random.seed(11)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vfx", "textures", "vfx_ringground.png")
N = 256
y, x = np.mgrid[0:N, 0:N].astype(float); x = (x - N / 2 + .5) / (N / 2); y = (y - N / 2 + .5) / (N / 2)
r = np.hypot(x, y); th = np.arctan2(y, x)
def band(a, b, soft=0.025):   # 1 between a..b, soft edges
    return np.clip((r - a) / soft, 0, 1) * np.clip((b - r) / soft, 0, 1)
wob = 1 + 0.012 * np.sin(th * 5 + 1.3) + 0.012 * np.sin(th * 11)   # slightly uneven, earthy
rw = r / wob
def bandw(a, b, soft=0.025): return np.clip((rw - a) / soft, 0, 1) * np.clip((b - rw) / soft, 0, 1)
outline = bandw(0.80, 0.90)            # dark outer band
rim = bandw(0.64, 0.80)                # bright rim
inner = np.clip((0.64 - rw) / 0.64, 0, 1) ** 0.8 * (rw < 0.66) * 0.30   # faint shockwave disc, brightest toward the rim
# rock chips: short irregular fragments just outside the outline
chips = np.zeros_like(r)
for k in range(16):
    a = k / 16 * 2 * np.pi + random.uniform(-.12, .12); d = random.uniform(0.93, 0.97); w = random.uniform(0.045, 0.085)
    ang = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi)
    chips = np.maximum(chips, ((ang < w / 2.2) & (rw > d - 0.03) & (rw < d + random.uniform(0.01, 0.035))).astype(float))
# cracks: a few dark lines crossing the rim
cracks = np.zeros_like(r)
for k in range(7):
    a = k / 7 * 2 * np.pi + random.uniform(-.2, .2); ang = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi)
    cracks = np.maximum(cracks, (ang < 0.012) * ((rw > 0.64) & (rw < 0.80)))
rgb = np.zeros((N, N)); al = np.zeros((N, N))
# layers: outline (dark 50), chips (dark 60), inner (light 235), rim (white), cracks (dark 90)
def over(v, a):
    global rgb, al
    rgb = np.where(a > 0, (v * a + rgb * al * (1 - a)) / np.maximum(a + al * (1 - a), 1e-6), rgb); al = a + al * (1 - a)
over(50, np.clip(outline * 0.95, 0, 1)); over(60, chips * 0.9); over(235, np.clip(inner, 0, 1)); over(255, rim); over(90, cracks * 0.55 * rim)
out = np.zeros((N, N, 4), np.uint8); out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)[..., None]; out[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8)
out[:4] = 0; out[-4:] = 0; out[:, :4] = 0; out[:, -4:] = 0
Image.fromarray(out, "RGBA").save(OUT); print("wrote", OUT)
