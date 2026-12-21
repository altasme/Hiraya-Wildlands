#!/usr/bin/env python3
"""UI kit v2: NATUREBOUND FUTURISM (PROPOSED). Light ivory surfaces, forest/emerald, gold, mystic teal. Procedural, 0 credits.
Fonts are stand-ins (DejaVu). Element accents and shape cues unchanged from ART-001."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
from ui_kit import EL, element_icon as _el, rarity_gem, currency_icon, status_chip as _sc, contrast, lum, rgb, F, RAR
# ---- tokens: the 11 directive values + derived tokens (all PROPOSED) ----
D = dict(bg_primary="#F5F3EA", surface_primary="#FFFFFF", surface_secondary="#E7EDE5", surface_dark="#183B2E", forest_green="#183B2E", emerald="#28634A",
         gold="#B88D43", gold_light="#D8C28E", text_primary="#26352E", text_secondary="#69766C", mystic_teal="#59B6A0")
X = dict(border="#D3DACF", border_strong="#A9B8AA", gold_text="#8A6422", teal_text="#2F7F6C", danger="#B3402F", danger_bg="#F6E3DE", text_on_dark="#F5F3EA",
         text_on_dark2="#B9CBBE", disabled_bg="#DDE3DA", disabled_text="#8A978D", emerald_hi="#327555", ally="#28634A", foe="#A8482F")
T = {**D, **X}; D = T
def font(size, kind="sans"):
    return F(size, {"serif": "serif", "sans": "sans", "bold": "bold"}[kind])
def tx(img, xy, s, size, fill, anchor="la", kind="bold", stroke=0, stroke_fill="#183B2E"):
    d = ImageDraw.Draw(img); d.text(xy, s, font=font(size, kind), fill=rgb(fill), anchor=anchor, stroke_width=stroke, stroke_fill=rgb(stroke_fill))
def element_icon(name, size=40): return _el(name, size, True, fill=D["forest_green"], ringc=D["gold_light"])
def shadow(img, box, radius=14, blur=10, off=4, alpha=70):
    x0, y0, x1, y1 = box; g = Image.new("RGBA", (x1 - x0 + 4 * blur, y1 - y0 + 4 * blur), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((2 * blur, 2 * blur + off, x1 - x0 + 2 * blur, y1 - y0 + 2 * blur + off), radius, fill=(24, 59, 46, alpha))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)), (x0 - 2 * blur, y0 - 2 * blur))
def card(img, box, fill=D["surface_primary"], border=X["border"], radius=14, sh=True, alpha=255, bw=1):
    if sh: shadow(img, box, radius)
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, radius, fill=rgb(fill, alpha), outline=rgb(border), width=bw)
def dark_panel(img, box, radius=14, alpha=238, ticks=True):
    x0, y0, x1, y1 = box; lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius, fill=rgb(D["surface_dark"], alpha), outline=rgb(D["emerald"]), width=1)
    img.alpha_composite(lay, (x0, y0))
    if ticks:
        d = ImageDraw.Draw(img)
        for (px, py, dx, dy) in ((x0 + 8, y0 + 8, 1, 1), (x1 - 8, y0 + 8, -1, 1), (x0 + 8, y1 - 8, 1, -1), (x1 - 8, y1 - 8, -1, -1)):
            d.line((px, py + 12 * dy, px, py, px + 12 * dx, py), fill=rgb(D["gold_light"], 200), width=2)
def glowline(img, x0, x1, y, col=D["mystic_teal"], w=2):
    g = Image.new("RGBA", (x1 - x0, 28), (0, 0, 0, 0)); a = np.zeros((28, x1 - x0, 4), np.uint8); a[..., :3] = rgb(col)[:3]
    xs = np.linspace(0, 1, x1 - x0); env = np.clip(np.minimum(xs, 1 - xs) * 6, 0, 1)
    a[14 - w // 2:14 + w // 2 + 1, :, 3] = (255 * env)[None, :]; g = Image.fromarray(a, "RGBA"); gl = g.filter(ImageFilter.GaussianBlur(4)); img.alpha_composite(gl, (x0, y - 14)); img.alpha_composite(g, (x0, y - 14))
def button(img, box, label, state="normal", kind="primary", fs=20, icon=None, rpad=0):
    x0, y0, x1, y1 = box; r = 10
    P = {"primary": (D["emerald"], D["emerald"], D["text_on_dark"]), "secondary": (D["surface_primary"], X["border_strong"], D["forest_green"]), "danger": (X["danger"], X["danger"], "#FFFFFF"), "ghost": ("#FFFFFF1C", D["gold_light"], D["text_on_dark"])}[kind]
    fill, edge, col = P
    if state == "hover": fill = X["emerald_hi"] if kind == "primary" else "#C25040" if kind == "danger" else D["surface_secondary"] if kind != "ghost" else "#FFFFFF33"; edge = D["mystic_teal"]
    if state == "pressed": fill = D["forest_green"] if kind == "primary" else "#8E3326" if kind == "danger" else D["surface_secondary"]; edge = D["forest_green"] if kind != "ghost" else D["gold"]
    if state == "selected": edge = D["gold"]
    if state == "disabled": fill, edge, col = (X["disabled_bg"], X["disabled_bg"], X["disabled_text"]) if kind != "ghost" else ("#FFFFFF10", "#FFFFFF30", "#8FA596")
    if state not in ("disabled", "pressed") and kind != "ghost": shadow(img, box, r, 6, 2, 50)
    lay = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((0, 0, x1 - x0, y1 - y0), r, fill=rgb(fill[:7], int(fill[7:], 16) if len(fill) > 7 else 255), outline=rgb(edge), width=3 if state == "selected" else 2 if state == "hover" else 1); img.alpha_composite(lay, (x0, y0)); d = ImageDraw.Draw(img)
    if state == "pressed":
        ins = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0)); ImageDraw.Draw(ins).rounded_rectangle((0, 0, x1 - x0, y1 - y0), r, outline=(0, 0, 0, 70), width=5); img.alpha_composite(ins.filter(ImageFilter.GaussianBlur(2)), (x0, y0))
    if state == "selected": d.rectangle((x0 + 14, y1 - 6, x1 - 14, y1 - 4), fill=rgb(D["gold"]))
    if state == "hover": glowline(img, x0 + 10, x1 - 10, y1 - 1, D["mystic_teal"], 2)
    cx = (x0 + x1 - rpad) // 2 + (icon.width // 2 + 2 if icon else 0); cy = (y0 + y1) // 2 + (2 if state == "pressed" else 0)
    if icon: img.alpha_composite(icon, (cx - icon.width - len(label) * fs // 4 - 8, cy - icon.height // 2))
    tx(img, (cx, cy), label, fs, col, "mm")
def bar(img, box, frac, kind="hp", dark=False, label=None):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img); r = (y1 - y0) // 2
    d.rounded_rectangle(box, r, fill=rgb("#0F261D" if dark else "#DDE5DA"), outline=rgb("#2F5545" if dark else X["border_strong"]), width=1)
    col = D["mystic_teal"] if kind == "exp" else (D["emerald"] if not dark else "#5FBF8A") if frac > .5 else D["gold"] if frac > .25 else "#D2603F" if dark else X["danger"]
    if kind == "hp" and frac > .5 and not dark: col = X["emerald_hi"]
    w = int((x1 - x0 - 4) * frac)
    if w > 2:
        d.rounded_rectangle((x0 + 2, y0 + 2, x0 + 2 + w, y1 - 2), max(1, r - 2), fill=rgb(col))
        d.rounded_rectangle((x0 + 2, y0 + 2, x0 + 2 + w, y0 + 2 + (y1 - y0 - 4) // 3), max(1, r - 3), fill=(255, 255, 255, 70))
        if kind == "hp" and frac <= .25:
            for hx in range(x0 + 5, x0 + 2 + w, 8): d.line((hx, y1 - 3, hx + 4, y0 + 3), fill=(0, 0, 0, 80), width=2)
    for q in (.25, .5, .75): qx = x0 + 2 + int((x1 - x0 - 4) * q); d.line((qx, y1 - 4, qx, y1 - 2), fill=(255, 255, 255, 120) if dark else (24, 59, 46, 90))
def ap_hex(img, xy, cur, mx=6, r=9, dark=True):
    x, y = xy; d = ImageDraw.Draw(img)
    for i in range(mx):
        cx = x + i * (r * 2 + 4) + r; on = i < cur; pts = [(cx + r * math.cos(math.radians(60 * j + 30)), y + r * math.sin(math.radians(60 * j + 30))) for j in range(6)]
        d.polygon(pts, fill=rgb(D["mystic_teal"] if on else ("#0F261D" if dark else "#DDE5DA")), outline=rgb("#9FE3D0" if on else ("#2F5545" if dark else X["border_strong"])))
        if on: d.polygon([(cx + (r - 4) * math.cos(math.radians(60 * j + 30)), y - 1 + (r - 4) * math.sin(math.radians(60 * j + 30))) for j in range(6)], fill=(255, 255, 255, 70))
def status_chip(img, xy, name, turns):
    x, y = xy; tmp = Image.new("RGBA", (64, 28), (0, 0, 0, 0)); _sc(tmp, (0, 0), name, turns)
    bgp = Image.new("RGBA", (64, 28), (0, 0, 0, 0)); ImageDraw.Draw(bgp).rounded_rectangle((0, 0, 56, 22), 8, fill=rgb("#FFFFFF"))
    img.alpha_composite(bgp, (x, y)); img.alpha_composite(tmp, (x, y))
    # redraw turns number dark for light chip
    ImageDraw.Draw(img).rectangle((x + 19, y + 3, x + 50, y + 19), fill=rgb("#FFFFFF")); ImageDraw.Draw(img).text((x + 20, y + 11), f"{turns}", font=font(13, "bold"), fill=rgb(D["text_primary"]), anchor="lm")
def chip_dark(img, xy, name, turns):
    _sc(img, xy, name, turns)
def badge(img, xy, label, fg, bg="#FFFFFF", icon=None, h=26, fs=13, border=None):
    x, y = xy; w = int(len(label) * (fs * .68)) + 20 + (18 if icon else 0)
    ImageDraw.Draw(img).rounded_rectangle((x, y, x + w, y + h), h // 2, fill=rgb(bg), outline=rgb(border or fg), width=1)
    if icon: img.alpha_composite(icon, (x + 4, y + (h - icon.height) // 2))
    tx(img, (x + 10 + (18 if icon else 0), y + h // 2), label, fs, fg, "lm"); return w
def tabs(img, xy, items, w=150, h=44, fs=18):
    x, y = xy
    for i, (nm, sel) in enumerate(items):
        bx = x + i * (w + 8); d = ImageDraw.Draw(img)
        if sel: d.rounded_rectangle((bx, y, bx + w, y + h), 10, fill=rgb(D["forest_green"])); d.rectangle((bx + 16, y + h - 4, bx + w - 16, y + h - 2), fill=rgb(D["gold"])); tx(img, (bx + w // 2, y + h // 2 - 1), nm, fs, D["text_on_dark"], "mm")
        else: d.rounded_rectangle((bx, y, bx + w, y + h), 10, fill=rgb(D["surface_secondary"]), outline=rgb(X["border"])); tx(img, (bx + w // 2, y + h // 2), nm, fs, D["text_secondary"], "mm")
def stamp(img, s="MOCKUP v2 - NATUREBOUND FUTURISM - PROPOSED - placeholder values", dark=True):
    tx(img, (img.width - 20, img.height - 14 if img.height < 1000 or True else 0), s, 12, "#FFFFFF" if dark else D["text_secondary"], "rb", kind="sans", stroke=2 if dark else 0)
def card_art(w, h, elem):
    c = np.array(rgb(EL[elem])[:3], float); a = np.zeros((h, w, 3)); yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h * .45) / h) ** 2)
    base = np.array(rgb("#E7EDE5")[:3], float); mix = np.clip(1 - dist * 1.8, 0, 1)[..., None]
    a = base * (1 - mix * .75) + c * mix * .75; img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    for i in range(0, w + h, 22): d.line((i, 0, i - h, h), fill=(255, 255, 255, 38), width=1)  # fine geometric overlay
    ic = _el(elem, int(h * .5), False); ic.putalpha(ic.getchannel("A").point(lambda v: int(v * .75))); img.alpha_composite(ic, ((w - ic.width) // 2, int(h * .22)))
    return img
