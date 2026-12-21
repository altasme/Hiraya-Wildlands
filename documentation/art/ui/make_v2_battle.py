#!/usr/bin/env python3
"""Battle mockups v2 (PROPOSED): (1) desktop, current DES rules (3 active); (2) 3x3 exploration (NOT a DES rule); (3) Android landscape. 0 credits."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui2_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
B = lambda n: Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__battler.png").convert("RGBA")
P = lambda n, s: Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((s, s), Image.LANCZOS)
V = lambda n: f"{R}/client/assets/vfx/textures/vfx_{n}.png"
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png")
TS = "#5B685F"  # text_secondary_aa (PROPOSED adjusted for 4.5:1 body text)
OUT = os.path.dirname(__file__)
def bg(W, H, dim_bottom=0):
    b = Image.open(SR).convert("RGB"); s = max(W / b.width, H / b.height); b = b.resize((round(b.width * s), round(b.height * s)), Image.LANCZOS)
    b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H)).convert("RGBA"); return b
def place(img, sp, cx, feet, scale=1.0, flip=False, maxw=None, h=None):
    if h: scale = h / sp.height
    if maxw and sp.width * scale > maxw: scale = maxw / sp.width
    sp = sp.transpose(Image.FLIP_LEFT_RIGHT) if flip else sp; sp = sp.resize((round(sp.width * scale), round(sp.height * scale)), Image.LANCZOS)
    img.alpha_composite(sp, (cx - sp.width // 2, feet - sp.height)); return (cx - sp.width // 2, feet - sp.height, cx + sp.width // 2, feet)
def pad(img, cx, cy, w, tint, active=False):
    g = Image.new("RGBA", (w + 60, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((30, 40, w + 30, 90), fill=(10, 30, 22, 110)); d.ellipse((30, 40, w + 30, 90), outline=rgb(tint, 200), width=2)
    if active: d.ellipse((24, 34, w + 36, 96), outline=rgb(D["gold"]), width=4); d.ellipse((22, 32, w + 38, 98), outline=rgb(D["mystic_teal"], 120), width=1)
    img.alpha_composite(g, (cx - w // 2 - 30, cy - 65))
def plate(img, cx, top, name, lv, elem, hp, mx, ap, st=(), foe=False, active=False, target=False, w=290):
    h = 84; x0 = cx - w // 2; y0 = top - h - 12; box = (x0, y0, x0 + w, y0 + h)
    card(img, box, radius=12, border=D["gold"] if active else X["border"], bw=3 if active else 1)
    d = ImageDraw.Draw(img); side = X["foe"] if foe else X["ally"]; d.rounded_rectangle((x0, y0, x0 + 7, y0 + h), 3, fill=rgb(side))
    if foe: d.rectangle((x0 + 1, y0 + 1, x0 + 10, y0 + 10), fill=rgb(side))
    img.alpha_composite(element_icon(elem, 34), (x0 + 16, y0 + 8)); tx(img, (x0 + 58, y0 + 8), name, 17, D["text_primary"]); tx(img, (x0 + w - 12, y0 + 10), f"Lv {lv}", 14, TS, "ra")
    bar(img, (x0 + 58, y0 + 34, x0 + w - 12, y0 + 50), hp / mx); tx(img, (x0 + w - 16, y0 + 42), f"{hp}/{mx}", 11, "#FFFFFF", "rm", stroke=2)
    cx2 = x0 + 58
    for nm, t in st: status_chip(img, (cx2, y0 + 56), nm, t); cx2 += 62
    ap_hex(img, (x0 + w - 12 - 6 * 16 + 4, y0 + 68), ap, 6, 6, dark=False)
    if active:
        ImageDraw.Draw(img).polygon([(cx - 14, y0 - 20), (cx + 14, y0 - 20), (cx, y0 - 4)], fill=rgb(D["gold"]), outline=rgb(D["forest_green"]))
def reticle(img, box, col=X["danger"]):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img)
    for (px, py, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): d.line((px, py + 34 * dy, px, py, px + 34 * dx, py), fill=rgb(col), width=5)
def glow(path, color, size, strength):
    t = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS); a = np.array(t); o = np.zeros_like(a); o[..., :3] = rgb(color)[:3]; o[..., 3] = np.clip(a[..., 3].astype(float) * strength, 0, 255); return Image.fromarray(o.astype(np.uint8), "RGBA")
def hexcost(img, cx, cy, r, n, on=True):
    pts = [(cx + r * math.cos(math.radians(60 * j + 30)), cy + r * math.sin(math.radians(60 * j + 30))) for j in range(6)]
    ImageDraw.Draw(img).polygon(pts, fill=rgb(D["mystic_teal"] if on else X["disabled_bg"]), outline=rgb(D["forest_green"] if on else X["border_strong"])); tx(img, (cx, cy), str(n), int(r * 1.15), D["forest_green"] if on else X["disabled_text"], "mm")
def acard(img, x, y, w, h, name, elem, cost, l1, l2, state="normal", lock=None, fs=1.0):
    sel = state == "selected"; off = -16 if sel else 0; y += off; locked = lock is not None
    card(img, (x, y, x + w, y + h), fill="#FFFFFF" if not locked else "#E9EEE7", radius=14, border=D["gold"] if sel else X["border_strong"], bw=4 if sel else 1)
    if sel: glowline(img, x + 14, x + w - 14, y + h + 2, D["mystic_teal"], 3)
    ah = int(h * .52); art = card_art(w - 16, ah, elem); m = Image.new("L", art.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 9, fill=255)
    if locked: art = ImageChops.multiply(art, Image.new("RGBA", art.size, (150, 150, 150, 255)))
    img.paste(art, (x + 8, y + 8), m); img.alpha_composite(element_icon(elem, int(34 * fs)), (x + 2, y + 2)); hexcost(img, x + w - int(24 * fs), y + int(26 * fs), int(19 * fs), cost, not locked)
    tx(img, (x + w // 2, y + ah + int(26 * fs)), name, int(16 * fs), D["text_primary"] if not locked else X["disabled_text"], "mm"); tx(img, (x + w // 2, y + ah + int(52 * fs)), l1, int(13 * fs), TS, "mm", kind="sans"); (tx(img, (x + w // 2, y + ah + int(70 * fs)), l2, int(13 * fs), TS, "mm", kind="sans") if not sel else None)
    if locked: badge(img, (x + w // 2 - 66, y + ah - 34), lock, TS, bg="#FFFFFF", fs=int(12 * fs), border=X["border_strong"])
    elif sel: tx(img, (x + w // 2, y + h - 22), "Choose a target", int(13 * fs), X["gold_text"], "mm")

def desktop():
    W, H = 1920, 1080; img = bg(W, H)
    g = np.zeros((H, W), np.uint8)
    for y in range(H): g[y, :] = int(np.interp(y, [0, 100, 600, 800, 1080], [60, 0, 0, 40, 60]))
    sh = Image.new("RGBA", (W, H), (10, 30, 22, 0)); sh.putalpha(Image.fromarray(g)); img.alpha_composite(sh)
    rows = {"p": {"Front": (700, 745), "Mid": (370, 700), "Back": (170, 660)}, "e": {"Front": (1230, 745), "Mid": (1560, 700), "Back": (1760, 660)}}
    for side, tint in (("p", X["ally"]), ("e", X["foe"])):
        for rn, (cx, fy) in rows[side].items():
            pad(img, cx, fy, 300 if rn == "Front" else 260 if rn == "Mid" else 220, "#9FE3D0" if side == "p" else "#F1B8A6", active=(side == "p" and rn == "Front"))
            tx(img, (cx, fy + 14), rn.upper(), 13, "#FFFFFF", "mm", stroke=2)
    for side in ("p", "e"): cx, fy = rows[side]["Back"]; tx(img, (cx, fy - 30), "empty", 13, "#FFFFFF", "mm", kind="sans", stroke=2)
    mu = place(img, B("02"), *rows["p"]["Front"]); sp_p = place(img, B("01"), *rows["p"]["Mid"], 0.92)
    sp_e = place(img, B("01"), *rows["e"]["Front"], flip=True); hf = place(img, B("03"), *rows["e"]["Mid"], 0.92, flip=True)
    img.alpha_composite(glow(V("dust"), EL["Terra"], 360, .85), (mu[0] - 40, mu[3] - 200)); img.alpha_composite(glow(V("streak"), "#FFFFFF", 420, .8), (mu[2] - 60, mu[1] + 120))
    tcx = (sp_e[0] + sp_e[2]) // 2; img.alpha_composite(glow(V("burst"), "#FFF3C8", 240, .75), (tcx - 120, sp_e[1] + 130))
    tx(img, (tcx, sp_e[1] + 150), "-11", 70, "#FFFFFF", "mm", kind="serif", stroke=5, stroke_fill=D["forest_green"])
    badge(img, (tcx - 74, sp_e[1] + 196), "Resisted -20%", D["forest_green"], bg="#FFFFFF", border=D["gold"], h=30, fs=15)
    reticle(img, (sp_e[0] - 16, sp_e[1] + 20, sp_e[2] + 16, sp_e[3] + 10))
    plate(img, (mu[0] + mu[2]) // 2, mu[1], "PH_Mudhorn", 5, "Terra", 46, 58, 4, [("Empower", 2)], active=True)
    plate(img, (sp_p[0] + sp_p[2]) // 2, sp_p[1], "PH_Sprigdeer", 5, "Flora", 41, 52, 3, [("Guard", 1)])
    plate(img, tcx, sp_e[1], "PH_Sprigdeer", 5, "Flora", 29, 52, 2, [("Slow", 2)], foe=True, target=True)
    plate(img, (hf[0] + hf[2]) // 2, hf[1], "PH_Hoodfang", 6, "Venom", 44, 48, 3, [("Poison", 3)], foe=True)
    # top HUD
    dark_panel(img, (20, 18, 240, 74), 28, ticks=False); tx(img, (130, 46), "ROUND 3", 22, D["text_on_dark"], "mm")
    dark_panel(img, (770, 14, 1150, 100), 30, ticks=False); glowline(img, 800, 1120, 99, D["mystic_teal"], 2)
    x = 820
    for i, (n, fl, sd) in enumerate([("02", False, "p"), ("01", True, "e"), ("03", True, "e"), ("01", False, "p")]):
        r = 32 if i == 0 else 25; cy = 57; face = P(n, 2 * r - 6)
        if fl: face = face.transpose(Image.FLIP_LEFT_RIGHT)
        m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse((0, 0, face.width - 1, face.height - 1), fill=255); d = ImageDraw.Draw(img)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=rgb("#E7EDE5"), outline=rgb(D["gold"] if i == 0 else (D["mystic_teal"] if sd == "p" else "#F1B8A6")), width=4 if i == 0 else 3)
        bgc = Image.new("RGBA", face.size, rgb("#E7EDE5")); bgc.alpha_composite(face); img.paste(bgc, (x - r + 3, cy - r + 3), m)
        mx_, my_ = x + r - 5, cy + r - 5; (d.rectangle((mx_ - 6, my_ - 6, mx_ + 6, my_ + 6), fill=rgb(X["foe"]), outline=rgb("#FFFFFF")) if sd == "e" else d.ellipse((mx_ - 6, my_ - 6, mx_ + 6, my_ + 6), fill=rgb(X["ally"]), outline=rgb("#FFFFFF"))); x += 2 * r + 30
    tx(img, (960, 8), "TURN ORDER", 10, D["gold_light"], "mm", kind="sans")
    dark_panel(img, (1840, 18, 1900, 78), 18, ticks=False); tx(img, (1870, 48), "II", 24, D["text_on_dark"], "mm")
    # bottom dock
    dark_panel(img, (0, 800, W, H), 0, alpha=244, ticks=False); glowline(img, 40, W - 40, 801, D["mystic_teal"], 2)
    dark_panel(img, (20, 822, 470, 1060), 14)
    pr = P("02", 150); m = Image.new("L", (150, 150), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 149, 149), 14, fill=255); bgc = Image.new("RGBA", (150, 150), rgb("#E7EDE5")); bgc.alpha_composite(pr); img.paste(bgc, (36, 840), m)
    ImageDraw.Draw(img).rounded_rectangle((36, 840, 186, 990), 14, outline=rgb(D["gold"]), width=3)
    tx(img, (206, 842), "PH_Mudhorn", 26, D["text_on_dark"], kind="serif"); img.alpha_composite(element_icon("Terra", 30), (206, 884)); tx(img, (244, 899), "Terra  -  Lv 5", 16, D["text_on_dark2"], "lm", kind="sans")
    tx(img, (206, 936), "Your move", 18, D["gold_light"]); tx(img, (206, 964), "AP regen +2 each turn", 14, D["text_on_dark2"], kind="sans")
    tx(img, (36, 1004), "ACTION POINTS", 12, D["text_on_dark2"]); ap_hex(img, (40, 1036), 4, 6, 14); tx(img, (300, 1036), "4 / 6", 22, D["text_on_dark"], "lm")
    acard(img, 500, 836, 210, 224, "PH_Horn Ram", "Terra", 2, "Damage 14", "Front enemy", "selected")
    acard(img, 730, 836, 210, 224, "PH_Mud Guard", "Terra", 2, "Damage 6, Guard self", "Front enemy")
    acard(img, 960, 836, 210, 224, "PH_Ground Stomp", "Terra", 3, "Damage 10", "All enemies", "disabled", lock="Unlocks at Lv 12")
    acts = [("Basic Attack", "0 AP", "normal"), ("Defend", "0 AP", "normal"), ("Switch", "1 AP", "normal"), ("Reposition", "1 AP", "normal")]
    for i, (lb, ap, st) in enumerate(acts): button(img, (1196, 822 + i * 52, 1420, 866 + i * 52), lb, st, "ghost", fs=18, rpad=64); tx(img, (1408, 844 + i * 52), ap, 12, D["gold_light"], "rm", kind="sans")
    button(img, (1196, 1030, 1304, 1064), "Capsule", "disabled", "ghost", fs=15); button(img, (1314, 1030, 1420, 1064), "Flee", "normal", "ghost", fs=15)
    dark_panel(img, (1440, 822, 1900, 1060), 14); tx(img, (1462, 834), "BATTLE LOG", 12, D["gold_light"]); ImageDraw.Draw(img).line((1462, 856, 1878, 856), fill=rgb("#2F5545"), width=1)
    for i, (r_, s_, c_) in enumerate([("R2", "PH_Hoodfang is Poisoned (3 turns).", D["text_on_dark2"]), ("R2", "PH_Sprigdeer (foe) uses PH_Leaf Dart. -8", D["text_on_dark2"]), ("R3", "PH_Mudhorn gains Empower.", D["text_on_dark"]), ("R3", "Your turn: PH_Mudhorn", D["gold_light"]), ("R3", "PH_Horn Ram -> PH_Sprigdeer (foe)", D["text_on_dark"]), ("R3", "Resisted -20%. -11", D["gold_light"])]):
        tx(img, (1462, 868 + i * 30), r_, 12, "#8FA596"); tx(img, (1494, 866 + i * 30), s_, 15, c_, kind="sans")
    tx(img, (W - 20, 786), "MOCKUP v2 - NATUREBOUND FUTURISM - PROPOSED - placeholder values", 12, "#FFFFFF", "rb", kind="sans", stroke=2); img.convert("RGB").save(os.path.join(OUT, "ui_battle_mockup_v2.png"))

def grid3x3():
    W, H = 1920, 1080; img = bg(W, H); g = np.zeros((H, W), np.uint8)
    for y in range(H): g[y, :] = int(np.interp(y, [0, 100, 600, 800, 1080], [70, 0, 0, 50, 70]))
    sh = Image.new("RGBA", (W, H), (10, 30, 22, 0)); sh.putalpha(Image.fromarray(g)); img.alpha_composite(sh)
    # banner
    dark_panel(img, (440, 14, 1480, 76), 14, ticks=False); tx(img, (960, 36), "EXPLORATION ONLY - NOT A DES RULE", 20, D["gold_light"], "mm"); tx(img, (960, 60), "Party size, targeting, AP and formation rules for 3x3 / 9 per side are unresolved (DES)", 13, D["text_on_dark2"], "mm", kind="sans")
    cols = {"p": {"Back": 150, "Mid": 410, "Front": 670}, "e": {"Front": 1250, "Mid": 1510, "Back": 1770}}
    lanes = [330, 520, 710]
    mix_p = [["03", "06", "02"], ["01", "05", "04"], ["07", "08", "01"]]  # lane -> (back, mid, front)
    mix_e = [["02", "04", "03"], ["06", "07", "01"], ["08", "05", "02"]]
    def draw_side(side, mix):
        order = ["Back", "Mid", "Front"] if side == "p" else ["Front", "Mid", "Back"]
        for li, ly in enumerate(lanes):
            for ci, rn in enumerate(order):
                cx = cols[side][rn]; n = mix[li][(ci if side == "p" else 2 - ci)]
                tint = "#9FE3D0" if side == "p" else "#F1B8A6"
                tile = Image.new("RGBA", (250, 90), (0, 0, 0, 0)); td = ImageDraw.Draw(tile); td.polygon([(30, 4), (240, 4), (220, 86), (10, 86)], fill=(10, 30, 22, 70), outline=rgb(tint, 200)); img.alpha_composite(tile, (cx - 125, ly - 62))
                sp = place(img, B(n), cx, ly + 8, maxw=210, h=min(160, 150 + (ci if side == "p" else 2 - ci) * 8), flip=(side == "e"))
                nm = {"01": "Sprigdeer", "02": "Mudhorn", "03": "Hoodfang", "04": "Sailback", "05": "Sparkeel", "06": "Scalewall", "07": "Glimmerbat", "08": "Stinkbloom"}[n]
                elem = {"01": "Flora", "02": "Terra", "03": "Venom", "04": "Aqua", "05": "Volt", "06": "Mecha", "07": "Arcane", "08": "Flora"}[n]
                px = (sp[0] + sp[2]) // 2; py = sp[1] - 34; card(img, (px - 72, py, px + 72, py + 30), radius=9, sh=False, border=X["border_strong"])
                img.alpha_composite(element_icon(elem, 22), (px - 68, py + 4)); bar(img, (px - 40, py + 11, px + 66, py + 21), [.9, .6, .35, 1, .2, .75, .5, .85, .45][(li * 3 + ci) % 9])
        for rn in order: tx(img, (cols[side][rn], lanes[-1] + 58), rn.upper(), 12, "#FFFFFF", "mm", stroke=2)
    draw_side("p", mix_p); draw_side("e", mix_e)
    tx(img, (960, 380), "VS", 40, "#FFFFFF", "mm", kind="serif", stroke=4, stroke_fill=D["forest_green"])
    dark_panel(img, (0, 840, W, H), 0, alpha=244, ticks=False); glowline(img, 40, W - 40, 841, D["mystic_teal"], 2)
    tx(img, (40, 868), "Same bottom dock as the 3-active battle (cards, actions, log). At 9 per side the plates shrink to icon + HP bar; name, status and AP appear on tap or focus.", 17, D["text_on_dark"], kind="sans")
    tx(img, (40, 904), "Review notes (ART): desktop fits 9 per side at about 150 px Beast height; a phone landscape would need a different pattern (tap to inspect, zoomed target ring). Turn order of 18 units needs a scrolling strip.", 15, D["text_on_dark2"], kind="sans")
    tx(img, (40, 934), "Duplicated species are used only to fill slots for this layout test. No new rule, species or formation is implied.", 15, D["text_on_dark2"], kind="sans")
    dark_panel(img, (700, 980, 1220, 1050), 14, ticks=False); tx(img, (960, 1015), "Turn order strip: scrolls at 18 units  (<  >)", 16, D["text_on_dark2"], "mm", kind="sans")
    stamp(img, "EXPLORATION v2 - PROPOSED - not a rule"); img.convert("RGB").save(os.path.join(OUT, "ui_battle_3x3_exploration_v2.png"))

def android():
    W, H = 2340, 1080; img = bg(W, H); S = 2.625  # px per dp on a 20:9 phone; 48dp = 126 px; safe insets left/right 96, bottom 36
    g = np.zeros((H, W), np.uint8)
    for y in range(H): g[y, :] = int(np.interp(y, [0, 90, 620, 760, 1080], [60, 0, 0, 50, 70]))
    sh = Image.new("RGBA", (W, H), (10, 30, 22, 0)); sh.putalpha(Image.fromarray(g)); img.alpha_composite(sh)
    L, Rr = 96, W - 96
    rows = {"p": {"Front": (900, 690), "Mid": (520, 650), "Back": (260, 612)}, "e": {"Front": (1440, 690), "Mid": (1820, 650), "Back": (2080, 612)}}
    for side in ("p", "e"):
        for rn, (cx, fy) in rows[side].items(): pad(img, cx, fy, 300 if rn == "Front" else 250 if rn == "Mid" else 210, "#9FE3D0" if side == "p" else "#F1B8A6", active=(side == "p" and rn == "Front"))
    mu = place(img, B("02"), *rows["p"]["Front"], 1.0); sp_p = place(img, B("01"), *rows["p"]["Mid"], 0.92); sp_e = place(img, B("01"), *rows["e"]["Front"], flip=True); hf = place(img, B("03"), *rows["e"]["Mid"], 0.92, flip=True)
    tcx = (sp_e[0] + sp_e[2]) // 2; img.alpha_composite(glow(V("burst"), "#FFF3C8", 260, .75), (tcx - 130, sp_e[1] + 120)); tx(img, (tcx, sp_e[1] + 140), "-11", 84, "#FFFFFF", "mm", kind="serif", stroke=6, stroke_fill=D["forest_green"])
    badge(img, (tcx - 100, sp_e[1] + 196), "Resisted -20%", D["forest_green"], border=D["gold"], h=42, fs=22); reticle(img, (sp_e[0] - 16, sp_e[1] + 20, sp_e[2] + 16, sp_e[3] + 10))
    def splate(cx, top, elem, hp, mx, st, foe=False, active=False, tgt=False):  # compact: names on tap; text >= 30 px (about 11.5 dp) only for numerals
        w, h = 230, 64; x0 = cx - w // 2; y0 = top - h - 10; card(img, (x0, y0, x0 + w, y0 + h), radius=12, border=D["gold"] if active else X["border"], bw=3 if active else 1)
        d = ImageDraw.Draw(img); d.rounded_rectangle((x0, y0, x0 + 8, y0 + h), 3, fill=rgb(X["foe"] if foe else X["ally"]))
        img.alpha_composite(element_icon(elem, 44), (x0 + 16, y0 + 10)); bar(img, (x0 + 68, y0 + 14, x0 + w - 12, y0 + 34), hp / mx); tx(img, (x0 + w - 16, y0 + 24), f"{hp}", 16, "#FFFFFF", "rm", stroke=2)
        cx2 = x0 + 68
        for nm, t in st: status_chip(img, (cx2, y0 + 38), nm, t); cx2 += 62
        if active: ImageDraw.Draw(img).polygon([(cx - 16, y0 - 22), (cx + 16, y0 - 22), (cx, y0 - 4)], fill=rgb(D["gold"]), outline=rgb(D["forest_green"]))
    splate((mu[0] + mu[2]) // 2, mu[1], "Terra", 46, 58, [("Empower", 2)], active=True); splate((sp_p[0] + sp_p[2]) // 2, sp_p[1], "Flora", 41, 52, [("Guard", 1)])
    splate(tcx, sp_e[1], "Flora", 29, 52, [("Slow", 2)], foe=True); splate((hf[0] + hf[2]) // 2, hf[1], "Venom", 44, 48, [("Poison", 3)], foe=True)
    # top HUD (safe area)
    dark_panel(img, (L, 24, L + 250, 100), 38, ticks=False); tx(img, (L + 125, 62), "ROUND 3", 30, D["text_on_dark"], "mm")
    dark_panel(img, (W // 2 - 330, 20, W // 2 + 330, 120), 40, ticks=False); glowline(img, W // 2 - 300, W // 2 + 300, 119, D["mystic_teal"], 2)
    x = W // 2 - 270
    for i, (n, fl, sd) in enumerate([("02", False, "p"), ("01", True, "e"), ("03", True, "e"), ("01", False, "p")]):
        r = 44 if i == 0 else 34; cy = 70; face = P(n, 2 * r - 6)
        if fl: face = face.transpose(Image.FLIP_LEFT_RIGHT)
        m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse((0, 0, face.width - 1, face.height - 1), fill=255); d = ImageDraw.Draw(img)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=rgb("#E7EDE5"), outline=rgb(D["gold"] if i == 0 else (D["mystic_teal"] if sd == "p" else "#F1B8A6")), width=5)
        bgc = Image.new("RGBA", face.size, rgb("#E7EDE5")); bgc.alpha_composite(face); img.paste(bgc, (x - r + 3, cy - r + 3), m); mx_, my_ = x + r - 6, cy + r - 6
        (d.rectangle((mx_ - 8, my_ - 8, mx_ + 8, my_ + 8), fill=rgb(X["foe"]), outline=rgb("#FFFFFF")) if sd == "e" else d.ellipse((mx_ - 8, my_ - 8, mx_ + 8, my_ + 8), fill=rgb(X["ally"]), outline=rgb("#FFFFFF"))); x += 2 * r + 40
    for i, lb in enumerate(["II", "Log"]): button(img, (Rr - 126 - i * 142, 24, Rr - i * 142, 150), lb, "normal", "ghost", fs=28); ImageDraw.Draw(img).rounded_rectangle((Rr - 126 - i * 142, 24, Rr - i * 142, 150), 14, fill=rgb(D["surface_dark"], 220), outline=rgb(D["gold_light"]), width=1); tx(img, (Rr - 63 - i * 142, 87), lb, 30, D["text_on_dark"], "mm")
    # dock: 3 cards (touch-sized), 2 big actions + More
    dark_panel(img, (0, 760, W, H), 0, alpha=244, ticks=False); glowline(img, 60, W - 60, 761, D["mystic_teal"], 2)
    pr = P("02", 150); m = Image.new("L", (150, 150), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 149, 149), 16, fill=255); bgc = Image.new("RGBA", (150, 150), rgb("#E7EDE5")); bgc.alpha_composite(pr); img.paste(bgc, (L, 790), m); ImageDraw.Draw(img).rounded_rectangle((L, 790, L + 150, 940), 16, outline=rgb(D["gold"]), width=3)
    tx(img, (L + 168, 798), "PH_Mudhorn", 34, D["text_on_dark"], kind="serif"); img.alpha_composite(element_icon("Terra", 40), (L + 168, 846)); tx(img, (L + 218, 866), "Lv 5", 30, D["text_on_dark2"], "lm", kind="sans")
    tx(img, (L, 964), "AP", 30, D["text_on_dark2"]); ap_hex(img, (L + 60, 982), 4, 6, 20); tx(img, (L + 392, 982), "4/6", 32, D["text_on_dark"], "lm")
    cx0 = L + 480
    acard(img, cx0, 810, 270, 230, "PH_Horn Ram", "Terra", 2, "Damage 14 to Front enemy", "", "selected", fs=1.15)
    acard(img, cx0 + 290, 810, 270, 230, "PH_Mud Guard", "Terra", 2, "Damage 6, Guard", "Front enemy", fs=1.15)
    acard(img, cx0 + 580, 810, 270, 230, "PH_Ground Stomp", "Terra", 3, "Damage 10", "All enemies", "disabled", lock="Unlocks Lv 12", fs=1.15)
    ax = cx0 + 880
    bw = (Rr - ax - 16) // 2
    for i, lb in enumerate(["Basic Attack", "Defend"]):
        bx = ax + i * (bw + 16); ImageDraw.Draw(img).rounded_rectangle((bx, 778, bx + bw, 904), 14, fill=rgb(D["emerald"]), outline=rgb(D["gold_light"]), width=1); tx(img, (bx + bw // 2, 841), lb, 30, D["text_on_dark"], "mm")
    ImageDraw.Draw(img).rounded_rectangle((ax, 916, Rr, 1042), 14, fill=rgb(D["surface_dark"]), outline=rgb(D["gold_light"]), width=2); tx(img, ((ax + Rr) // 2, 979), "More:  Switch  Move  Capsule  Flee", 30, D["text_on_dark"], "mm")
    tx(img, (W - 40, H - 14), "ANDROID LANDSCAPE 2340x1080 (20:9, 2.625 px/dp) - PROPOSED - controls >= 126 px (48 dp) - text >= 30 px (about 11 dp) numerals only, labels >= 34 px", 14, "#FFFFFF", "rb", kind="sans", stroke=2)
    # safe-area guide
    d = ImageDraw.Draw(img); d.rectangle((L, 0, Rr, H - 36), outline=(255, 255, 255, 90), width=1)
    img.convert("RGB").save(os.path.join(OUT, "ui_battle_android_v2.png"))
desktop(); grid3x3(); android(); print("ok")
