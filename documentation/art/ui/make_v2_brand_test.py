#!/usr/bin/env python3
"""Creative test v2 (PROPOSED): logo + painted wilderness + UI side by side. Logo file is the director-supplied asset, unmodified (cropped/scaled for display only)."""
import os, sys, textwrap
sys.path.insert(0, os.path.dirname(__file__))
from ui2_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png"); OUT = os.path.dirname(__file__); TS = "#5B685F"
W, H = 1920, 1080; im = Image.new("RGBA", (W, H), rgb(D["bg_primary"]))
lg = Image.open(f"{R}/documentation/art/brand_source/hiraya_logo_v1.webp").convert("RGBA").crop((200, 0, 1574, 887))
# left: logo on painted forest (title-screen style)
b = Image.open(SR).convert("RGB"); s = max(940 / b.width, 1000 / b.height); b = b.resize((round(b.width * s), round(b.height * s)), Image.LANCZOS); b = b.crop(((b.width - 940) // 2, 0, (b.width - 940) // 2 + 940, 1000)).convert("RGBA")
sh = Image.new("RGBA", b.size, (12, 44, 33, 0)); a = np.zeros((1000, 940), np.uint8)
for y in range(1000): a[y, :] = int(np.interp(y, [0, 300, 700, 1000], [90, 20, 20, 150]))
sh.putalpha(Image.fromarray(a)); b.alpha_composite(sh); l2 = lg.copy(); l2.thumbnail((820, 530)); b.alpha_composite(l2, ((940 - l2.width) // 2, 80))
button(b, (250, 700, 690, 770), "Play", "normal", "primary", fs=26); button(b, (250, 790, 690, 850), "Account", "normal", "ghost", fs=20); button(b, (250, 866, 690, 926), "Settings", "normal", "ghost", fs=20)
tx(b, (470, 960), "Title screen STYLE sample only - no flow defined by DES", 13, "#FFFFFF", "mm", kind="sans", stroke=2)
card(im, (30, 30, 990, 1050), radius=18, sh=True); mk = Image.new("L", b.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 939, 999), 14, fill=255); im.paste(b, (40, 40), mk)
# right: UI sample panel
card(im, (1020, 30, 1890, 1050), radius=18)
ImageDraw.Draw(im).rounded_rectangle((1020, 30, 1890, 104), 18, fill=rgb(D["surface_dark"])); ImageDraw.Draw(im).rectangle((1020, 80, 1890, 104), fill=rgb(D["surface_dark"])); glowline(im, 1040, 1870, 104, D["mystic_teal"], 2)
tx(im, (1050, 68), "Collection", 28, D["text_on_dark"], "lm", kind="serif"); l3 = lg.copy(); l3.thumbnail((110, 66)); im.alpha_composite(l3, (1760, 36))
tabs(im, (1050, 126), [("All", True), ("Tamed", False), ("Captured", False)], 130, 42, 16)
def P(n, sz): return Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((sz, sz), Image.LANCZOS)
for i, (n, nm, el, ra) in enumerate([("02", "PH_Mudhorn", "Terra", "Common"), ("05", "PH_Sparkeel", "Volt", "Rare")]):
    x = 1050 + i * 400; card(im, (x, 190, x + 380, 560), radius=16); p = P(n, 296); bgc = Image.new("RGBA", p.size, rgb(D["surface_secondary"])); bgc.alpha_composite(p); mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 295, 295), 12, fill=255); im.paste(bgc, (x + 42, 200), mk)
    im.alpha_composite(element_icon(el, 44), (x + 10, 196)); im.alpha_composite(rarity_gem(ra, 40), (x + 322, 202)); tx(im, (x + 22, 516), nm, 20, D["text_primary"]); badge(im, (x + 262, 512), "Tamed", D["emerald"], bg="#E7EDE5")
tx(im, (1050, 590), "Creative test: do the logo, the painted wilderness and the UI belong to one game?", 18, D["text_primary"], kind="bold")
rows = ["Shared: forest green, gold, cream, teal glow lines, leaf and mountain world, luminous geometry (logo arcs ~ UI glow lines and hex pips).", "Shared: gold used as the premium accent; cream as the light text colour.",
        "Different on purpose: the logo is ornate, glossy and highly saturated; the UI is flat, light and calm so it stays readable.", "Gap found: logo teal #44DFD4, gold #DCAD55, green #0C2C21 are brighter/deeper than the UI tokens. Proposed: add `glow_teal #44DFD4` (dark panels only) and `gold_bright #DCAD55` (dark panels, large text) from the logo.", "Logo note: its transparency is a rough blob (soft dark halo, alpha never fully opaque): it is clean on forest green, smudged on ivory. Use it on dark green or the painted background; a true cutout is needed for light surfaces (request below)."]
for i, r_ in enumerate(rows):
    y = 628 + i * 66
    for j, line in enumerate(textwrap.wrap(r_, 96)): tx(im, (1050, y + j * 20), line, 14, TS if i != 3 else X["gold_text"], kind="sans")
tx(im, (1050, 960), "PROPOSED - not approved. Logo file unmodified in client/assets/brand/.", 13, TS, kind="sans")
im.convert("RGB").save(os.path.join(OUT, "ui_brand_test_v2.png")); print("ok")
