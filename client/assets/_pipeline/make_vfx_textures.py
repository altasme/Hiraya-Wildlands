#!/usr/bin/env python3
"""ART procedural combat-effect textures (D-ART-014 confirmed). White/grey + alpha so ENG tints them by element accent (modulate or shader).
No image generation, 0 credits. Run from repo root: python3 client/assets/_pipeline/make_vfx_textures.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vfx", "textures")
os.makedirs(OUT, exist_ok=True)
random.seed(7); np.random.seed(7)
SS = 4
def save(a, name):   # a: float alpha 0..1 (H,W) -> white RGBA
    h, w = a.shape; rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, name)); print(name, w, h)
def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(float); return (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
def draw(w, h, fn, blur=0.0):
    im = Image.new("L", (w * SS, h * SS), 0); d = ImageDraw.Draw(im); fn(d, w * SS, h * SS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur * SS))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255
# glow: soft radial falloff
x, y = grid(256, 256); r = np.hypot(x, y); save(np.clip(1 - r, 0, 1) ** 2.2, "vfx_glow.png")
# ring: soft thin ring
save(np.exp(-((r - 0.72) / 0.1) ** 2) * np.clip(1.15 - r, 0, 1), "vfx_ring.png")
# burst: radial spiky star (impact)
th = np.arctan2(y, x); spikes = 0.45 + 0.55 * np.abs(np.cos(th * 5.5 + 0.4)) ** 3
save(np.clip((spikes - r) * 5, 0, 1) * np.clip(1.0 - r * 0.4, 0, 1), "vfx_burst.png")
# spark: four-point star
save(np.clip(1 - (np.abs(x) ** 0.5 + np.abs(y) ** 0.5) * 1.1, 0, 1) ** 1.4, "vfx_spark.png")
# slash: crescent swipe 256x128 = disc minus an offset disc, tapering points
xs, ys = grid(256, 128); disc = np.hypot(xs * 1.0, ys * 1.55) < 0.98; cut = np.hypot((xs - 0.0) * 1.0, (ys + 0.62) * 1.55) < 0.98
cres = (disc & ~cut).astype(float); cres = np.asarray(Image.fromarray((cres * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
save(cres, "vfx_slash.png")
# streak: horizontal motion streak 256x64, tapering
x2, y2 = grid(256, 64); save(np.clip(1 - np.abs(y2) * 1.4, 0, 1) ** 2 * np.clip((x2 + 1) / 1.2, 0, 1) ** 1.5 * np.clip(1.15 - np.abs(x2), 0, 1) ** 0.5, "vfx_streak.png")
# speck: irregular chip 64x64
def speck(d, W, H):
    pts = []
    for i in range(7):
        ang = i / 7 * 2 * math.pi; rad = (0.28 + random.random() * 0.2) * W; pts.append((W / 2 + math.cos(ang) * rad, H / 2 + math.sin(ang) * rad))
    d.polygon(pts, fill=255)
save(draw(64, 64, speck, 0.3), "vfx_speck.png")
# leaf: pointed ellipse with a centre vein 96x48
def leaf(d, W, H):
    pts = [(W * 0.04, H * 0.5)] + [(W * (0.04 + 0.92 * t), H * (0.5 - 0.42 * math.sin(math.pi * t) ** 0.8)) for t in np.linspace(0.05, 0.95, 20)] + [(W * 0.96, H * 0.5)] + [(W * (0.04 + 0.92 * t), H * (0.5 + 0.42 * math.sin(math.pi * t) ** 0.8)) for t in np.linspace(0.95, 0.05, 20)]
    d.polygon(pts, fill=255); d.line([(W * 0.1, H * 0.5), (W * 0.9, H * 0.5)], fill=170, width=int(H * 0.04))
save(draw(96, 48, leaf, 0.3), "vfx_leaf.png")
# dust: soft cloud puff (noisy blob) 192x192
n = np.zeros((192, 192))
for s_, amp in [(8, 0.5), (16, 0.3), (32, 0.2)]:
    small = np.random.rand(192 // s_ + 2, 192 // s_ + 2); big = Image.fromarray((small * 255).astype("uint8")).resize((192, 192), Image.BICUBIC).filter(ImageFilter.GaussianBlur(s_ / 3)); n += np.asarray(big).astype(float) / 255 * amp
xd, yd = grid(192, 192); rd = np.hypot(xd, yd); save(np.clip((1 - rd) * 1.6, 0, 1) * np.clip(n * 1.3, 0, 1), "vfx_dust.png")
# shield: rounded arch sheen (Guard), 192x224; an arch, not a ball or capsule
def shield(d, W, H):
    d.pieslice([W * 0.05, H * 0.02, W * 0.95, H * 1.1], 180, 360, fill=255); d.rectangle([W * 0.05, H * 0.56, W * 0.95, H * 0.72], fill=255)
    d.polygon([(W * 0.05, H * 0.72), (W * 0.95, H * 0.72), (W * 0.5, H * 0.98)], fill=255)
    d.pieslice([W * 0.17, H * 0.14, W * 0.83, H * 0.98], 180, 360, fill=0); d.rectangle([W * 0.17, H * 0.56, W * 0.83, H * 0.68], fill=0)
    d.polygon([(W * 0.17, H * 0.68), (W * 0.83, H * 0.68), (W * 0.5, H * 0.88)], fill=0)
save(draw(192, 224, shield, 1.0), "vfx_shield.png")
