#!/usr/bin/env python3
"""VFX correction mockups (PROPOSED), answering DES vfx_review.md C1-C14. 0 credits. Neutral scene tile (background not yet chosen).
No capture container is drawn (Q-V1 / V1-V11). Stand-in fonts. Output: ui_vfx_corrections_v2.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from ui2_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
B = lambda n: Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__battler.png").convert("RGBA")
P = lambda n, s: Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((s, s), Image.LANCZOS)
TS = "#5B685F"
ST = dict(guard=("#59B6A0", "Guard"), empower=("#D8A64B", "Empower"), poison=("#9B6BC9", "Poison"), burn=("#E0703A", "Burn"), slow=("#6FA3D8", "Slow"), stun=("#E6C84A", "Stun"), defend=("#D8C28E", "Defend"))
def glyph(d, kind, cx, cy, r, col="#FFFFFF"):
    c = rgb(col)
    if kind == "guard":     # hexagon shield, flat top
        d.polygon([(cx + r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i))) for i in range(6)], outline=c, width=3)
        d.line((cx, cy - r * .5, cx, cy + r * .5), fill=c, width=3)
    elif kind == "defend":  # low braced stance: two down chevrons
        for k in (-.35, .25): d.line((cx - r * .8, cy + r * k - r * .3, cx, cy + r * k + r * .3, cx + r * .8, cy + r * k - r * .3), fill=c, width=3)
    elif kind == "empower": # up arrows
        for k in (-.35, .25): d.line((cx - r * .8, cy + r * k + r * .3, cx, cy + r * k - r * .3, cx + r * .8, cy + r * k + r * .3), fill=c, width=3)
    elif kind == "poison":  # droplet + bubble
        d.ellipse((cx - r * .6, cy - r * .1, cx + r * .1, cy + r * .6), fill=c); d.ellipse((cx + r * .15, cy - r * .5, cx + r * .6, cy - r * .05), outline=c, width=2); d.ellipse((cx - r * .15, cy - r * .9, cx + r * .2, cy - r * .55), outline=c, width=2)
    elif kind == "burn":    # flame
        d.polygon([(cx + r * .1, cy - r), (cx + r * .35, cy - r * .35), (cx + r * .8, cy + r * .1), (cx + r * .5, cy + r * .9), (cx - r * .5, cy + r * .9), (cx - r * .8, cy + r * .1), (cx - r * .35, cy - r * .3), (cx - r * .25, cy + r * .1), (cx - r * .05, cy - r * .5)], fill=c)
    elif kind == "slow":    # hourglass
        d.polygon([(cx - r * .7, cy - r * .9), (cx + r * .7, cy - r * .9), (cx, cy), (cx + r * .7, cy + r * .9), (cx - r * .7, cy + r * .9), (cx, cy)], outline=c, width=3)
    elif kind == "stun":    # jagged burst
        pts = []
        for i in range(8): a = math.radians(45 * i); rr = r if i % 2 == 0 else r * .45; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=c)
def sicon(kind, turns=None, s=44, dark=True):
    im = Image.new("RGBA", (s + 22, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = ST[kind][0]
    d.ellipse((0, 0, s - 1, s - 1), fill=rgb("#183B2E"), outline=rgb(col), width=3); glyph(d, kind, s // 2, s // 2, s * .27, "#F5F3EA")
    if turns is not None:
        d.rounded_rectangle((s - 6, s - 22, s + 20, s - 1), 8, fill=rgb("#F5F3EA"), outline=rgb(col), width=2); d.text((s + 7, s - 11), str(turns), font=font(15, "bold"), fill=rgb("#26352E"), anchor="mm")
    return im
def scene(w, h, ground=0.74):
    im = Image.new("RGBA", (w, h)); px = np.zeros((h, w, 3), np.uint8)
    for y in range(h):
        t = y / h; c = np.array([(33, 72, 62), (52, 98, 82)]) if t < ground else np.array([(70, 118, 90), (46, 84, 66)])
        k = t / ground if t < ground else (t - ground) / (1 - ground); px[y] = (c[0] * (1 - k) + c[1] * k).astype(np.uint8)
    return Image.fromarray(px, "RGB").convert("RGBA")
def put(img, sp, cx, feet, h):
    s = h / sp.height; sp = sp.resize((round(sp.width * s), h), Image.LANCZOS)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - sp.width * .4, feet - 9, cx + sp.width * .4, feet + 9), fill=(8, 25, 18, 110)); img.alpha_composite(sh)
    img.alpha_composite(sp, (cx - sp.width // 2, feet - h)); return (cx - sp.width // 2, feet - h, cx + sp.width // 2, feet)
def dim(sp, f=.45):
    g = sp.convert("LA").convert("RGBA"); a = g.getchannel("A").point(lambda v: int(v * 0.8)); g = Image.eval(g, lambda v: int(v * f)); g.putalpha(a); return g
def num(img, xy, s, size=30, col="#FFFFFF", note=None, icon=None):
    tx(img, xy, s, size, col, "mm", stroke=4, stroke_fill="#183B2E")
    if note: tx(img, (xy[0], xy[1] + size * .85), note, 14, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
def ring(img, c, rx, ry, col="#D9F3EA", w=4, a=200):
    l = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(l).ellipse((c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry), outline=rgb(col, a), width=w); img.alpha_composite(l)
def glow(img, c, r, col, a=150):
    l = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(l).ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=rgb(col, a)); img.alpha_composite(l.filter(ImageFilter.GaussianBlur(r / 3)))
W, H = 1920, 1620
S = Image.new("RGBA", (W, H), rgb(D["bg_primary"])); d = ImageDraw.Draw(S)
tx(S, (40, 28), "VFX corrections - DES review C1-C14 (PROPOSED)", 34, D["forest_green"], kind="serif")
tx(S, (40, 74), "Presentation only; no rule changed. Server numbers only (turns, amounts); no `roll`, `chance` or `variance` is ever shown. No capture container is drawn (Q-V1, V1-V11).", 16, TS)
def panel(x, y, w, h, title, sub=None):
    card(S, (x, y, x + w, y + h), radius=14); tx(S, (x + 16, y + 10), title, 19, D["forest_green"])
    if sub: tx(S, (x + 16, y + 38), sub, 13, TS)
    return x + 12, y + 62, w - 24, h - 74
TW, TH = 600, 330
# ---- A. Defend vs Guard (C1) ----
x, y, w, h = panel(40, 110, 612, 470, "A. Defend vs Guard are different (C1)", "Defend = ground stance (to its next turn). Guard = hex shield + turns.")
sc = scene(TW - 0, TH - 0).crop((0, 0, TW, TH)); bd = put(sc, B("02"), 160, 270, 170); bd2 = put(sc, B("01"), 410, 270, 170)
# Defend on Mudhorn: low braced arc on the ground + chevrons
ring(sc, (160, 272), 105, 22, "#D8C28E", 5, 230); 
for k in range(3): ImageDraw.Draw(sc).line((160 - 60 + k * 60, 255, 160 - 40 + k * 60, 268, 160 - 20 + k * 60, 255), fill=rgb("#D8C28E"), width=3)
sc.alpha_composite(sicon("defend", None, 40), (120, 60)); tx(sc, (160, 118), "Defending", 15, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
# Guard on Sprigdeer: hex shield outline + icon with turns
hexr = 95; cx, cy = 410, 160
ImageDraw.Draw(sc).polygon([(cx + hexr * math.cos(math.radians(60 * i + 30)), cy + hexr * math.sin(math.radians(60 * i + 30))) for i in range(6)], outline=rgb("#9FE3D0", 210), width=4)
glow(sc, (cx, cy), 80, "#59B6A0", 40); sc.alpha_composite(sicon("guard", 2, 40), (cx - 24, 40)); tx(sc, (cx, 100), "Guard", 15, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
S.alpha_composite(sc, (x, y + 4))
tx(S, (x + 4, y + 346), "Both stack; hits show a 'Guarded' / 'Defending' note (C4).", 14, TS)
# ---- B. Status strip legend (C2, C8) ----
x, y, w, h = panel(668, 110, 612, 470, "B. Status strip: icon + turns left (C2, C8)", "Turns are the server's number. Shape differs per status, never colour alone.")
rows = [("guard", 2, "Guard: -30 % damage, 2 turns"), ("empower", 2, "Empower: x120 damage, 2 turns"), ("poison", 3, "Poison: tick damage, 3 turns"), ("burn", 3, "Burn: tick damage, 3 turns"), ("slow", 2, "Slow: acts later, 2 turns"), ("stun", 1, "Stun: turn skipped, 1 turn")]
for i, (k, t, lbl) in enumerate(rows):
    yy = y + i * 50; chip = Image.new("RGBA", (70, 46), rgb("#183B2E", 0)); S.alpha_composite(sicon(k, t, 40), (x + 6, yy)); tx(S, (x + 90, yy + 22), lbl, 17, D["text_primary"], "lm")
tx(S, (x + 4, y + 345), "Defend has a ground-stance marker (no count: until its next turn).", 14, TS); S.alpha_composite(sicon("defend", None, 40), (x + 6, y + 380)); tx(S, (x + 60, y + 402), "Defending (until next turn)", 15, D["text_primary"], "lm")
# ---- C. Empower persistent (C3) + tick numbers (C8) ----
x, y, w, h = panel(1296, 110, 584, 470, "C. Empower persists; Poison/Burn ticks (C3, C8)", "Empower 2, then 1 left next turn. No 'consumed on attack' flash.")
for i, t in enumerate((2, 1)):
    sc = scene(270, 190).crop((0, 0, 270, 190)); put(sc, B("01"), 135, 165, 120); glow(sc, (135, 105), 60, "#D8A64B", 35)
    sc.alpha_composite(sicon("empower", t, 34), (100, 6)); tx(sc, (135, 54), f"Empower: {t} left", 13, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E"); S.alpha_composite(sc, (x + i * 282, y + 4))
for i, (k, lbl, col) in enumerate((("poison", "-4", "#C9A8E8"), ("burn", "-5", "#F2A57A"))):
    sc = scene(270, 190).crop((0, 0, 270, 190)); b = put(sc, B("02") if i == 0 else B("01"), 135, 165, 120); ic = sicon(k, None, 30); sc.alpha_composite(ic, (82, 40))
    tx(sc, (150, 55), lbl, 26, col, "lm", stroke=4, stroke_fill="#183B2E"); tx(sc, (135, 28), ("Poison tick" if i == 0 else "Burn tick"), 13, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E"); S.alpha_composite(sc, (x + i * 282, y + 204))
tx(S, (x + 4, y + 392), "Tick numbers: status icon beside the number, smaller, no strength tag.", 13, TS)
# ---- D. Stun / skipped turn + slow turn order (C8) ----
x, y, w, h = panel(40, 596, 612, 400, "D. Stun, skipped turn, Slow turn order (C8)", "Slow position = the engine's real order; banner fires on turn_skipped.")
sc = scene(TW, 250).crop((0, 0, TW, 250)); b = put(sc, B("03"), 200, 220, 150)
ImageDraw.Draw(sc)
for k in range(3): a = math.radians(-60 + k * 60); sc.alpha_composite(sicon("stun", None, 26), (int(200 + 70 * math.cos(a - math.pi / 2)) - 13, int(80 + 22 * math.sin(a - math.pi / 2)) - 13))
sc.alpha_composite(sicon("stun", 1, 40), (370, 30)); d2 = ImageDraw.Draw(sc); d2.rounded_rectangle((330, 100, 590, 160), 12, fill=rgb("#183B2E", 235), outline=rgb("#E6C84A"), width=2)
tx(sc, (460, 130), "Stunned: turn skipped", 18, "#F5F3EA", "mm"); S.alpha_composite(sc, (x, y + 4))
tx(S, (x + 4, y + 262), "Turn order", 14, TS)
for i, (nm, n, slowed) in enumerate((("03", "03", False), ("01", "01", False), ("02", "02", True), ("05", "05", False))):
    bx = x + 6 + i * 74; card(S, (bx, y + 282, bx + 66, y + 346), radius=10, border=D["gold"] if i == 0 else X["border"], bw=3 if i == 0 else 1, sh=False); S.alpha_composite(P(nm, 52), (bx + 7, y + 286))
    if slowed: S.alpha_composite(sicon("slow", 2, 24), (bx + 24, y + 328))
tx(S, (x + 320, y + 300), "Slow: position is the ENGINE's turn order,", 14, D["text_primary"], "lm"); tx(S, (x + 320, y + 322), "not decorative; icon + turns left.", 14, D["text_primary"], "lm")
# ---- E. Faint (C6, C7) + party panel ----
x, y, w, h = panel(668, 596, 612, 400, "E. Faint, not 'defeat' (C6, C7, C11)", "Player Beast greys and stays in the party panel, dimmed, 'Fainted'.")
sc = scene(TW, 210).crop((0, 0, TW, 210)); put(sc, dim(B("01")), 160, 190 , 110); put(sc, B("03"), 440, 175, 130)
ImageDraw.Draw(sc).line((120, 170, 200, 170), fill=rgb("#B9CBBE", 140), width=2); tx(sc, (160, 20), "Faint", 18, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E"); S.alpha_composite(sc, (x, y + 4))
for i, (n, nm, hp, f) in enumerate((("01", "PH Sprigdeer", 0, True), ("02", "PH Mudhorn", 61, False), ("05", "PH Sparkeel", 40, False))):
    bx = x + i * 198; card(S, (bx, y + 224, bx + 188, y + 300), radius=12, sh=False, border=X["border"])
    sp = P(n, 54); sp = dim(sp, .6) if f else sp; S.alpha_composite(sp, (bx + 8, y + 235)); tx(S, (bx + 70, y + 240), nm, 14, D["disabled_text"] if f else D["text_primary"]); 
    if f: badge(S, (bx + 70, y + 262), "Fainted", D["disabled_text"], D["disabled_bg"], h=24, fs=12)
    else: bar(S, (bx + 70, y + 268, bx + 178, y + 282), hp / 82)
tx(S, (x + 4, y + 316), "Wording: Beasts faint; 'Defeat' is only the Tamer losing.", 14, TS)
# ---- F. Capture (no container) (C9-C12, V1-V11) ----
x, y, w, h = panel(1296, 596, 584, 400, "F. Use Capsule: one roll, no device (C9-C12)", "Same build-up for both outcomes; only the reveal differs.")
for i, (txt, col) in enumerate((("It broke free!", "#E7EDE5"), ("Captured!", "#D8C28E"))):
    sc = scene(280, 200).crop((0, 0, 280, 200)); put(sc, B("03"), 130 if i == 0 else 100, 170, 120)
    if i == 0:
        ring(sc, (130, 110), 70, 70, "#D9F3EA", 3, 160); tx(sc, (130, 22), txt, 16, col, "mm", stroke=3, stroke_fill="#183B2E")
    else:
        ring(sc, (100, 110), 70, 70, "#D9F3EA", 3, 90)
        for k in range(6): a = k * math.pi / 3; glow(sc, (int(100 + 40 * math.cos(a)), int(110 + 40 * math.sin(a))), 7, "#D9F3EA", 200)
        pb = put(sc, dim(B("05"), .9), 225, 150, 70); tx(sc, (225, 80), "leaving", 12, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E"); ImageDraw.Draw(sc).line((190, 165, 255, 165), fill=rgb("#D9F3EA", 150), width=2); tx(sc, (130, 22), txt + "  needs taming", 15, col, "mm", stroke=3, stroke_fill="#183B2E")
    S.alpha_composite(sc, (x + i * 292, y + 4))
button(S, (x + 4, y + 224, x + 284, y + 274), "Use Capsule  x3", "normal", "primary", 19); tx(S, (x + 296, y + 250), "Count drops either way (V7).", 14, D["text_primary"], "lm")
tx(S, (x + 4, y + 290), "Ring around the body (never at ground, not gold). Capsule TBD, not drawn.", 14, TS); tx(S, (x + 4, y + 312), "Chance = band hint only; roll/chance/variance never shown.", 14, TS)
# ---- G. Damage numbers + default target (C4, C14, DES §6) ----
x, y, w, h = panel(40, 1012, 1240, 300, "G. Damage notes and default target (C4, C14, section 6)", "Dark-outlined numbers; Guarded/Defending note is text; row names always shown; default target has a marker.")
sc = scene(1210, 190).crop((0, 0, 1210, 190)); 
for i, (n, row, sc_) in enumerate((("03", "Front", .8), ("01", "Mid", .64), ("05", "Back", .52))):
    hh = int(330 * sc_ * .5); b = put(sc, B(n), 110 + i * 300, 150, hh); tx(sc, (110 + i * 300, 172), f"{row}", 15, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
    if i == 0:
        bx = b; d3 = ImageDraw.Draw(sc)
        for (px, py, ddx, ddy) in ((bx[0] - 6, bx[1] - 6, 1, 1), (bx[2] + 6, bx[1] - 6, -1, 1), (bx[0] - 6, bx[3] + 6, 1, -1), (bx[2] + 6, bx[3] + 6, -1, -1)): d3.line((px, py + 22 * ddy, px, py, px + 22 * ddx, py), fill=rgb("#D8A64B"), width=4)
        tx(sc, (110, 8), "Default target", 14, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
num(sc, (940, 40), "6", 34, "#F2D58A", "Guarded"); num(sc, (1090, 40), "12", 34, "#F2D58A", "Strong +25%"); num(sc, (820, 40), "3", 22, "#C9D2CB", "Resisted -20%"); tx(sc, (1110, 120), "rows 0.8 / 0.64 / 0.52 are depth only", 13, "#F5F3EA", "mm", stroke=3, stroke_fill="#183B2E")
S.alpha_composite(sc, (x, y + 4))
# ---- H. Notes ----
x, y, w, h = panel(1296, 1012, 584, 300, "Colour-blind / accessibility", None)
for i, l in enumerate(("Every status differs by SHAPE and a turn number.", "Strong/Resisted use mark + text, never colour alone.", "Shake and flash are switchable; none carries information.", "Check with a colour-blind simulator: NOT done yet.")): tx(S, (x + 6, y + i * 34 + 6), "- " + l, 15, D["text_primary"])
tx(S, (W - 20, H - 14), "MOCKUP - PROPOSED - stand-in fonts - neutral scene tile (background not yet chosen)", 12, D["text_secondary"], "rb")
S = S.crop((0, 0, W, 1340)); S.convert("RGB").save(os.path.join(os.path.dirname(__file__), "ui_vfx_corrections_v2.png")); print("ok", S.size)
