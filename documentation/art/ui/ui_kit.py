#!/usr/bin/env python3
"""UI mockup helpers (PROPOSED visual direction v1). Procedural drawing only: 0 image-generation credits.
Fonts here are stand-ins (DejaVu); the proposed final family is Alegreya (see ui_style_guide.md)."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np

T = dict(panel="#2B2118", panel_raised="#3A2D20", panel_deep="#1C150F", bronze="#8A6B3E", gold="#D6A94A", gold_hi="#F0CF7A",
         text="#F3E7CF", text2="#CBB894", text_off="#7D6F5A", good="#7FAE4A", warn="#E7B94A", bad="#D2603F", info="#5FA3B0",
         ally="#4F8F6A", foe="#B5573C")
EL = {  # 12 element accents (style_guide.md section 5)
 "Pyro": "#E4572E", "Aqua": "#2FA3B8", "Terra": "#9A6B3F", "Volt": "#8FC8FF", "Aero": "#BFE3E8", "Cryo": "#A8D8F0",
 "Umbra": "#4A2A5E", "Lux": "#F6DC8A", "Arcane": "#6A4FD0", "Venom": "#8BC34A", "Flora": "#5FA83A", "Mecha": "#8E98A3"}
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(size, kind="sans"): return ImageFont.truetype({"serif": SERIF, "sans": SANS, "bold": SANSB}[kind], size)
def rgb(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def lum(h):
    c = [x / 255 for x in rgb(h)[:3]]; c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)

def text(img, xy, s, font, fill=T["text"], anchor="la", shadow=True, stroke=0):
    d = ImageDraw.Draw(img)
    if stroke: d.text(xy, s, font=font, fill=rgb(fill), anchor=anchor, stroke_width=stroke, stroke_fill=(20, 12, 6, 255)); return
    if shadow: d.text((xy[0] + 1, xy[1] + 2), s, font=font, fill=(0, 0, 0, 190), anchor=anchor)
    d.text(xy, s, font=font, fill=rgb(fill) if isinstance(fill, str) else fill, anchor=anchor)

def panel(img, box, fill=T["panel"], border=T["bronze"], radius=10, alpha=235, studs=True, glow=None):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    base = np.zeros((h, w, 4), np.uint8); top, bot = np.array(rgb(fill)[:3]), np.array(rgb(fill)[:3]) * .78
    for y in range(h): base[y, :, :3] = top + (bot - top) * (y / max(1, h - 1)); base[y, :, 3] = alpha
    rng = np.random.RandomState(w * 7 + h); n = rng.normal(0, 3, (h, w)); n = np.array(Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-6) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(float) - 128
    base[:, :, :3] = np.clip(base[:, :, :3] + n[..., None] * .06, 0, 255)
    fl = Image.fromarray(base, "RGBA"); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    lay.paste(fl, (0, 0), m); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius, outline=rgb(border), width=2)
    d.rounded_rectangle((4, 4, w - 5, h - 5), max(2, radius - 3), outline=rgb("#000000", 90), width=1)
    d.rounded_rectangle((3, 3, w - 4, h - 4), max(2, radius - 3), outline=rgb(T["gold"], 70), width=1)
    if studs:
        for cx, cy in ((7, 7), (w - 8, 7), (7, h - 8), (w - 8, h - 8)):
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=rgb(T["gold"]), outline=rgb("#5A3F1E"))
    if glow:
        g = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((20, 20, w + 19, h + 19), radius, outline=rgb(glow, 220), width=5)
        g = g.filter(ImageFilter.GaussianBlur(7)); img.alpha_composite(g, (x0 - 20, y0 - 20))
    img.alpha_composite(lay, (x0, y0))

def button(img, box, label, state="normal", sub=None, icon=None, rpad=0, fs=22):
    x0, y0, x1, y1 = box
    st = dict(normal=(T["panel_raised"], T["bronze"], T["text"]), hover=("#4A3A28", T["gold"], T["gold_hi"]), pressed=(T["panel_deep"], T["gold"], T["text"]),
              disabled=("#2A231C", "#4B4033", T["text_off"]), selected=("#5A4426", T["gold_hi"], T["gold_hi"]))[state]
    panel(img, box, fill=st[0], border=st[1], radius=8, studs=False, glow=T["gold"] if state in ("selected", "hover") else None)
    if state == "pressed": ImageDraw.Draw(img).rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 6, outline=rgb("#000000", 120), width=3)
    cx, cy = (x0 + x1 - rpad) // 2, (y0 + y1) // 2; off = 3 if state == "pressed" else 0
    if icon is not None: img.alpha_composite(icon, (x0 + 14, cy - icon.height // 2 + off)); cx += icon.width // 2 + 4
    text(img, (cx, cy - (8 if sub else 0) + off), label, F(fs, "serif"), st[2], "mm", shadow=state != "disabled")
    if sub: text(img, (cx, cy + 15 + off), sub, F(14), T["text2"] if state != "disabled" else T["text_off"], "mm", shadow=False)

def bar(img, box, frac, kind="hp", seg=None):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img); r = (y1 - y0) // 2
    d.rounded_rectangle(box, r, fill=rgb("#120D08"), outline=rgb("#5A4426"), width=2)
    col = T["good"] if frac > .5 else T["warn"] if frac > .25 else T["bad"]
    if kind == "exp": col = T["info"]
    w = int((x1 - x0 - 6) * frac)
    if w > 2:
        d.rounded_rectangle((x0 + 3, y0 + 3, x0 + 3 + w, y1 - 3), max(1, r - 3), fill=rgb(col))
        d.rounded_rectangle((x0 + 3, y0 + 3, x0 + 3 + w, y0 + 3 + (y1 - y0 - 6) // 3), max(1, r - 4), fill=(255, 255, 255, 60))
        if kind == "hp" and frac <= .25:  # colour-blind aid: hatch marks on low HP
            for hx in range(x0 + 6, x0 + 3 + w, 9): d.line((hx, y1 - 4, hx + 4, y0 + 4), fill=(0, 0, 0, 90), width=2)
    for q in (.25, .5, .75): qx = x0 + 3 + int((x1 - x0 - 6) * q); d.line((qx, y1 - 5, qx, y1 - 3), fill=(255, 255, 255, 90))

# ---- element icons: 12 distinct silhouettes (PROPOSED; style_guide section 5 ideas) ----
def element_icon(name, size=40, ring=True, fill="#1C150F", ringc=None):
    S = size * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = rgb(EL[name]); k = S / 64
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    dark = rgb("#1C150F")
    d.ellipse((1 * k, 1 * k, 63 * k, 63 * k), fill=rgb(fill, 245), outline=rgb(ringc or T["bronze"]), width=int(2.5 * k)) if ring else None
    light = (c[0] if name != "Umbra" else 190, c[1] if name != "Umbra" else 140, c[2] if name != "Umbra" else 215, 255)
    col = light if name == "Umbra" else c
    if name == "Pyro": d.polygon(P([(32, 8), (44, 26), (50, 40), (42, 54), (32, 58), (22, 54), (14, 40), (22, 28), (26, 36), (30, 22)]), fill=col); d.polygon(P([(32, 34), (38, 46), (32, 54), (26, 46)]), fill=rgb("#FFD9A0"))
    elif name == "Aqua": d.polygon(P([(32, 8), (46, 34), (46, 44)] + [(32 + 14 * math.cos(math.radians(a)), 44 + 14 * math.sin(math.radians(a))) for a in range(0, 181, 20)] + [(18, 44), (18, 34)]), fill=col)
    elif name == "Terra": d.polygon(P([(14, 26), (32, 12), (50, 24), (52, 44), (34, 54), (14, 46)]), fill=col); d.line(P([(14, 26), (34, 32), (52, 24)]), fill=dark, width=int(2 * k)); d.line(P([(34, 32), (34, 54)]), fill=dark, width=int(2 * k))
    elif name == "Volt": d.polygon(P([(36, 8), (18, 36), (30, 36), (24, 56), (46, 26), (33, 26)]), fill=col)
    elif name == "Aero":
        for r_, a0 in ((22, 20), (14, 60), (7, 100)): d.arc((32 * k - r_ * k, 32 * k - r_ * k, 32 * k + r_ * k, 32 * k + r_ * k), a0, a0 + 250, fill=col, width=int(5 * k))
    elif name == "Cryo":
        for a in range(0, 180, 60):
            dx, dy = 22 * math.cos(math.radians(a + 90)), 22 * math.sin(math.radians(a + 90)); d.line(P([(32 - dx, 32 - dy), (32 + dx, 32 + dy)]), fill=col, width=int(5 * k))
        d.polygon(P([(32, 24), (40, 32), (32, 40), (24, 32)]), fill=col)
    elif name == "Umbra": d.ellipse((14 * k, 12 * k, 52 * k, 50 * k), fill=col); d.ellipse((24 * k, 8 * k, 60 * k, 46 * k), fill=dark)
    elif name == "Lux":
        pts = []
        for i in range(16): r_ = 24 if i % 2 == 0 else 11; a = math.radians(i * 22.5 - 90); pts.append((32 + r_ * math.cos(a), 32 + r_ * math.sin(a)))
        d.polygon(P(pts), fill=col)
    elif name == "Arcane":
        for cx, cy, r_ in ((32, 22, 9), (20, 42, 7), (44, 42, 7)):
            pts = []
            for i in range(8): rr = r_ if i % 2 == 0 else r_ * .4; a = math.radians(i * 45 - 90); pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            d.polygon(P(pts), fill=col)
    elif name == "Venom":
        for cx, cy, r_ in ((32, 22, 10), (21, 42, 9), (43, 42, 9)): d.ellipse(((cx - r_) * k, (cy - r_) * k, (cx + r_) * k, (cy + r_) * k), fill=col)
        d.ellipse((28 * k, 18 * k, 33 * k, 23 * k), fill=rgb("#2D1642"))
    elif name == "Flora":
        for a in (-50, -25, 0, 25, 50):
            ang = math.radians(a - 90); tx, ty = 32 + 24 * math.cos(ang), 54 + 46 * math.sin(ang) - 0
            ex, ey = 32 + 22 * math.cos(ang), 52 + 40 * math.sin(ang)
            d.polygon(P([(32, 52), (32 + 10 * math.cos(ang + 1.2) + 12 * math.cos(ang), 52 + 10 * math.sin(ang + 1.2) + 12 * math.sin(ang)), (ex, ey), (32 + 10 * math.cos(ang - 1.2) + 12 * math.cos(ang), 52 + 10 * math.sin(ang - 1.2) + 12 * math.sin(ang))]), fill=col)
    elif name == "Mecha":
        pts = [(32 + 22 * math.cos(math.radians(60 * i)), 32 + 22 * math.sin(math.radians(60 * i))) for i in range(6)]; d.polygon(P(pts), fill=col); d.ellipse((24 * k, 24 * k, 40 * k, 40 * k), fill=dark); d.ellipse((28 * k, 28 * k, 36 * k, 36 * k), fill=rgb("#A8743A"))
    return im.resize((size, size), Image.LANCZOS)

# ---- status glyphs: shape + letter, never colour alone ----
def status_chip(img, xy, name, turns):
    shape, col, lab = dict(Burn=("flame", "#E4572E", "BRN"), Poison=("drop3", "#8BC34A", "PSN"), Stun=("star", "#F6DC8A", "STN"), Guard=("shield", "#8E98A3", "GRD"),
                           Empower=("up", "#E7B94A", "EMP"), Slow=("down", "#5FA3B0", "SLW"))[name]
    x, y = xy; w = 56; d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + 22), 8, fill=rgb("#120D08", 230), outline=rgb(col), width=2)
    cx, cy = x + 11, y + 11; c = rgb(col)
    if shape == "flame": d.polygon([(cx, cy - 7), (cx + 5, cy), (cx + 4, cy + 6), (cx - 4, cy + 6), (cx - 5, cy)], fill=c)
    elif shape == "drop3": [d.ellipse((a - 3, b - 3, a + 3, b + 3), fill=c) for a, b in ((cx, cy - 3), (cx - 4, cy + 3), (cx + 4, cy + 3))]
    elif shape == "star": d.polygon([(cx, cy - 7), (cx + 2, cy - 2), (cx + 7, cy), (cx + 2, cy + 2), (cx, cy + 7), (cx - 2, cy + 2), (cx - 7, cy), (cx - 2, cy - 2)], fill=c)
    elif shape == "shield": d.polygon([(cx - 6, cy - 6), (cx + 6, cy - 6), (cx + 6, cy + 1), (cx, cy + 7), (cx - 6, cy + 1)], fill=c)
    elif shape == "up": d.polygon([(cx, cy - 7), (cx + 7, cy + 1), (cx + 3, cy + 1), (cx + 3, cy + 6), (cx - 3, cy + 6), (cx - 3, cy + 1), (cx - 7, cy + 1)], fill=c)
    elif shape == "down": d.polygon([(cx, cy + 7), (cx + 7, cy - 1), (cx + 3, cy - 1), (cx + 3, cy - 6), (cx - 3, cy - 6), (cx - 3, cy - 1), (cx - 7, cy - 1)], fill=c)
    d.text((x + 20, y + 11), f"{turns}", font=F(13, "bold"), fill=rgb(T["text"]), anchor="lm")
    d.text((x + w - 5, y + 11), lab[:2] if False else "", font=F(10), fill=c, anchor="rm")

def ap_pips(img, xy, cur, mx=6, gain=0, r=9):
    x, y = xy; d = ImageDraw.Draw(img)
    for i in range(mx):
        cx = x + i * (r * 2 + 5) + r; on = i < cur
        d.polygon([(cx, y - r), (cx + r, y), (cx, y + r), (cx - r, y)], fill=rgb(T["gold"] if on else "#120D08"), outline=rgb(T["gold_hi"] if on else "#5A4426"))
        if on: d.polygon([(cx, y - r + 4), (cx + 4, y), (cx, y + 3), (cx - 4, y)], fill=(255, 255, 255, 90))

def glow_tex(path, color, size, strength=1.0):
    t = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS); a = np.array(t)
    al = a[..., 3].astype(float) * (a[..., :3].mean(axis=2) / 255 if a[..., 3].max() == 255 and a[..., :3].mean() > 10 else 1) if False else a[..., 3].astype(float)
    out = np.zeros_like(a); c = rgb(color)[:3]; out[..., :3] = c; out[..., 3] = np.clip(al * strength, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")

# ---- rarity (CA names: Common, Rare, Epic, Mythic, Legendary; visual PROPOSED): gem with N facets-pips + colour + label ----
RAR = {"Common": ("#A89B86", 1), "Rare": ("#4F9DB8", 2), "Epic": ("#8A5FD0", 3), "Mythic": ("#C94A5A", 4), "Legendary": ("#F0CF7A", 5)}
def rarity_gem(name, size=28):
    col, n = RAR[name]; S = size * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = rgb(col); k = S / 64
    pts = [(32, 4), (56, 24), (46, 58), (18, 58), (8, 24)] if n >= 3 else [(32, 6), (54, 32), (32, 58), (10, 32)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=c, outline=rgb("#1C150F"), width=int(3 * k))
    d.polygon([(32 * k, 14 * k), (44 * k, 28 * k), (32 * k, 38 * k), (20 * k, 28 * k)], fill=(255, 255, 255, 90))
    for i in range(n): cx = 32 + (i - (n - 1) / 2) * 9; d.ellipse(((cx - 3) * k, 46 * k, (cx + 3) * k, 52 * k), fill=rgb("#1C150F"))
    return im.resize((size, size), Image.LANCZOS)

# ---- currency icons: BC = copper coin (round, leaf), BE = rose crystal (hexagonal, facets). Never share colour or shape. ----
def currency_icon(kind, size=32):
    S = size * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = S / 64
    if kind == "BC":
        d.ellipse((4 * k, 4 * k, 60 * k, 60 * k), fill=rgb("#B8733A"), outline=rgb("#4A2A12"), width=int(3 * k)); d.ellipse((12 * k, 12 * k, 52 * k, 52 * k), outline=rgb("#E3A468"), width=int(2 * k))
        d.polygon([(32 * k, 16 * k), (44 * k, 34 * k), (32 * k, 48 * k), (20 * k, 34 * k)], fill=rgb("#6E3F1C"))
    else:
        pts = [(32 + 28 * math.cos(math.radians(60 * i + 30)), 32 + 28 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=rgb("#E58FA6"), outline=rgb("#5A1F33"), width=int(3 * k))
        d.polygon([(32 * k, 12 * k), (46 * k, 26 * k), (32 * k, 34 * k), (18 * k, 26 * k)], fill=rgb("#F8C9D5")); d.polygon([(32 * k, 34 * k), (46 * k, 26 * k), (46 * k, 40 * k), (32 * k, 52 * k)], fill=rgb("#C26A86"))
    return im.resize((size, size), Image.LANCZOS)

def badge(img, xy, label, fg, bg="#120D08", icon=None, h=26, fs=13):
    x, y = xy; w = int(len(label) * (fs * .68)) + 18 + (18 if icon else 0)
    ImageDraw.Draw(img).rounded_rectangle((x, y, x + w, y + h), h // 2, fill=rgb(bg, 235), outline=rgb(fg), width=2)
    if icon: img.alpha_composite(icon, (x + 4, y + (h - icon.height) // 2))
    text(img, (x + 9 + (18 if icon else 0), y + h // 2), label, F(fs, "bold"), fg, "lm", shadow=False); return w
