#!/usr/bin/env python3
"""Beast collection/detail + Wallet/history mockups v1 (PROPOSED). Follows DES UX docs (documentation/design/ux/). 0 credits.
All values are PLACEHOLDER layout values. No BE->PHP figure appears anywhere (Q-E1)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png")
OUT = os.path.dirname(__file__); W, H = 1920, 1080
def base():
    bg = Image.open(SR).convert("RGB"); s = H / bg.height; bg = bg.resize((round(bg.width * s), H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).convert("RGBA"); bg.alpha_composite(Image.new("RGBA", (W, H), (20, 12, 6, 170))); return bg
def portrait(n, size): return Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((size, size), Image.LANCZOS)
def topbar(img, title_):
    panel(img, (0, 0, W, 72), fill=T["panel_deep"], radius=0, studs=False, alpha=245)
    text(img, (40, 36), title_, F(30, "serif"), T["gold_hi"], "lm")
    x = 1380
    img.alpha_composite(currency_icon("BC", 36), (x, 18)); text(img, (x + 46, 36), "1,250 BC", F(22, "bold"), T["text"], "lm")
    img.alpha_composite(currency_icon("BE", 36), (x + 220, 18)); text(img, (x + 266, 36), "3 BE", F(22, "bold"), T["text"], "lm")
    button(img, (1800, 12, 1890, 60), "Back", "normal", fs=18)
def stamp(img): text(img, (W - 20, H - 14), "MOCKUP v1 - PROPOSED - placeholder values - follows DES UX flows, not approved", F(12), T["text2"], "rb", shadow=True)

# ================= Beast collection + details =================
img = base(); topbar(img, "Collection")
tabs = [("All", True, "6"), ("Tamed", False, "4"), ("Captured", False, "2")]
x = 40
for n, sel, ct in tabs:
    panel(img, (x, 92, x + 150, 138), fill=T["panel_raised"] if sel else T["panel_deep"], border=T["gold_hi"] if sel else "#4B4033", radius=8, studs=False, glow=T["gold"] if sel else None)
    text(img, (x + 75, 115), f"{n}  {ct}", F(19, "serif"), T["gold_hi"] if sel else T["text2"], "mm"); x += 160
text(img, (540, 115), "6 / 100 Beasts", F(16, "bold"), T["text2"], "lm")
beasts = [("01", "PH_Sprigdeer", "Flora", "Common", 7, "tamed"), ("02", "PH_Mudhorn", "Terra", "Common", 7, "tamed"), ("05", "PH_Sparkeel", "Volt", "Rare", 5, "tamed"), ("04", "PH_Sailback", "Aqua", "Common", 5, "tamed"),
          ("03", "PH_Hoodfang", "Venom", "Common", 6, "captured"), ("06", "PH_Scalewall", "Mecha", "Rare", 4, "captured")]
for i, (n, nm, el, ra, lv, st) in enumerate(beasts):
    cx, cy = 40 + (i % 3) * 262, 160 + (i // 3) * 330; sel = nm == "PH_Hoodfang"
    panel(img, (cx, cy, cx + 246, cy + 314), fill=T["panel_raised"], border=T["gold_hi"] if sel else T["bronze"], radius=12, glow=T["gold"] if sel else None, studs=False)
    p = portrait(n, 218); bgc = Image.new("RGBA", p.size, rgb("#2B2118")); bgc.alpha_composite(p)
    if st == "captured": bgc = ImageChops.multiply(bgc, Image.new("RGBA", bgc.size, (190, 190, 190, 255)))
    img.alpha_composite(bgc, (cx + 14, cy + 14)); ImageDraw.Draw(img).rectangle((cx + 14, cy + 14, cx + 231, cy + 231), outline=rgb(T["bronze"]), width=2)
    img.alpha_composite(element_icon(el, 40), (cx + 8, cy + 8)); img.alpha_composite(rarity_gem(ra, 36), (cx + 202, cy + 8))
    text(img, (cx + 14, cy + 242), nm, F(19, "serif"), T["text"]); text(img, (cx + 232, cy + 244), f"Lv {lv}", F(16, "bold"), T["text2"], "ra", shadow=False)
    if st == "tamed": badge(img, (cx + 14, cy + 276), "Tamed", T["good"], icon=None)
    else:
        lk = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); ld = ImageDraw.Draw(lk); ld.rectangle((3, 7, 13, 14), fill=rgb(T["warn"])); ld.arc((4, 1, 12, 10), 180, 360, fill=rgb(T["warn"]), width=2)
        badge(img, (cx + 14, cy + 276), "Captured - can't battle", T["warn"], icon=lk, fs=12)
# detail panel (captured Hoodfang selected): DES taming_purchase.md
dx = 860; panel(img, (dx, 92, 1880, 1044), radius=14)
img.alpha_composite(element_icon("Venom", 56), (dx + 28, 112)); text(img, (dx + 100, 116), "PH_Hoodfang", F(38, "serif"), T["gold_hi"])
text(img, (dx + 102, 166), "Venom  -  Common", F(16), T["text2"], shadow=False)
img.alpha_composite(rarity_gem("Common", 44), (dx + 910 - 44, 116)); text(img, (dx + 960, 168), "Common", F(14, "bold"), T["text2"], "ra", shadow=False)
p = portrait("03", 380); bgc = Image.new("RGBA", p.size, rgb("#1C150F")); bgc.alpha_composite(p); img.alpha_composite(bgc, (dx + 28, 214)); ImageDraw.Draw(img).rectangle((dx + 28, 214, dx + 407, 593), outline=rgb(T["gold"]), width=3)
text(img, (dx + 28, 610), "Lv 6", F(26, "serif"), T["text"]); bar(img, (dx + 110, 616, dx + 407, 632), .45, "exp"); text(img, (dx + 410, 624), "EXP", F(12, "bold"), T["text2"], "lm", shadow=False)
text(img, (dx + 28, 660), "HP", F(16, "bold"), T["text2"], shadow=False); bar(img, (dx + 70, 662, dx + 407, 680), .78); text(img, (dx + 395, 671), "28/36", F(12, "bold"), "#FFFFFF", "rm", stroke=2)
for i, (k, v) in enumerate((("ATK", 13), ("DEF", 7), ("SPD", 11))): panel(img, (dx + 28 + i * 126, 706, dx + 28 + i * 126 + 116, 764), fill=T["panel_raised"], radius=8, studs=False); text(img, (dx + 86 + i * 126, 722), k, F(13, "bold"), T["text2"], "mm", shadow=False); text(img, (dx + 86 + i * 126, 746), str(v), F(22, "bold"), T["text"], "mm")
text(img, (dx + 28, 784), "Values shown are placeholders from the server.", F(12), T["text_off"], shadow=False)
# right column: state banner, cards, actions
rx = dx + 450
panel(img, (rx, 214, rx + 540, 330), fill=T["panel_deep"], border=T["warn"], radius=10, studs=False)
lk = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); ld = ImageDraw.Draw(lk); ld.rectangle((5, 13, 25, 27), fill=rgb(T["warn"])); ld.arc((8, 2, 22, 20), 180, 360, fill=rgb(T["warn"]), width=4); img.alpha_composite(lk, (rx + 16, 232))
text(img, (rx + 58, 236), "Captured - can't battle yet", F(21, "serif"), T["warn"]); text(img, (rx + 20, 276), "Pay the taming price to make this Beast yours.", F(15), T["text"], shadow=False); text(img, (rx + 20, 300), "Paid in PHP. Not paid yet: you were not charged.", F(13), T["text2"], shadow=False)
text(img, (rx, 348), "CARDS", F(13, "bold"), T["text2"], shadow=False)
for i, (nm, el, ap, lvl) in enumerate((("Fang Strike", "Venom", 2, 1), ("Card 2", "Venom", 2, 5), ("Card 3", "Venom", 3, 12))):
    cx = rx + i * 182; locked = lvl > 6; panel(img, (cx, 370, cx + 170, 490), fill="#241D16" if locked else T["panel_raised"], border="#4B4033" if locked else T["bronze"], radius=8, studs=False)
    img.alpha_composite(element_icon(el, 32), (cx + 6, 376)); text(img, (cx + 42, 392), nm if not locked else "Locked", F(12, "serif"), T["text"] if not locked else T["text_off"], "lm", shadow=False)
    ImageDraw.Draw(img).polygon([(cx + 150, 378), (cx + 164, 392), (cx + 150, 406), (cx + 136, 392)], fill=rgb(T["gold"] if not locked else "#4B4033")); text(img, (cx + 150, 392), str(ap), F(13, "bold"), T["panel"] if not locked else T["text_off"], "mm", shadow=False)
    text(img, (cx + 85, 450), "Unlocked" if not locked else f"Unlocks at Lv {lvl}", F(12), T["text2"] if not locked else T["text_off"], "mm", shadow=False)
text(img, (rx, 504), "Card names beyond the first are placeholders here (see data/cards).", F(11), T["text_off"], shadow=False)
# actions
button(img, (rx, 540, rx + 540, 604), "Tame  -  \u20b1300", "selected", sub=None, fs=26)
text(img, (rx + 270, 622), "Price comes from the server by rarity; you see it again before paying.", F(12), T["text2"], "mm", shadow=False)
button(img, (rx, 656, rx + 262, 704), "Add to party", "disabled", fs=18); button(img, (rx + 278, 656, rx + 540, 704), "Harvest", "disabled", fs=18)
text(img, (rx, 718), "Add to party: after taming.   Harvest: unlocks at Level 10 (tamed Beasts only).", F(12), T["text2"], shadow=False)
panel(img, (rx, 756, rx + 540, 1010), fill=T["panel_deep"], radius=10, studs=False)
text(img, (rx + 18, 770), "HARVEST - how it will look for a tamed Beast L10+ (see Harvest confirmation)", F(12, "bold"), T["text2"], shadow=False)
wi = Image.new("RGBA", (28, 28), (0, 0, 0, 0)); wd = ImageDraw.Draw(wi); wd.polygon([(14, 2), (26, 26), (2, 26)], fill=rgb(T["bad"])); wd.text((14, 19), "!", font=F(15, "bold"), fill=rgb("#1C150F"), anchor="mm")
for i, ln in enumerate(("Harvesting is PERMANENT.", "This Beast cannot be recovered, traded back or re-tamed.")): img.alpha_composite(wi, (rx + 18, 800 + i * 36)); text(img, (rx + 56, 814 + i * 36), ln, F(16, "bold") if i == 0 else F(15), T["text"], "lm", shadow=False)
text(img, (rx + 18, 884), "You receive: 1 BE   (reference value, not a payout)", F(15), T["text"], shadow=False)
button(img, (rx + 18, 930, rx + 200, 984), "Cancel", "selected", fs=18); button(img, (rx + 220, 930, rx + 522, 984), "Hold to harvest", "normal", fs=18)
text(img, (rx + 18, 992), "Cancel is the default focus. Hold 1.5 s to confirm.", F(11), T["text2"], shadow=False)
stamp(img); img.convert("RGB").save(os.path.join(OUT, "ui_collection_mockup_v1.png"))

# ================= Wallet + purchase history =================
img = base(); topbar(img, "Wallet")
def card_(x, y, w, h, kind, title_, amt, note, btns):
    panel(img, (x, y, x + w, y + h), radius=14)
    ic = currency_icon(kind, 84); img.alpha_composite(ic, (x + 28, y + 28)); text(img, (x + 134, y + 28), title_, F(18, "bold"), T["text2"], shadow=False)
    text(img, (x + 134, y + 62), amt, F(48, "serif"), T["gold_hi"] if kind == "BC" else "#F8C9D5"); text(img, (x + 134, y + 126), note, F(15), T["text"], shadow=False)
    for i, (lb, st) in enumerate(btns): button(img, (x + 28 + i * 240, y + h - 76, x + 28 + i * 240 + 224, y + h - 28), lb, st, fs=17)
card_(40, 92, 520, 250, "BC", "BC  -  Gained in play", "1,250 BC", "Earned in play. Spent on Healing Potions.", [("Activity", "normal")])
card_(580, 92, 520, 250, "BE", "BE  -  From harvesting", "3 BE", "Earned only by harvesting.", [("Activity", "normal"), ("Withdraw", "normal")])
# activity
panel(img, (40, 362, 1100, 600), radius=12); text(img, (66, 376), "RECENT ACTIVITY  (server entries, newest first)", F(13, "bold"), T["text2"], shadow=False); ImageDraw.Draw(img).line((66, 400, 1074, 400), fill=rgb(T["bronze"]), width=1)
rows = [("BC", "+40 BC", "Battle reward", "21 Dec 14:12"), ("BC", "-500 BC", "Healing Potion", "21 Dec 13:50"), ("BE", "+2 BE", "Harvest: PH_Hoodfang", "21 Dec 11:02"), ("BC", "+25 BC", "Discovery", "21 Dec 10:40")]
for i, (k, a_, why, dt) in enumerate(rows):
    y = 414 + i * 42; img.alpha_composite(currency_icon(k, 28), (66, y)); text(img, (108, y + 14), a_, F(19, "bold"), T["text"], "lm"); text(img, (270, y + 14), why, F(16), T["text"], "lm", shadow=False); text(img, (1070, y + 14), dt, F(14), T["text2"], "rm", shadow=False)
text(img, (1074, 376), "BE reference values are not payouts.", F(12), T["text2"], "ra", shadow=False)
# closed withdrawal modal-like card (DES withdrawal.md mode 1)
panel(img, (40, 620, 1100, 1044), radius=14)
text(img, (66, 636), "WITHDRAW BE  -  closed mode (all of VS-1)", F(13, "bold"), T["text2"], shadow=False)
ImageDraw.Draw(img).line((66, 660, 1074, 660), fill=rgb(T["bronze"]), width=1)
panel(img, (360, 690, 780, 1000), fill=T["panel_raised"], radius=12, glow=None)
text(img, (570, 722), "Withdraw BE", F(26, "serif"), T["gold_hi"], "mm"); ImageDraw.Draw(img).line((390, 746, 750, 746), fill=rgb(T["bronze"]), width=2)
for i, ln in enumerate(("Withdrawals aren't open yet.", "When they open you'll need a verified", "account. Cash-outs are in PHP, minimum", "\u20b11,000 before the 10% fee.", "Your BE stays safe in your wallet.")): text(img, (570, 782 + i * 28), ln, F(16, "bold") if i == 0 else F(15), T["text"], "mm", shadow=False)
button(img, (440, 930, 700, 982), "Back to Wallet", "selected", fs=18)
text(img, (66, 700), "Shown while withdrawals are off", F(13), T["text2"], shadow=False); text(img, (66, 722), "or not configured.", F(13), T["text2"], shadow=False)
text(img, (66, 760), "No BE-to-PHP figure, no", F(13), T["text2"], shadow=False); text(img, (66, 782), "example amount, no 'worth'", F(13), T["text2"], shadow=False); text(img, (66, 804), "line (Q-E1 is open).", F(13), T["text2"], shadow=False)
text(img, (810, 700), "Open mode (quote, verify, confirm,", F(13), T["text2"], shadow=False); text(img, (810, 722), "status) is designed after the director", F(13), T["text2"], shadow=False); text(img, (810, 744), "answers Q-E1, Q-A1 and Q-P1.", F(13), T["text2"], shadow=False)
# purchase history (right)
panel(img, (1120, 92, 1880, 1044), radius=14); text(img, (1148, 108), "PURCHASE HISTORY", F(13, "bold"), T["text2"], shadow=False)
for i, (nm, sel) in enumerate((("All", True), ("Beasts", False), ("Items", False), ("Problems", False))):
    x = 1148 + i * 172; panel(img, (x, 136, x + 160, 178), fill=T["panel_raised"] if sel else T["panel_deep"], border=T["gold_hi"] if sel else "#4B4033", radius=8, studs=False, glow=T["gold"] if sel else None); text(img, (x + 80, 157), nm, F(17, "serif"), T["gold_hi"] if sel else T["text2"], "mm")
hist = [("21 Dec 14:05", "Taming: PH_Hoodfang (Common)", "P300", "Completed", T["good"], "#A7F2"), ("21 Dec 13:40", "First Beast: PH_Sprigdeer", "P300", "Completed", T["good"], "#A7E9"), ("20 Dec 18:02", "Beast Candy x1", "P350", "Not completed", T["text2"], "#A6C0"),
        ("20 Dec 16:30", "Taming: PH_Sparkeel (Rare)", "P600", "Waiting for payment", T["warn"], "#A5B1"), ("19 Dec 09:12", "Taming: PH_Mudhorn", "P300", "Under review", T["info"], "#A3D4")]
for i, (dt, nm, am, stt, col, rc) in enumerate(hist):
    y = 196 + i * 118; panel(img, (1140, y, 1860, y + 104), fill=T["panel_raised"], radius=10, studs=False)
    text(img, (1162, y + 16), nm, F(19, "serif"), T["text"]); text(img, (1162, y + 50), dt, F(14), T["text2"], shadow=False); text(img, (1162, y + 74), "Receipt " + rc, F(13), T["text_off"], shadow=False)
    text(img, (1838, y + 16), am.replace("P", "\u20b1"), F(26, "bold"), T["gold_hi"], "ra")
    glyph = {"Completed": "check", "Not completed": "dash", "Waiting for payment": "clock", "Under review": "eye"}[stt]
    gi = Image.new("RGBA", (22, 22), (0, 0, 0, 0)); gd = ImageDraw.Draw(gi); c = rgb(col)
    if glyph == "check": gd.line((4, 12, 9, 17, 18, 5), fill=c, width=3)
    elif glyph == "dash": gd.line((4, 11, 18, 11), fill=c, width=3)
    elif glyph == "clock": gd.ellipse((2, 2, 20, 20), outline=c, width=2); gd.line((11, 6, 11, 11, 15, 13), fill=c, width=2)
    else: gd.ellipse((1, 6, 21, 16), outline=c, width=2); gd.ellipse((8, 8, 14, 14), fill=c)
    badge(img, (1838 - 190, y + 62), stt, col, icon=gi, fs=12); 
text(img, (1148, 800), "", F(10)); button(img, (1148, 800, 1400, 848), "Load more", "normal", fs=17)
text(img, (1148, 870), "Read-only list from server records. No 'total spent' line.", F(13), T["text2"], shadow=False)
text(img, (1148, 894), "Rewards in BC or BE never appear here. Referral commissions are on their own screen.", F(13), T["text2"], shadow=False)
stamp(img); img.convert("RGB").save(os.path.join(OUT, "ui_wallet_mockup_v1.png")); print("ok")
