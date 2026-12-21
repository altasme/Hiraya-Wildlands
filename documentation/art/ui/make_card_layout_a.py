#!/usr/bin/env python3
"""Representative VS-1 combat card layout, Option A (0 credits): existing Beast portraits + existing VFX textures + drawn glyphs.
Sheet is 2460x1080 = nominal Redmi 14C game viewport (NOT measured). PROPOSED mockup, not final UI."""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
from ui2_kit import D, X, tx, font, card, shadow, element_icon, glowline, badge, stamp, EL, rgb
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BE = ROOT + "/client/assets/beasts/"; VX = ROOT + "/client/assets/vfx/textures/"
GPC = 153.7  # nominal game px per cm (Redmi 14C, NOT measured)
MM = GPC / 10
def S(x): return int(round(x * MM))  # mm -> game px
def portrait(i): return Image.open(f"{BE}beast_ph_0{i}/beast_ph_0{i}__portrait.png").convert("RGBA")
def vfx(n, col, size, k):
    t = Image.open(VX + f"vfx_{n}.png").convert("RGBA").resize((size, size), Image.LANCZOS); a = np.array(t); o = np.zeros_like(a)
    o[..., :3] = rgb(col)[:3]; o[..., 3] = np.clip(a[..., 3].astype(float) * k, 0, 255); return Image.fromarray(o.astype(np.uint8), "RGBA")
def art_window(w, h, elem, beast, motif, flip=False):
    c = np.array(rgb(EL[elem])[:3], float); yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w * .62) / w) ** 2 + ((yy - h * .5) / h) ** 2); mix = np.clip(1 - dist * 1.6, 0, 1)[..., None]
    base = np.array(rgb("#E7EDE5")[:3], float); a = base * (1 - mix * .8) + c * mix * .8
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(img)
    for i in range(0, w + h, 26): d.line((i, 0, i - h, h), fill=(255, 255, 255, 30), width=1)
    m = vfx(motif, "#FFFFFF" if elem in ("Volt",) else EL[elem], int(h * 1.25), .55); img.alpha_composite(m, (int(w * .08), int(h * -.1)))
    p = portrait(beast); bb = p.getbbox(); p = p.crop(bb); s = h * 1.02 / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(p, (w - p.width - int(w * .04), h - p.height + int(h * .06)))
    return img
# ---- drawn glyphs (vector style, supersampled) ----
def glyph(kind, size, col=D["forest_green"], acc=D["mystic_teal"]):
    k = 4; s = size * k; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = rgb(col); a = rgb(acc); u = s / 64
    def P(*p): return [(x * u, y * u) for x, y in p]
    def ring(cx, cy, r, w=5, f=None): d.ellipse(((cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u), outline=c, width=int(w * u), fill=f)
    def foe(cx, cy, r=9, filled=True): d.polygon(P((cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)), fill=c if filled else None, outline=c, width=int(4 * u))
    def ally(cx, cy, r=9, filled=True): ring(cx, cy, r, 4, c if filled else None)
    if kind == "enemy1": foe(32, 32, 13); [d.line(P(*pts), fill=a, width=int(5 * u)) for pts in (((6, 14), (6, 6), (14, 6)), ((50, 6), (58, 6), (58, 14)), ((6, 50), (6, 58), (14, 58)), ((50, 58), (58, 58), (58, 50)))]
    elif kind == "ally1": ally(32, 32, 13); ring(32, 32, 24, 4)
    elif kind == "allies": [ally(x, y, 9) for x, y in ((14, 44), (32, 20), (50, 44))]
    elif kind == "enemies": [foe(x, y, 10) for x, y in ((14, 44), (32, 18), (50, 44))]
    elif kind == "backrow": foe(14, 46, 8, False); foe(32, 46, 8, False); foe(50, 46, 8, False); foe(14, 18, 8); foe(32, 18, 8); foe(50, 18, 8); d.line(P((6, 32), (58, 32)), fill=a, width=int(3 * u))
    elif kind == "any": foe(20, 32, 11); ally(46, 32, 11, False); d.line(P((32, 8), (32, 56)), fill=a, width=int(3 * u))
    elif kind == "damage": d.polygon(P((32, 4), (39, 24), (60, 20), (44, 36), (56, 56), (32, 44), (8, 56), (20, 36), (4, 20), (25, 24)), fill=c)
    elif kind == "heal": d.polygon(P((24, 6), (40, 6), (40, 24), (58, 24), (58, 40), (40, 40), (40, 58), (24, 58), (24, 40), (6, 40), (6, 24), (24, 24)), fill=rgb(D["emerald"]))
    elif kind == "guard": d.polygon(P((8, 8), (56, 8), (56, 34), (32, 58), (8, 34)), fill=rgb("#8E98A3"), outline=c, width=int(4 * u))
    elif kind == "stun": d.polygon(P((32, 2), (39, 25), (62, 32), (39, 39), (32, 62), (25, 39), (2, 32), (25, 25)), fill=rgb("#E7B94A"), outline=c, width=int(3 * u))
    elif kind == "clock": ring(32, 32, 24, 6); d.line(P((32, 32), (32, 14)), fill=c, width=int(6 * u)); d.line(P((32, 32), (46, 38)), fill=c, width=int(6 * u))
    return im.resize((size, size), Image.LANCZOS)
def hexgem(img, cx, cy, r, n, on=True):
    pts = [(cx + r * math.cos(math.radians(60 * j + 30)), cy + r * math.sin(math.radians(60 * j + 30))) for j in range(6)]
    ImageDraw.Draw(img).polygon(pts, fill=rgb(D["mystic_teal"] if on else X["disabled_bg"]), outline=rgb(D["forest_green"] if on else X["border_strong"]), width=3)
    tx(img, (cx, cy + 1), str(n), int(r * 1.25), D["forest_green"] if on else X["disabled_text"], "mm")
def combat_card(img, x, y, w, h, c, state="normal"):
    """c: name, elem, cost, beast, motif, tglyph, ttxt, eglyph, etxt, cd, flip.  Dock size: text em >= 1.9 mm (29 px), glyph >= 3.8 mm (58 px)."""
    sel = state == "selected"; dis = state in ("noafford", "cooldown", "locked"); off = -S(2.2) if sel else 0; y += off
    card(img, (x, y, x + w, y + h), fill="#FFFFFF" if not dis else "#E9EEE7", radius=18, border=D["gold"] if sel else EL[c["elem"]], bw=5 if sel else 3)
    if sel: glowline(img, x + 16, x + w - 16, y + h + 3, D["mystic_teal"], 4)
    ah = int(h * .34); art = art_window(w - 16, ah, c["elem"], c["beast"], c["motif"], c.get("flip", False)); m = Image.new("L", art.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 12, fill=255)
    if dis: art = ImageChops.multiply(art, Image.new("RGBA", art.size, (165, 165, 165, 255)))
    img.paste(art, (x + 8, y + 8), m)
    img.alpha_composite(element_icon(c["elem"], S(4.0)), (x + 2, y + 2))
    hexgem(img, x + w - S(3.0), y + S(3.0), S(2.7), c["cost"], state not in ("noafford", "locked"))
    col = D["text_primary"] if not dis else X["disabled_text"]
    ty = y + 8 + ah + S(2.4); tx(img, (x + w // 2, ty), c["name"].replace("PH_", ""), S(2.1), col, "mm")
    gs = S(4.0); r1 = ty + S(1.9)
    for j, (g, t) in enumerate(((c["eglyph"], c["etxt"]), (c["tglyph"], c["ttxt"]))):
        ry = r1 + j * (gs + 10); img.alpha_composite(glyph(g, gs), (x + 20, ry)); tx(img, (x + 20 + gs + 12, ry + gs // 2), t, S(2.0), col, "lm")
    fy = y + h - S(2.6)
    if c.get("cd"):
        img.alpha_composite(glyph("clock", S(3.0)), (x + 20, fy - S(1.5))); tx(img, (x + 20 + S(3.0) + 10, fy), c["cd"], S(2.0), X["gold_text"] if state != "cooldown" else X["danger"], "lm")
    if state == "selected": tx(img, (x + w - 16, fy), "Choose a target", S(1.9), X["gold_text"], "rm")
    if state == "locked": badge(img, (x + 16, y + 8 + ah - S(4.6)), "Unlocks Lv 12", X["disabled_text"], fs=S(1.9), h=S(3.4), border=X["border_strong"])
    if state == "noafford": tx(img, (x + w - 16, fy), "Not enough AP", S(1.9), X["danger"], "rm")
CARDS = dict(
 ram=dict(name="PH_Horn Ram", elem="Terra", cost=2, beast=2, motif="dust", tglyph="enemy1", ttxt="Foe", eglyph="damage", etxt="14", flip=False),
 stomp=dict(name="PH_Ground Stomp", elem="Terra", cost=3, beast=2, motif="ring", tglyph="enemies", ttxt="All foes", eglyph="damage", etxt="10", cd="Cooldown 1"),
 mend=dict(name="PH_Pollen Mend", elem="Flora", cost=2, beast=8, motif="leaf", tglyph="ally1", ttxt="Ally", eglyph="heal", etxt="15%", flip=False),
 coil=dict(name="PH_Shock Coil", elem="Volt", cost=3, beast=5, motif="spark", tglyph="enemy1", ttxt="Foe", eglyph="stun", etxt="Stun", cd="Cooldown 2"),
)
def main():
    W, H = 2460, 1080; img = Image.new("RGBA", (W, H), rgb(D["bg_primary"])); d = ImageDraw.Draw(img)
    tx(img, (40, 34), "VS-1 combat card layout, Option A (0 credits): existing Beast portraits + existing VFX textures + drawn glyphs", 34, D["forest_green"], "lm", kind="serif")
    tx(img, (40, 74), "Sheet = nominal Redmi 14C game viewport 2460x1080 (153.7 game px/cm, NOT measured). Dock card 340x420 = about 2.2 x 2.7 cm. Text em 2.0 mm, glyph 4.0 mm, cost digit 3.4 mm (DES floors 1.9 / 3.8 mm).", 21, D["text_secondary"], "lm", kind="sans")
    CW, CH = 340, 420; x0 = 40; y0 = 160
    tx(img, (x0, y0 - 52), "A. Three representative cards at dock size (one Beast each, different element, target and effect)", 24, D["text_primary"], "lm")
    for i, k in enumerate(("ram", "stomp", "mend", "coil")): combat_card(img, x0 + i * (CW + 40), y0, CW, CH, CARDS[k], "normal")
    y1 = 652
    tx(img, (x0, y1 - 54), "B. Card states: selected, not enough AP, on cooldown, locked (information never removed)", 24, D["text_primary"], "lm")
    st = [("selected", CARDS["ram"]), ("noafford", CARDS["ram"]), ("cooldown", {**CARDS["stomp"], "cd": "Ready in 1"}), ("locked", CARDS["stomp"])]
    for i, (s, c) in enumerate(st): combat_card(img, x0 + i * (CW + 40), y1, CW, CH, c, s)
    # right column: detail view + physical size key
    dx = 1600
    tx(img, (dx, y0 - 52), "C. Detail view (tap-and-hold), same anatomy", 24, D["text_primary"], "lm")
    DW, DH = 440, 540; c = CARDS["mend"]
    card(img, (dx, y0, dx + DW, y0 + DH), radius=22, border=EL[c["elem"]], bw=4)
    art = art_window(DW - 20, 230, c["elem"], c["beast"], c["motif"]); m = Image.new("L", art.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 16, fill=255); img.paste(art, (dx + 10, y0 + 10), m)
    img.alpha_composite(element_icon(c["elem"], 64), (dx + 4, y0 + 4)); hexgem(img, dx + DW - 52, y0 + 52, 40, 2)
    tx(img, (dx + DW // 2, y0 + 275), "Pollen Mend", 40, D["text_primary"], "mm", kind="serif")
    tx(img, (dx + DW // 2, y0 + 316), "Flora - Stinkbloom - Lv 5", 24, D["text_secondary"], "mm", kind="sans")
    img.alpha_composite(glyph("heal", 64), (dx + 24, y0 + 340)); tx(img, (dx + 100, y0 + 372), "Heal 15% of max HP", 27, D["text_primary"], "lm")
    img.alpha_composite(glyph("ally1", 64), (dx + 24, y0 + 420)); tx(img, (dx + 100, y0 + 452), "One ally", 30, D["text_primary"], "lm")
    tx(img, (dx + DW // 2, y0 + DH - 24), "Values from design/cards.md, unchanged", 20, D["text_secondary"], "mm", kind="sans")
    # key
    ky = 786; tx(img, (dx, ky - 42), "D. Legibility key (physical size on the Redmi 14C, nominal)", 24, D["text_primary"], "lm")
    for i, (lab, mmv) in enumerate((("1.9 mm text floor", 1.9), ("2.0 mm text used", 2.0), ("3.8 mm icon floor", 3.8), ("4.0 mm glyph used", 4.0))):
        yy = ky + i * 50; px = max(2, S(mmv)); d.rectangle((dx, yy, dx + px, yy + 36), fill=rgb(D["mystic_teal"] if "used" in lab else D["gold"])); tx(img, (dx + px + 16, yy + 18), f"{lab}  ({px} game px)", 21, D["text_primary"], "lm", kind="sans")
    tx(img, (dx, ky + 212), "Earlier mock action cards used 13-16 px text (about 1 mm here): too small.", 20, X["danger"], "lm", kind="sans")
    tx(img, (dx, ky + 242), "Tests needed: ruler check on the physical device; reader test (DES).", 20, D["text_secondary"], "lm", kind="sans")
    stamp(img, "MOCKUP - PROPOSED - Option A 0 credits - placeholder fonts - not final UI", dark=False)
    out = os.path.join(os.path.dirname(__file__), "combat_card_layout_a_v1.png"); img.convert("RGB").save(out); print(out)
if __name__ == "__main__": main()
