#!/usr/bin/env python3
"""Moodboard + component sample sheets v1 (PROPOSED). Procedural; 0 credits."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png")
OUT = os.path.dirname(__file__)
def canvas(w, h, col=T["panel_deep"]): return Image.new("RGBA", (w, h), rgb(col))
def title(img, xy, s, sz=26): text(img, xy, s, F(sz, "serif"), T["gold_hi"])
def sub(img, xy, s): text(img, xy, s, F(13, "bold"), T["text2"], shadow=False)

# ================= components =================
c = canvas(1920, 1180); title(c, (40, 24), "HIRAYA WILDLANDS UI - COMPONENT SAMPLES v1 (PROPOSED)", 30)
text(c, (40, 66), "Stand-in fonts (DejaVu). Proposed final: Alegreya family. Placeholder card art, placeholder numbers. Not approved.", F(14), T["text2"], shadow=False)
# colour tokens
sub(c, (40, 100), "COLOUR TOKENS")
tok = [("panel", T["panel"]), ("panel_raised", T["panel_raised"]), ("panel_deep", T["panel_deep"]), ("bronze", T["bronze"]), ("gold", T["gold"]), ("gold_hi", T["gold_hi"]), ("text", T["text"]), ("text2", T["text2"]), ("text_off", T["text_off"]),
       ("good", T["good"]), ("warn", T["warn"]), ("bad", T["bad"]), ("info", T["info"]), ("ally", T["ally"]), ("foe", T["foe"])]
for i, (n, h) in enumerate(tok):
    x = 40 + i * 122; ImageDraw.Draw(c).rounded_rectangle((x, 124, x + 110, 176), 6, fill=rgb(h), outline=rgb(T["bronze"]), width=2)
    text(c, (x, 182), n, F(12, "bold"), T["text"], shadow=False); text(c, (x, 198), h.upper(), F(12), T["text2"], shadow=False)
    if n.startswith("text") : pass
# contrast table text
cr = [("text on panel", T["text"], T["panel"]), ("text2 on panel", T["text2"], T["panel"]), ("text_off on panel", T["text_off"], T["panel"]), ("gold_hi on panel", T["gold_hi"], T["panel"]), ("panel on gold (cost gem)", T["panel"], T["gold"])]
for i, (n, a, b) in enumerate(cr): text(c, (40 + i * 370, 224), f"{n}: {contrast(a, b):.1f}:1", F(14), T["text"], shadow=False)
# buttons
sub(c, (40, 262), "BUTTONS - normal / hover / pressed / selected / disabled")
for i, st in enumerate(["normal", "hover", "pressed", "selected", "disabled"]): button(c, (40 + i * 235, 288, 40 + i * 235 + 215, 340), st.capitalize(), st)
button(c, (40, 354, 255, 406), "Confirm", "selected"); button(c, (275, 354, 490, 406), "Cancel", "normal")
# tabs
sub(c, (1260, 262), "TABS")
for i, (nm, sel) in enumerate([("Beasts", True), ("Cards", False), ("Items", False), ("Quests", False)]):
    x = 1260 + i * 150; panel(c, (x, 288, x + 142, 334), fill=T["panel_raised"] if sel else T["panel_deep"], border=T["gold_hi"] if sel else "#4B4033", radius=8, studs=False, glow=T["gold"] if sel else None)
    text(c, (x + 71, 311), nm, F(20, "serif"), T["gold_hi"] if sel else T["text2"], "mm")
text(c, (1260, 350), "Selected tab: lighter fill + gold edge + gold text (not colour alone)", F(12), T["text2"], shadow=False)
# bars
sub(c, (40, 430), "BARS - HP high / mid / low (low gets hatching) - EXP - AP pips")
for i, f in enumerate((.82, .42, .18)): bar(c, (40, 458 + i * 30, 340, 476 + i * 30), f)
bar(c, (40, 552, 340, 570), .55, "exp"); text(c, (360, 462), "high >50%", F(12), T["text2"], shadow=False); text(c, (360, 492), "mid 25-50%", F(12), T["text2"], shadow=False); text(c, (360, 522), "low <=25% + hatching", F(12), T["text2"], shadow=False)
ap_pips(c, (60, 600), 4, 6, r=13); text(c, (260, 600), "AP 4 / 6", F(18, "bold"), T["gold_hi"], "lm")
# status chips
sub(c, (520, 430), "STATUS CHIPS - shape + number, colour is secondary")
for i, n in enumerate(["Burn", "Poison", "Stun", "Guard", "Empower", "Slow"]):
    status_chip(c, (520 + (i % 3) * 110, 458 + (i // 3) * 40), n, 2); text(c, (580 + (i % 3) * 110, 469 + (i // 3) * 40), "", F(10))
    text(c, (522 + (i % 3) * 110, 484 + (i // 3) * 40), n, F(11), T["text2"], shadow=False)
# panel/modal
sub(c, (40, 640), "PANEL / MODAL")
panel(c, (40, 664, 520, 900), radius=14); text(c, (280, 692), "Leave the battle?", F(26, "serif"), T["gold_hi"], "mm"); ImageDraw.Draw(c).line((80, 716, 480, 716), fill=rgb(T["bronze"]), width=2)
ImageDraw.Draw(c).polygon([(280, 710), (286, 716), (280, 722), (274, 716)], fill=rgb(T["gold"]))
text(c, (280, 760), "Your Beasts will not gain EXP.", F(16), T["text"], "mm", shadow=False)
button(c, (70, 830, 270, 880), "Stay", "selected"); button(c, (290, 830, 490, 880), "Flee", "normal")
# tooltip + toast
sub(c, (560, 640), "TOOLTIP / TOAST")
panel(c, (560, 664, 900, 790), radius=8, alpha=245, studs=False); img_ic = element_icon("Terra", 28); c.alpha_composite(img_ic, (574, 676))
text(c, (612, 680), "PH_Horn Ram", F(18, "serif")); text(c, (574, 716), "Damage 14 to the Front enemy.", F(14), T["text"], shadow=False); text(c, (574, 740), "Terra vs Flora: Resisted -20%", F(14), T["warn"], shadow=False); text(c, (574, 764), "Costs 2 AP", F(13), T["text2"], shadow=False)
panel(c, (560, 810, 900, 870), radius=10, border=T["good"], studs=False); ImageDraw.Draw(c).polygon([(584, 826), (596, 840), (584, 854), (572, 840)], fill=rgb(T["good"])); text(c, (612, 840), "Beast added to your collection", F(16), T["text"], "lm", shadow=False)
panel(c, (560, 880, 900, 940), radius=10, border=T["bad"], studs=False); ImageDraw.Draw(c).polygon([(584, 896), (598, 922), (570, 922)], fill=rgb(T["bad"])); text(c, (612, 910), "Connection lost. Retrying...", F(16), T["text"], "lm", shadow=False)
# card sample
sub(c, (940, 640), "CARD (collection view) - placeholder art")
x, y, w, h = 940, 664, 250, 340
panel(c, (x, y, x + w, y + h), fill=T["panel_raised"], radius=12, studs=False)
art = Image.new("RGBA", (w - 20, 160)); ad = np.zeros((160, w - 20, 4), np.uint8)
for yy in range(160): ad[yy, :, :3] = np.array(rgb(EL["Terra"])[:3]) * (.55 - .25 * yy / 160); ad[yy, :, 3] = 255
art = Image.fromarray(ad, "RGBA"); ic = element_icon("Terra", 100, ring=False); ic.putalpha(ic.getchannel("A").point(lambda v: int(v * .55))); art.alpha_composite(ic, ((w - 20 - 100) // 2, 30)); c.alpha_composite(art, (x + 10, y + 46))
text(c, (x + w // 2, y + 28), "PH_Horn Ram", F(18, "serif"), T["text"], "mm"); c.alpha_composite(element_icon("Terra", 36), (x - 6, y - 8))
d = ImageDraw.Draw(c); d.polygon([(x + w - 26, y - 14), (x + w + 8, y + 18), (x + w - 26, y + 50), (x + w - 60, y + 18)], fill=rgb(T["gold"]), outline=rgb("#5A3F1E")); text(c, (x + w - 26, y + 18), "2", F(26, "bold"), T["panel"], "mm", shadow=False)
for i, t_ in enumerate(["Deal 14 damage to the", "first enemy in line.", "", "Lv 1  -  Cooldown 0"]): text(c, (x + w // 2, y + 232 + i * 24), t_, F(14), T["text"] if i < 2 else T["text2"], "mm", shadow=False)
text(c, (x + w // 2, y + 322), "RARITY: TBD (DES)", F(12, "bold"), T["text_off"], "mm", shadow=False)
# elements
sub(c, (1230, 640), "12 ELEMENT ICONS - 12 distinct silhouettes + colour + name")
for i, n in enumerate(EL):
    xx = 1230 + (i % 6) * 112; yy = 668 + (i // 6) * 118; c.alpha_composite(element_icon(n, 72), (xx + 14, yy)); text(c, (xx + 50, yy + 82), n, F(14, "bold"), T["text"], "mm", shadow=False)
# colour-blind simulation strip of icons (deuteranopia approx)
sub(c, (1230, 920), "ICONS UNDER SIMULATED DEUTERANOPIA / GRAYSCALE (shape must still separate)")
M = np.array([[.625, .375, 0], [.7, .3, 0], [0, .3, .7]])
strip = Image.new("RGBA", (6 * 112 * 1, 90), (0, 0, 0, 0))
row = Image.new("RGBA", (12 * 54, 56), rgb(T["panel_deep"]))
for i, n in enumerate(EL): row.alpha_composite(element_icon(n, 48), (i * 54 + 3, 4))
a = np.array(row).astype(float); sim = a.copy(); sim[..., :3] = np.clip(a[..., :3] @ M.T, 0, 255); c.alpha_composite(Image.fromarray(sim.astype(np.uint8)), (1230, 944))
g = np.array(row).astype(float); gy = g[..., :3].mean(axis=2, keepdims=True); g[..., :3] = gy; c.alpha_composite(Image.fromarray(g.astype(np.uint8)), (1230, 1008))
# footer
sub(c, (40, 940), "SCALE (PROPOSED)"); 
for i, ln in enumerate(["Design at 1920x1080. Min touch target 48 px (about 9 mm on a phone). Body text >= 18 px, secondary >= 14 px at 1080p.", "Windows and Android landscape share one layout; safe-area margin 24 px; all panels are 9-patch, icons are 64 px with 32 px mips."]):
    text(c, (40, 968 + i * 26), ln, F(14), T["text"], shadow=False)
sub(c, (40, 1040), "RARITY GEMS (names CA; look PROPOSED) - shape + pips + colour + label")
for i, n in enumerate(RAR): c.alpha_composite(rarity_gem(n, 56), (40 + i * 130, 1066)); text(c, (68 + i * 130, 1136), f"{n}", F(13, "bold"), T["text"], "mm", shadow=False)
sub(c, (740, 1040), "CURRENCY ICONS - BC copper coin / BE rose crystal (never share colour or shape)")
c.alpha_composite(currency_icon("BC", 64), (740, 1066)); text(c, (816, 1098), "1,250 BC", F(22, "bold"), T["text"], "lm"); c.alpha_composite(currency_icon("BE", 64), (1000, 1066)); text(c, (1076, 1098), "3 BE", F(22, "bold"), T["text"], "lm")
sub(c, (1260, 1040), "PLACEHOLDER: capsule item (appearance TBD - DES/director)")
ImageDraw.Draw(c).rounded_rectangle((1260, 1066, 1330, 1136), 10, outline=rgb(T["text_off"]), width=2); text(c, (1295, 1101), "TBD", F(16, "bold"), T["text_off"], "mm", shadow=False)
c.convert("RGB").save(os.path.join(OUT, "ui_components_v1.png"))

# ================= moodboard =================
m = canvas(1920, 1080, "#1C150F"); title(m, (40, 24), "UI VISUAL DIRECTION - MOODBOARD v1 (PROPOSED)", 30)
text(m, (40, 66), "Built from approved game art + the existing Style Guide. No new image generation. Needs director review.", F(14), T["text2"], shadow=False)
bgm = Image.open(SR).convert("RGB").resize((620, 356), Image.LANCZOS); m.paste(bgm, (40, 110)); sub(m, (40, 472), "WORLD ANCHOR: SR-01 forest (approved reference)")
x = 690
for n in ("01", "02", "03", "05"):
    p = Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((170, 170), Image.LANCZOS)
    bg_ = Image.new("RGBA", (170, 170), rgb(T["panel"])); bg_.alpha_composite(p); m.alpha_composite(bg_, (x, 110)); ImageDraw.Draw(m).rectangle((x, 110, x + 169, 279), outline=rgb(T["bronze"]), width=2); x += 180
sub(m, (690, 290), "BEAST PAINT QUALITY the UI must sit beside: soft edges, warm key light, no black outlines")
# materials
sub(m, (690, 330), "MATERIALS (procedural swatches)")
def swatch(x, y, kind):
    w, h = 170, 130; rng = np.random.RandomState(x + y); a = np.zeros((h, w, 3))
    if kind == "wood":
        for xx in range(w): a[:, xx, :] = np.array(rgb("#3A2D20")[:3]) * (.85 + .15 * np.sin(xx / 6 + rng.rand() * 3))
        a += rng.normal(0, 4, (h, w, 1))
    elif kind == "parchment":
        base = np.array(rgb("#E8D8B2")[:3], float); a[:] = base; a += rng.normal(0, 5, (h, w, 1)); yy, xx = np.mgrid[0:h, 0:w]; v = np.minimum.reduce([xx, w - xx, yy, h - yy]) / 30; a *= (.72 + .28 * np.clip(v, 0, 1))[..., None]
    elif kind == "bronze":
        yy = np.linspace(0, 1, h)[:, None, None]; a[:] = np.array(rgb("#8A6B3E")[:3]) * (.7 + .5 * np.abs(np.sin(yy * 5))); a += rng.normal(0, 3, (h, w, 1))
    else:
        yy = np.linspace(0, 1, h)[:, None, None]; a[:] = np.array(rgb("#D6A94A")[:3]) * (.75 + .4 * np.abs(np.sin(yy * 7)))
    m.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y)); ImageDraw.Draw(m).rectangle((x, y, x + w - 1, y + h - 1), outline=rgb("#000000"), width=1)
for i, (k, n) in enumerate([("wood", "Dark wood: panels"), ("parchment", "Parchment: text, card faces"), ("bronze", "Bronze: frames, dividers"), ("gold", "Gold: highlights")]):
    swatch(690 + i * 180, 356, k); text(m, (690 + i * 180, 492), n, F(11), T["text2"], shadow=False)
# do / dont + principles
sub(m, (40, 520), "DIRECTION (PROPOSED)")
pts = ["1. Warm dark wood panels with bronze frames and small gold studs; the painted world stays the star.", "2. Parchment cream only for text and card faces; never large cream fields over gameplay.",
       "3. Saturated colour is reserved for the 12 elements, HP and status. Everything else stays earthy.", "4. Every colour signal has a shape twin (element icon silhouettes, status glyphs, hatched low HP).",
       "5. Ornament is restrained: corner studs, one divider motif, soft inner shadow. No heavy filigree over play areas.", "6. Painterly softness: no black outlines (a thin dark edge only on small icons, per the Style Guide).",
       "7. Nothing from other creature-collection games: no ball/capsule motifs, no copied layouts or terms.", "8. Battle UI sits in the lower 25% and the top strip, so painted Beasts and VFX keep the centre."]
for i, p_ in enumerate(pts): text(m, (40, 548 + i * 30), p_, F(15), T["text"], shadow=False)
# mini preview of panel language
panel(m, (40, 810, 640, 1030), radius=12); text(m, (60, 828), "PANEL LANGUAGE", F(22, "serif"), T["gold_hi"]); ImageDraw.Draw(m).line((60, 862, 620, 862), fill=rgb(T["bronze"]), width=2)
text(m, (60, 880), "Primary text  #F3E7CF on #2B2118", F(18), T["text"], shadow=False); text(m, (60, 910), "Secondary text for labels and hints", F(16), T["text2"], shadow=False)
button(m, (60, 950, 260, 1000), "Select", "selected"); button(m, (280, 950, 480, 1000), "Back", "normal")
for i, n in enumerate(list(EL)[:12]): m.alpha_composite(element_icon(n, 48), (690 + (i % 6) * 60, 810 + (i // 6) * 60))
sub(m, (690, 940), "Elements: icon shape + accent colour + label"); 
panel(m, (1100, 810, 1880, 1030), radius=12)
text(m, (1120, 826), "WHAT WE ARE NOT MAKING", F(18, "serif"), T["gold_hi"])
for i, t_ in enumerate(["Generic dashboard: flat grey cards, thin sans-serif, blue accents.", "Neon sci-fi glow, glassmorphism, or sharp black-outlined cartoon chrome.", "Heavy gothic filigree or fantasy runes that reduce readability.", "Pixel UI. The game is painted 2D."]): text(m, (1120, 862 + i * 34), "-  " + t_, F(15), T["text"], shadow=False)
m.convert("RGB").save(os.path.join(OUT, "ui_moodboard_v1.png"))
print("ok")
