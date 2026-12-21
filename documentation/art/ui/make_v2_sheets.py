#!/usr/bin/env python3
"""Moodboard, colour token sheet, component sheet v2 (PROPOSED). The HIRAYA WILDLANDS logo file was NOT available to ART: a labelled slot is shown, no logo is drawn or invented."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui2_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png"); OUT = os.path.dirname(__file__); TS = "#5B685F"
def page(w, h, title_, sub_):
    im = Image.new("RGBA", (w, h), rgb(D["bg_primary"])); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 88), fill=rgb(D["surface_dark"])); glowline(im, 40, w - 40, 88, D["mystic_teal"], 2)
    tx(im, (40, 44), title_, 32, D["text_on_dark"], "lm", kind="serif"); tx(im, (w - 40, 44), sub_, 14, D["gold_light"], "rm", kind="sans"); return im
def label(im, xy, s): tx(im, xy, s.upper(), 13, D["text_secondary"] if False else TS)
def P(n, s): return Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((s, s), Image.LANCZOS)

# ============ colour tokens ============
t = page(1920, 1330, "COLOUR SYSTEM  -  NATUREBOUND FUTURISM v2", "PROPOSED - not approved - 12 element accents unchanged (ART-001)")
label(t, (40, 112), "Directive tokens (11)")
names = list(D)[:11]
for i, n in enumerate(names):
    x = 40 + (i % 6) * 308; y = 136 + (i // 6) * 150; card(t, (x, y, x + 292, y + 134), radius=12)
    ImageDraw.Draw(t).rounded_rectangle((x + 12, y + 12, x + 280, y + 70), 8, fill=rgb(T[n]), outline=rgb(X["border_strong"]))
    tx(t, (x + 14, y + 84), n, 16, D["text_primary"]); tx(t, (x + 14, y + 108), T[n].upper(), 14, TS, kind="sans")
label(t, (40, 448), "Derived tokens added by ART (needed to pass contrast, hover and danger states)")
for i, n in enumerate(["border", "border_strong", "gold_text", "teal_text", "danger", "danger_bg", "text_on_dark2", "emerald_hi", "disabled_bg", "disabled_text", "ally", "foe"]):
    x = 40 + (i % 6) * 308; y = 472 + (i // 6) * 82; card(t, (x, y, x + 292, y + 70), radius=10, sh=False)
    ImageDraw.Draw(t).rounded_rectangle((x + 10, y + 10, x + 70, y + 60), 8, fill=rgb(T[n]), outline=rgb(X["border_strong"])); tx(t, (x + 82, y + 20), n, 15, D["text_primary"]); tx(t, (x + 82, y + 44), T[n].upper(), 13, TS, kind="sans")
ImageDraw.Draw(t).rounded_rectangle((40, 640, 80, 664), 6, fill=rgb(TS), outline=rgb(X["border_strong"])); tx(t, (92, 652), "text_secondary_aa  #5B685F  (replaces text_secondary for small body text)", 15, D["text_primary"], "lm")
label(t, (40, 690), "Measured contrast (WCAG ratio; 4.5 = body AA, 3.0 = large text and UI parts)")
pairs = [("text_primary / surface_primary", "text_primary", "surface_primary"), ("text_primary / bg_primary", "text_primary", "bg_primary"), ("text_secondary / surface_primary", "text_secondary", "surface_primary"), ("text_secondary / bg_primary", "text_secondary", "bg_primary"), ("text_secondary / surface_secondary", "text_secondary", "surface_secondary"),
         ("text_secondary_aa / bg_primary", None, "bg_primary"), ("text_secondary_aa / surface_secondary", None, "surface_secondary"), ("bg_primary / forest_green", "bg_primary", "forest_green"), ("bg_primary / emerald (primary button)", "bg_primary", "emerald"), ("gold / surface_primary", "gold", "surface_primary"),
         ("gold_text / surface_primary", "gold_text", "surface_primary"), ("gold / forest_green", "gold", "forest_green"), ("gold_light / forest_green", "gold_light", "forest_green"), ("mystic_teal / surface_primary", "mystic_teal", "surface_primary"), ("teal_text / surface_primary", "teal_text", "surface_primary"),
         ("mystic_teal / forest_green", "mystic_teal", "forest_green"), ("danger / surface_primary", "danger", "surface_primary"), ("text_on_dark2 / forest_green", "text_on_dark2", "forest_green"), ("disabled_text / disabled_bg (disabled only)", "disabled_text", "disabled_bg")]
for i, (nm, a, b) in enumerate(pairs):
    ca = TS if a is None else T[a]; r = contrast(ca, T[b]); x = 40 + (i % 2) * 610; y = 714 + (i // 2) * 34; ok = r >= 4.5; ok3 = r >= 3.0
    tx(t, (x, y), nm, 15, D["text_primary"], kind="sans"); tx(t, (x + 400, y), f"{r:.1f}:1", 15, D["text_primary"]); badge(t, (x + 460, y - 4), "AA text" if ok else ("large/UI only" if ok3 else "FAIL"), D["emerald"] if ok else (X["gold_text"] if ok3 else X["danger"]), fs=12, h=24)
tx(t, (1290, 714), "Findings", 18, D["text_primary"])
for i, s_ in enumerate(["- text_secondary fails 4.5:1 on bg_primary (4.3) and on surface_secondary (4.0):", "  use text_secondary_aa for any text under 18 px.", "- gold #B88D43 is 3.0:1 on white: decoration, borders, large text only.", "  Gold TEXT on light uses gold_text #8A6422 (5.3:1).", "- mystic_teal is 2.4:1 on white: lines, glows, energy only; never text on light.", "  On dark green it is 5.1:1 and may carry small accents.", "- Red is used only for danger; plain red text is 5.7:1 on white.", "- Disabled text is below 3:1 by intent and never carries needed info."]):
    tx(t, (1290, 748 + i * 28), s_, 14, D["text_primary"], kind="sans")
label(t, (40, 1090), "Element accents (unchanged): icon medallion keeps each silhouette; medallion is forest green with a gold ring so all 12 read on light and dark surfaces")
for i, n in enumerate(EL):
    x = 40 + i * 154; card(t, (x, 1116, x + 144, 1240), radius=12, sh=False); t.alpha_composite(element_icon(n, 64), (x + 40, 1126)); tx(t, (x + 72, 1208), n, 14, D["text_primary"], "mm")
    ImageDraw.Draw(t).rectangle((x + 20, 1222, x + 124, 1230), fill=rgb(EL[n]))
tx(t, (40, 1280), "Rule: element colour = gameplay identity only. It is never reused for UI states (success/danger/selection), and the UI palette never tints a Beast.", 15, D["text_primary"], kind="sans")
t.convert("RGB").save(os.path.join(OUT, "ui_colour_tokens_v2.png"))

# ============ components ============
c = page(1920, 1500, "UI COMPONENT SAMPLES  -  v2", "PROPOSED - stand-in fonts - placeholder values")
label(c, (40, 112), "Buttons: normal / hover / pressed / selected / disabled")
for i, st in enumerate(["normal", "hover", "pressed", "selected", "disabled"]): button(c, (40 + i * 230, 136, 40 + i * 230 + 210, 190), st.capitalize(), st, "primary")
for i, st in enumerate(["normal", "hover", "pressed", "selected", "disabled"]): button(c, (40 + i * 230, 204, 40 + i * 230 + 210, 258), st.capitalize(), st, "secondary")
button(c, (40, 272, 250, 326), "Confirm", "normal", "primary"); button(c, (270, 272, 480, 326), "Cancel", "normal", "secondary"); button(c, (500, 272, 710, 326), "Harvest", "normal", "danger"); button(c, (730, 272, 940, 326), "Hold to harvest", "hover", "danger", fs=17)
tx(c, (960, 300), "Green = primary. Gold = selected.", 14, TS, "lm", kind="sans")
dark_panel(c, (1200, 130, 1880, 330), 14); button(c, (1224, 160, 1424, 212), "On dark", "normal", "ghost"); button(c, (1444, 160, 1644, 212), "On dark hover", "hover", "ghost", fs=16); button(c, (1224, 232, 1424, 284), "Disabled", "disabled", "ghost")
label(c, (40, 356), "Tabs and navigation")
tabs(c, (40, 380), [("Beasts", True), ("Cards", False), ("Items", False), ("Quests", False)], 150, 44)
dark_panel(c, (700, 372, 1300, 440), 14, ticks=False)
for i, (nm, sel) in enumerate([("Home", False), ("Collection", True), ("Wallet", False), ("Network", False)]): tx(c, (740 + i * 140, 406), nm, 17, D["gold_light"] if sel else D["text_on_dark2"], "lm"); ImageDraw.Draw(c).rectangle((740 + i * 140, 424, 740 + i * 140 + 90, 427), fill=rgb(D["gold"])) if sel else None
label(c, (40, 468), "Bars (HP high / mid / low with hatching / EXP) and AP energy")
for i, f in enumerate((.82, .42, .18)): bar(c, (40, 494 + i * 30, 340, 512 + i * 30), f)
bar(c, (40, 586, 340, 604), .55, "exp"); dark_panel(c, (380, 488, 640, 620), 12, ticks=False)
for i, f in enumerate((.82, .42, .18)): bar(c, (400, 510 + i * 30, 620, 526 + i * 30), f, dark=True)
ap_hex(c, (60, 650), 4, 6, 13, dark=False); tx(c, (280, 650), "AP 4 / 6", 18, D["text_primary"], "lm"); dark_panel(c, (380, 636, 640, 672), 10, ticks=False); ap_hex(c, (396, 654), 4, 6, 10)
label(c, (680, 468), "Status chips (shape + turns)")
for i, n in enumerate(["Burn", "Poison", "Stun", "Guard", "Empower", "Slow"]): status_chip(c, (680 + (i % 3) * 110, 494 + (i // 3) * 54), n, 2); tx(c, (684 + (i % 3) * 110, 522 + (i // 3) * 54), n, 11, TS, kind="sans")
label(c, (1040, 468), "Badges and toasts")
badge(c, (1040, 494), "Tamed", D["emerald"], bg="#E7EDE5"); badge(c, (1130, 494), "Captured", X["gold_text"], bg="#FBF3E1"); badge(c, (1240, 494), "Under review", X["teal_text"], bg="#E4F3EF")
card(c, (1040, 534, 1380, 590), radius=12, border=D["emerald"]); ImageDraw.Draw(c).polygon([(1064, 548), (1076, 562), (1064, 576), (1052, 562)], fill=rgb(D["emerald"])); tx(c, (1092, 562), "Beast added to your collection", 16, D["text_primary"], "lm", kind="sans")
card(c, (1040, 604, 1380, 660), radius=12, border=X["danger"]); ImageDraw.Draw(c).polygon([(1064, 618), (1078, 644), (1050, 644)], fill=rgb(X["danger"])); tx(c, (1092, 632), "Connection lost. Retrying...", 16, D["text_primary"], "lm", kind="sans")
label(c, (1420, 468), "Tooltip")
card(c, (1420, 494, 1880, 640), radius=12); c.alpha_composite(element_icon("Terra", 30), (1436, 506)); tx(c, (1478, 510), "PH_Horn Ram", 18, D["text_primary"]); tx(c, (1436, 552), "Damage 14 to the Front enemy.", 15, D["text_primary"], kind="sans"); tx(c, (1436, 576), "Terra vs Flora: Resisted -20%", 15, X["gold_text"]); tx(c, (1436, 604), "Costs 2 AP", 14, TS, kind="sans")
# modal
label(c, (40, 696), "Modal (paid / destructive: Cancel is default focus)")
shadow(c, (40, 722, 560, 960), 16, 16, 8, 80); card(c, (40, 722, 560, 960), radius=16, sh=False)
ImageDraw.Draw(c).rounded_rectangle((40, 722, 560, 780), 16, fill=rgb(D["surface_dark"])); ImageDraw.Draw(c).rectangle((40, 760, 560, 780), fill=rgb(D["surface_dark"])); glowline(c, 60, 540, 780, D["mystic_teal"], 2)
tx(c, (300, 752), "Leave the battle?", 22, D["text_on_dark"], "mm", kind="serif"); tx(c, (300, 830), "Your Beasts will not gain EXP.", 17, D["text_primary"], "mm", kind="sans")
button(c, (70, 886, 290, 940), "Stay", "selected", "secondary"); button(c, (310, 886, 530, 940), "Flee", "normal", "primary")
# card (collection)
label(c, (600, 696), "Card - placeholder art")
acx, acy, acw, ach = 600, 722, 250, 330; card(c, (acx, acy, acx + acw, acy + ach), radius=16, border=X["border_strong"])
art = card_art(acw - 16, 188, "Terra"); m = Image.new("L", art.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 11, fill=255); c.paste(art, (acx + 8, acy + 8), m)
c.alpha_composite(element_icon("Terra", 42), (acx + 2, acy + 2)); pts = [(acx + acw - 34 + 24 * math.cos(math.radians(60 * j + 30)), acy + 34 + 24 * math.sin(math.radians(60 * j + 30))) for j in range(6)]; ImageDraw.Draw(c).polygon(pts, fill=rgb(D["mystic_teal"]), outline=rgb(D["forest_green"])); tx(c, (acx + acw - 34, acy + 34), "2", 24, D["forest_green"], "mm")
tx(c, (acx + acw // 2, acy + 228), "PH_Horn Ram", 20, D["text_primary"], "mm"); tx(c, (acx + acw // 2, acy + 260), "Deal 14 damage to the", 14, TS, "mm", kind="sans"); tx(c, (acx + acw // 2, acy + 280), "first enemy in line.", 14, TS, "mm", kind="sans"); tx(c, (acx + acw // 2, acy + 312), "Unlocks at Lv 1", 13, TS, "mm", kind="sans")
label(c, (900, 696), "Element medallions (12), rarity gems (5), currencies")
for i, n in enumerate(EL): c.alpha_composite(element_icon(n, 56), (900 + (i % 6) * 82, 722 + (i // 6) * 84)); tx(c, (928 + (i % 6) * 82, 780 + (i // 6) * 84), n, 11, D["text_primary"], "mm", kind="sans")
for i, n in enumerate(RAR): c.alpha_composite(rarity_gem(n, 50), (900 + i * 100, 904)); tx(c, (925 + i * 100, 962), n, 12, D["text_primary"], "mm", kind="sans")
c.alpha_composite(currency_icon("BC", 52), (900, 990)); tx(c, (962, 1016), "1,250 BC", 22, D["text_primary"], "lm"); c.alpha_composite(currency_icon("BE", 52), (1140, 990)); tx(c, (1202, 1016), "3 BE", 22, D["text_primary"], "lm")
ImageDraw.Draw(c).rounded_rectangle((1340, 990, 1410, 1060), 12, outline=rgb(X["border_strong"]), width=2); tx(c, (1375, 1025), "TBD", 15, TS, "mm"); tx(c, (1424, 1025), "capsule item: appearance TBD (DES / director)", 14, TS, "lm", kind="sans")
label(c, (40, 1000), "Luminous accents (restrained)")
card(c, (40, 1026, 560, 1100), radius=12); glowline(c, 60, 540, 1040, D["mystic_teal"], 2); tx(c, (300, 1074), "Divider: thin teal line that fades at both ends", 14, TS, "mm", kind="sans")
dark_panel(c, (40, 1120, 560, 1200), 14); tx(c, (300, 1160), "Dark panel with gold corner ticks (emphasis only)", 15, D["text_on_dark"], "mm", kind="sans")
label(c, (40, 1232), "Responsive and touch review (PROPOSED; ENG owns behaviour)")
rows_ = [("Desktop 1920x1080 (design canvas)", "Buttons 44-56 px, body text >= 15 px, labels >= 18 px, panel density as battle/collection mockups."),
         ("Android landscape 2340x1080, 2.625 px/dp", "Touch target >= 126 px (48 dp); text >= 30 px for numerals, >= 34 px labels (about 13 dp); 96 px side safe area; bottom inset 36 px; no hover-only info."),
         ("Phone with 16:9 (1920x1080 at 2.0 px/dp)", "Touch target >= 96 px; same layout as desktop with larger buttons; log collapses to a button."),
         ("Battle HUD rule", "Top strip + lower dock <= 30 % of height on Android; names move to tap/focus; at least 55 % of the screen shows the battlefield."),
         ("Modals", "Max 60 % of width, Cancel left, primary right on desktop; full-width bottom sheet on phones for purchase and harvest.")]
for i, (a, b) in enumerate(rows_): tx(c, (40, 1262 + i * 40), a, 15, D["text_primary"]); tx(c, (520, 1262 + i * 40), b, 14, TS, kind="sans")
c.convert("RGB").save(os.path.join(OUT, "ui_components_v2.png"))

# ============ moodboard ============
m = page(1920, 1080, "UI MOODBOARD  -  NATUREBOUND FUTURISM", "PROPOSED - needs director review")
b = Image.open(SR).convert("RGB").resize((700, 402), Image.LANCZOS); card(m, (40, 112, 740, 514), radius=16); mm_ = Image.new("L", (700, 402), 0); ImageDraw.Draw(mm_).rounded_rectangle((0, 0, 699, 401), 16, fill=255); m.paste(b, (40, 112), mm_)
label(m, (40, 524), "Painted world (SR-01, approved reference)")
for i, n in enumerate(("01", "02", "03", "05")):
    p = P(n, 150); bgc = Image.new("RGBA", p.size, rgb("#E7EDE5")); bgc.alpha_composite(p); mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 149, 149), 14, fill=255); card(m, (770 + i * 165, 112, 770 + i * 165 + 150, 262), radius=14, sh=True); m.paste(bgc, (770 + i * 165, 112), mk)
label(m, (770, 274), "Beast paint quality the UI must sit beside")
# logo slot
card(m, (1440, 112, 1880, 262), radius=14, border=D["gold_light"]); tx(m, (1660, 160), "LOGO REFERENCE", 18, D["text_primary"], "mm"); tx(m, (1660, 192), "File not available to ART in this session.", 14, TS, "mm", kind="sans"); tx(m, (1660, 214), "Palette taken from the directive's description.", 14, TS, "mm", kind="sans"); tx(m, (1660, 238), "Please commit the logo to client/assets/brand/.", 13, X["gold_text"], "mm", kind="sans")
# palette strip
label(m, (770, 310), "Palette (from the directive)")
for i, n in enumerate(["bg_primary", "surface_secondary", "forest_green", "emerald", "gold", "gold_light", "mystic_teal", "text_primary"]):
    x = 770 + i * 138; ImageDraw.Draw(m).rounded_rectangle((x, 334, x + 128, 400), 10, fill=rgb(T[n]), outline=rgb(X["border_strong"])); tx(m, (x + 4, 408), n, 11, D["text_primary"], kind="sans"); tx(m, (x + 4, 424), T[n].upper(), 11, TS, kind="sans")
# sample UI strip
label(m, (770, 460), "Interface language sample")
card(m, (770, 484, 1880, 640), radius=16)
d = ImageDraw.Draw(m); d.rounded_rectangle((770, 484, 1880, 536), 16, fill=rgb(D["surface_dark"])); d.rectangle((770, 520, 1880, 536), fill=rgb(D["surface_dark"])); glowline(m, 790, 1860, 536, D["mystic_teal"], 2); tx(m, (800, 510), "Collection", 22, D["text_on_dark"], "lm", kind="serif")
tabs(m, (800, 556), [("All", True), ("Tamed", False), ("Captured", False)], 120, 40, 16)
m.alpha_composite(element_icon("Flora", 44), (1230, 554)); m.alpha_composite(rarity_gem("Common", 36), (1286, 558)); bar(m, (1340, 566, 1520, 582), .8); button(m, (1560, 556, 1700, 604), "Add to party", "normal", "primary", fs=16); button(m, (1716, 556, 1850, 604), "Details", "normal", "secondary", fs=16)
label(m, (40, 660), "Principles (PROPOSED)")
pts = ["1. Light, clean surfaces (ivory, white, sage) with forest-green headers and docks: a polished modern game UI, not a parchment prop.", "2. Gold marks importance and selection; mystic teal marks magic and interaction. Red is reserved for danger.", "3. Thin borders, restrained shadows, short corner ticks and fine teal lines: futuristic only in geometry (hex AP, facets), never in clutter.",
       "4. The painted world keeps its soul: the UI frames Beasts and VFX, does not compete with them, and never re-tints them.", "5. Colour is never the only signal: element silhouettes, status glyphs, rarity gems, hatched low HP, arrow-and-text matchup tags.", "6. Cleaner than the logo: no ornate frames; the logo's gold and foliage appear as accents, not as borders everywhere."]
for i, s_ in enumerate(pts): tx(m, (40, 686 + i * 30), s_, 15, D["text_primary"], kind="sans")
card(m, (40, 890, 940, 1040), radius=14); tx(m, (62, 906), "THE CREATIVE TEST", 14, TS); tx(m, (62, 934), "Beside the logo and the painted wilderness, does the UI feel like the same game?", 17, D["text_primary"], kind="sans")
tx(m, (62, 966), "Open for the director: the logo was not available to ART, so the logo match is unchecked.", 15, X["gold_text"], kind="sans"); tx(m, (62, 996), "Painted world match: checked in the battle mockup, where the UI sits on SR-01.", 14, TS, kind="sans")
card(m, (980, 890, 1880, 1040), radius=14); tx(m, (1002, 906), "WHAT THIS IS NOT", 14, TS)
for i, s_ in enumerate(["Medieval: no parchment fields, wood grain, heavy filigree or runes.", "Sci-fi dashboard: no neon, holograms, scanlines or dense data grids.", "Generic web admin: no flat grey tables or default blue controls."]): tx(m, (1002, 936 + i * 30), "-  " + s_, 15, D["text_primary"], kind="sans")
m.convert("RGB").save(os.path.join(OUT, "ui_moodboard_v2.png")); print("ok")
