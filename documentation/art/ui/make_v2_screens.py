#!/usr/bin/env python3
"""Collection/detail and Wallet/history mockups v2 (PROPOSED), light theme. Follows DES UX docs. Placeholder values. No BE->PHP figure (Q-E1)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui2_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.dirname(__file__); W, H = 1920, 1080; TS = "#5B685F"
def P(n, s): return Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((s, s), Image.LANCZOS)
def page(title_, active):
    im = Image.new("RGBA", (W, H), rgb(D["bg_primary"])); a = np.array(im).astype(float)
    yy = np.linspace(0, 1, H)[:, None, None]; a[..., :3] = a[..., :3] * (1 - .05 * yy) + np.array(rgb(D["surface_secondary"])[:3]) * .05 * yy; im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 76), fill=rgb(D["surface_dark"])); glowline(im, 40, W - 40, 76, D["mystic_teal"], 2)
    tx(im, (40, 38), title_, 32, D["text_on_dark"], "lm", kind="serif")
    for i, nm in enumerate(["Home", "Collection", "Wallet", "Network", "Center"]):
        x = 420 + i * 150; sel = nm == active; tx(im, (x, 38), nm, 19, D["gold_light"] if sel else D["text_on_dark2"], "lm")
        if sel: d.rectangle((x, 58, x + 90, 61), fill=rgb(D["gold"]))
    im.alpha_composite(currency_icon("BC", 34), (1300, 21)); tx(im, (1344, 38), "1,250 BC", 20, D["text_on_dark"], "lm"); im.alpha_composite(currency_icon("BE", 34), (1490, 21)); tx(im, (1534, 38), "3 BE", 20, D["text_on_dark"], "lm")
    button(im, (1790, 14, 1890, 62), "Back", "normal", "ghost", fs=17); return im
def stamp(im): tx(im, (W - 20, H - 12), "MOCKUP v2 - NATUREBOUND FUTURISM - PROPOSED - placeholder values - follows DES UX flows - not approved", 12, TS, "rb", kind="sans")
# ================= collection =================
img = page("Collection", "Collection")
tabs(img, (40, 98), [("All  6", True), ("Tamed  4", False), ("Captured  2", False)], 150, 44, 17); tx(img, (520, 120), "6 / 100 Beasts", 16, TS, "lm")
beasts = [("01", "PH_Sprigdeer", "Flora", "Common", 7, "tamed"), ("02", "PH_Mudhorn", "Terra", "Common", 7, "tamed"), ("05", "PH_Sparkeel", "Volt", "Rare", 5, "tamed"), ("04", "PH_Sailback", "Aqua", "Common", 5, "tamed"), ("03", "PH_Hoodfang", "Venom", "Common", 6, "captured"), ("06", "PH_Scalewall", "Mecha", "Rare", 4, "captured")]
for i, (n, nm, el, ra, lv, st) in enumerate(beasts):
    cx, cy = 40 + (i % 3) * 262, 164 + (i // 3) * 344; sel = nm == "PH_Hoodfang"
    card(img, (cx, cy, cx + 246, cy + 328), radius=16, border=D["gold"] if sel else X["border"], bw=3 if sel else 1)
    p = P(n, 222); bgc = Image.new("RGBA", p.size, rgb(D["surface_secondary"])); bgc.alpha_composite(p)
    if st == "captured": bgc = ImageChops.multiply(bgc, Image.new("RGBA", bgc.size, (205, 205, 205, 255)))
    mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 221, 221), 12, fill=255); img.paste(bgc, (cx + 12, cy + 12), mk)
    img.alpha_composite(element_icon(el, 40), (cx + 6, cy + 6)); img.alpha_composite(rarity_gem(ra, 36), (cx + 202, cy + 8))
    tx(img, (cx + 14, cy + 246), nm, 18, D["text_primary"]); tx(img, (cx + 232, cy + 248), f"Lv {lv}", 15, TS, "ra")
    if st == "tamed": badge(img, (cx + 14, cy + 284), "Tamed", D["emerald"], bg="#E7EDE5")
    else:
        lk = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); ld = ImageDraw.Draw(lk); ld.rectangle((3, 7, 13, 14), fill=rgb(X["gold_text"])); ld.arc((4, 1, 12, 10), 180, 360, fill=rgb(X["gold_text"]), width=2)
        badge(img, (cx + 14, cy + 284), "Captured - can't battle", X["gold_text"], bg="#FBF3E1", icon=lk, fs=12)
dx = 860; card(img, (dx, 98, 1880, 1046), radius=18)
ImageDraw.Draw(img).rounded_rectangle((dx, 98, 1880, 174), 18, fill=rgb(D["surface_dark"])); ImageDraw.Draw(img).rectangle((dx, 150, 1880, 174), fill=rgb(D["surface_dark"])); glowline(img, dx + 20, 1860, 174, D["mystic_teal"], 2)
img.alpha_composite(element_icon("Venom", 52), (dx + 24, 110)); tx(img, (dx + 90, 136), "PH_Hoodfang", 32, D["text_on_dark"], "lm", kind="serif"); tx(img, (dx + 372, 140), "Venom", 17, D["text_on_dark2"], "lm", kind="sans")
img.alpha_composite(rarity_gem("Common", 40), (dx + 880, 116)); tx(img, (dx + 870, 136), "Common", 16, D["text_on_dark"], "rm", kind="sans")
p = P("03", 392); bgc = Image.new("RGBA", p.size, rgb(D["surface_secondary"])); bgc.alpha_composite(p); mk = Image.new("L", p.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 391, 391), 16, fill=255); img.paste(bgc, (dx + 28, 200), mk); ImageDraw.Draw(img).rounded_rectangle((dx + 28, 200, dx + 420, 592), 16, outline=rgb(D["gold"]), width=2)
tx(img, (dx + 28, 614), "Lv 6", 26, D["text_primary"], kind="serif"); bar(img, (dx + 110, 620, dx + 420, 636), .45, "exp"); tx(img, (dx + 424, 628), "EXP", 12, TS, "lm", kind="sans")
tx(img, (dx + 28, 664), "HP", 16, TS); bar(img, (dx + 70, 666, dx + 420, 684), .78); tx(img, (dx + 408, 675), "28/36", 12, "#FFFFFF", "rm", stroke=2)
for i, (k, v) in enumerate((("ATK", 13), ("DEF", 7), ("SPD", 11))): card(img, (dx + 28 + i * 132, 712, dx + 28 + i * 132 + 122, 772), fill=D["surface_secondary"], radius=10, sh=False); tx(img, (dx + 89 + i * 132, 728), k, 13, TS, "mm", kind="sans"); tx(img, (dx + 89 + i * 132, 754), str(v), 22, D["text_primary"], "mm")
tx(img, (dx + 28, 790), "Values shown are placeholders from the server.", 12, TS, kind="sans")
rx = dx + 456
card(img, (rx, 200, rx + 530, 316), fill="#FBF3E1", border=D["gold"], radius=12, sh=False)
lk = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); ld = ImageDraw.Draw(lk); ld.rectangle((5, 13, 25, 27), fill=rgb(X["gold_text"])); ld.arc((8, 2, 22, 20), 180, 360, fill=rgb(X["gold_text"]), width=4); img.alpha_composite(lk, (rx + 16, 216))
tx(img, (rx + 58, 232), "Captured - can't battle yet", 21, X["gold_text"], "lm"); tx(img, (rx + 20, 266), "Pay the taming price to make this Beast yours.", 15, D["text_primary"], kind="sans"); tx(img, (rx + 20, 290), "Paid in PHP. Not paid yet: you were not charged.", 13, TS, kind="sans")
tx(img, (rx, 336), "CARDS", 13, TS)
for i, (nm, lvl) in enumerate((("Fang Strike", 1), ("Card 2", 5), ("Card 3", 12))):
    cx = rx + i * 180; locked = lvl > 6; card(img, (cx, 358, cx + 170, 474), fill="#E9EEE7" if locked else "#FFFFFF", border=X["border_strong"], radius=12, sh=False)
    img.alpha_composite(element_icon("Venom", 34), (cx + 8, 366)); tx(img, (cx + 50, 384), nm if not locked else "Locked", 13, D["text_primary"] if not locked else X["disabled_text"], "lm", kind="sans")
    hexc = [(cx + 146 + 16 * math.cos(math.radians(60 * j + 30)), 384 + 16 * math.sin(math.radians(60 * j + 30))) for j in range(6)]; ImageDraw.Draw(img).polygon(hexc, fill=rgb(D["mystic_teal"] if not locked else X["disabled_bg"]), outline=rgb(D["forest_green"] if not locked else X["border_strong"])); tx(img, (cx + 146, 384), "2" if lvl < 12 else "3", 15, D["forest_green"] if not locked else X["disabled_text"], "mm")
    tx(img, (cx + 85, 440), "Unlocked" if not locked else f"Unlocks at Lv {lvl}", 12, TS, "mm", kind="sans")
tx(img, (rx, 488), "Card names beyond the first are placeholders here (see data/cards).", 11, TS, kind="sans")
button(img, (rx, 520, rx + 530, 584), "Tame  -  \u20b1300", "normal", "primary", fs=26); tx(img, (rx + 265, 602), "Price comes from the server by rarity; you see it again before paying.", 12, TS, "mm", kind="sans")
button(img, (rx, 632, rx + 258, 680), "Add to party", "disabled", "secondary", fs=18); button(img, (rx + 272, 632, rx + 530, 680), "Harvest", "disabled", "secondary", fs=18)
tx(img, (rx, 696), "Add to party: after taming.   Harvest: unlocks at Level 10 (tamed Beasts only).", 12, TS, kind="sans")
card(img, (rx, 732, rx + 530, 1030), fill="#FFFFFF", border=X["border"], radius=12, sh=False); tx(img, (rx + 18, 746), "HARVEST - preview for a tamed Beast at L10 or higher", 12, TS)
wi = Image.new("RGBA", (28, 28), (0, 0, 0, 0)); wd = ImageDraw.Draw(wi); wd.polygon([(14, 2), (26, 26), (2, 26)], fill=rgb(X["danger"])); wd.text((14, 19), "!", font=font(15, "bold"), fill=rgb("#FFFFFF"), anchor="mm")
for i, ln in enumerate(("Harvesting is PERMANENT.", "This Beast cannot be recovered, traded back or re-tamed.")): img.alpha_composite(wi, (rx + 18, 778 + i * 36)); tx(img, (rx + 56, 792 + i * 36), ln, 16 if i == 0 else 15, X["danger"] if i == 0 else D["text_primary"], "lm", kind="bold" if i == 0 else "sans")
tx(img, (rx + 18, 866), "You receive: 1 BE   (reference value, not a payout)", 15, D["text_primary"], kind="sans")
button(img, (rx + 18, 920, rx + 200, 974), "Cancel", "selected", "secondary", fs=18); button(img, (rx + 220, 920, rx + 512, 974), "Hold to harvest", "normal", "danger", fs=18)
tx(img, (rx + 18, 988), "Cancel is the default focus. Press and hold 1.5 s to confirm.", 11, TS, kind="sans")
stamp(img); img.convert("RGB").save(os.path.join(OUT, "ui_collection_mockup_v2.png"))
# ================= wallet =================
img = page("Wallet", "Wallet")
def cur(x, y, w, h, kind, title_, amt, note, btns, tint):
    card(img, (x, y, x + w, y + h), radius=18); ImageDraw.Draw(img).rounded_rectangle((x, y, x + w, y + 8), 4, fill=rgb(tint))
    img.alpha_composite(currency_icon(kind, 84), (x + 28, y + 36)); tx(img, (x + 134, y + 34), title_, 17, TS); tx(img, (x + 134, y + 68), amt, 52, D["text_primary"], kind="serif"); tx(img, (x + 134, y + 134), note, 15, TS, kind="sans")
    for i, (lb, st, kd) in enumerate(btns): button(img, (x + 28 + i * 240, y + h - 74, x + 28 + i * 240 + 224, y + h - 26), lb, st, kd, fs=17)
cur(40, 100, 520, 250, "BC", "BC  -  Gained in play", "1,250 BC", "Earned in play. Spent on Healing Potions.", [("Activity", "normal", "secondary")], "#B8733A")
cur(580, 100, 520, 250, "BE", "BE  -  From harvesting", "3 BE", "Earned only by harvesting.", [("Activity", "normal", "secondary"), ("Withdraw", "normal", "secondary")], "#E58FA6")
card(img, (40, 370, 1100, 612), radius=16); tx(img, (66, 388), "RECENT ACTIVITY", 13, TS); tx(img, (1074, 388), "BE reference values are not payouts.", 12, TS, "ra", kind="sans"); ImageDraw.Draw(img).line((66, 412, 1074, 412), fill=rgb(X["border"]), width=1)
for i, (k, a_, why, dt) in enumerate([("BC", "+40 BC", "Battle reward", "21 Dec 14:12"), ("BC", "-500 BC", "Healing Potion", "21 Dec 13:50"), ("BE", "+2 BE", "Harvest: PH_Hoodfang", "21 Dec 11:02"), ("BC", "+25 BC", "Discovery", "21 Dec 10:40")]):
    y = 424 + i * 44; img.alpha_composite(currency_icon(k, 30), (66, y)); tx(img, (112, y + 15), a_, 19, D["text_primary"], "lm"); tx(img, (280, y + 15), why, 16, D["text_primary"], "lm", kind="sans"); tx(img, (1070, y + 15), dt, 14, TS, "rm", kind="sans")
    if i < 3: ImageDraw.Draw(img).line((66, y + 38, 1074, y + 38), fill=rgb(D["surface_secondary"]), width=1)
card(img, (40, 632, 1100, 1046), radius=16); tx(img, (66, 650), "WITHDRAW BE  -  closed mode (all of VS-1)", 13, TS); ImageDraw.Draw(img).line((66, 674, 1074, 674), fill=rgb(X["border"]), width=1)
shadow(img, (360, 700, 780, 1010), 16, 14, 6, 70); card(img, (360, 700, 780, 1010), radius=16, sh=False, border=X["border_strong"]); ImageDraw.Draw(img).rounded_rectangle((360, 700, 780, 756), 16, fill=rgb(D["surface_dark"])); ImageDraw.Draw(img).rectangle((360, 736, 780, 756), fill=rgb(D["surface_dark"])); glowline(img, 380, 760, 756, D["mystic_teal"], 2)
tx(img, (570, 730), "Withdraw BE", 22, D["text_on_dark"], "mm", kind="serif")
for i, ln in enumerate(("Withdrawals aren't open yet.", "When they open you'll need a verified", "account. Cash-outs are in PHP, minimum", "\u20b11,000 before the 10% fee.", "Your BE stays safe in your wallet.")): tx(img, (570, 794 + i * 28), ln, 16 if i == 0 else 15, D["text_primary"], "mm", kind="bold" if i == 0 else "sans")
button(img, (440, 940, 700, 992), "Back to Wallet", "normal", "primary", fs=18)
for i, ln in enumerate(("Shown while withdrawals are off", "or not configured.", "", "No BE-to-PHP figure, no", "example amount, no 'worth'", "line (Q-E1 is open).")): tx(img, (66, 700 + i * 22), ln, 13, TS, kind="sans")
for i, ln in enumerate(("Open mode (quote, verify, confirm,", "status) is designed after the director", "answers Q-E1, Q-A1 and Q-P1.")): tx(img, (810, 700 + i * 22), ln, 13, TS, kind="sans")
card(img, (1120, 100, 1880, 1046), radius=16); tx(img, (1148, 118), "PURCHASE HISTORY", 13, TS)
tabs(img, (1148, 142), [("All", True), ("Beasts", False), ("Items", False), ("Problems", False)], 160, 42, 16)
hist = [("Taming: PH_Hoodfang (Common)", "21 Dec 14:05", "\u20b1300", "Completed", D["emerald"], "#A7F2", "check"), ("First Beast: PH_Sprigdeer", "21 Dec 13:40", "\u20b1300", "Completed", D["emerald"], "#A7E9", "check"), ("Beast Candy x1", "20 Dec 18:02", "\u20b1350", "Not completed", TS, "#A6C0", "dash"),
        ("Taming: PH_Sparkeel (Rare)", "20 Dec 16:30", "\u20b1600", "Waiting for payment", X["gold_text"], "#A5B1", "clock"), ("Taming: PH_Mudhorn (Common)", "19 Dec 09:12", "\u20b1300", "Under review", X["teal_text"], "#A3D4", "eye")]
for i, (nm, dt, am, stt, col, rc, gl) in enumerate(hist):
    y = 204 + i * 114; card(img, (1140, y, 1860, y + 102), fill=D["surface_secondary"] if False else "#FBFBF7", radius=12, sh=False, border=X["border"])
    tx(img, (1162, y + 18), nm, 18, D["text_primary"]); tx(img, (1162, y + 50), dt, 14, TS, kind="sans"); tx(img, (1162, y + 74), "Receipt " + rc, 13, TS, kind="sans"); tx(img, (1838, y + 18), am, 26, D["text_primary"], "ra")
    gi = Image.new("RGBA", (22, 22), (0, 0, 0, 0)); gd = ImageDraw.Draw(gi); c = rgb(col)
    if gl == "check": gd.line((4, 12, 9, 17, 18, 5), fill=c, width=3)
    elif gl == "dash": gd.line((4, 11, 18, 11), fill=c, width=3)
    elif gl == "clock": gd.ellipse((2, 2, 20, 20), outline=c, width=2); gd.line((11, 6, 11, 11, 15, 13), fill=c, width=2)
    else: gd.ellipse((1, 6, 21, 16), outline=c, width=2); gd.ellipse((8, 8, 14, 14), fill=c)
    badge(img, (1838 - 196, y + 62), stt, col, bg="#FFFFFF", icon=gi, fs=12)
button(img, (1148, 790, 1400, 838), "Load more", "normal", "secondary", fs=17)
tx(img, (1148, 864), "Read-only list from server records. No 'total spent' line.", 13, TS, kind="sans"); tx(img, (1148, 888), "Rewards in BC or BE never appear here. Referral commissions are on their own screen.", 13, TS, kind="sans")
stamp(img); img.convert("RGB").save(os.path.join(OUT, "ui_wallet_mockup_v2.png")); print("ok")
