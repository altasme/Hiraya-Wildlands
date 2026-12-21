#!/usr/bin/env python3
"""3x3-per-side battle formation EXPLORATION on the new background (director correction). PROPOSED, pending DES review.
Does not change combat rules: no targeting, movement or AP is defined for the extra positions. Columns = Front/Mid/Back (depth cue, scale 0.8/0.64/0.52),
lanes = 3 vertical positions. 0 credits. Outputs: ui_battle_3x3_desktop_v3.png, ui_battle_3x3_android_v3.png, ui_battle_3x3_bg_compare_v3.png"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import make_v3_battle as M
from make_v3_battle import *
BANNER = "PROPOSED FORMATION CONCEPT 3x3 PER SIDE (18 positions) - pending DES review - not a combat rule"
NAME = {"01": "Sprigdeer", "02": "Mudhorn", "03": "Hoodfang", "04": "Sailback", "05": "Sparkeel", "06": "Scalewall", "07": "Glimmerbat", "08": "Stinkbloom"}
ELEM = {"01": "Flora", "02": "Terra", "03": "Venom", "04": "Aqua", "05": "Volt", "06": "Mecha", "07": "Arcane", "08": "Flora"}
MIX_P = [["03", "06", "02"], ["01", "05", "04"], ["07", "08", "01"]]   # lane -> (Back, Mid, Front); illustrative fill, duplicates allowed
MIX_E = [["02", "04", "03"], ["06", "07", "01"], ["08", "05", "02"]]
RS = {"Front": .8, "Mid": .64, "Back": .52}
def shade(img, H, stops):
    W = img.width; g = np.zeros((H, W), np.uint8)
    for y in range(H): g[y, :] = int(np.interp(y, *stops))
    sh = Image.new("RGBA", (W, H), (10, 30, 22, 0)); sh.putalpha(Image.fromarray(g)); img.alpha_composite(sh)
def tile(img, cx, fy, w, tint, active=False):
    t = Image.new("RGBA", (w + 40, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.polygon([(30, 6), (w + 10, 6), (w - 4, 74), (16, 74)], fill=(10, 30, 22, 70), outline=rgb(tint, 210))
    if active: d.polygon([(30, 6), (w + 10, 6), (w - 4, 74), (16, 74)], outline=rgb(D["gold"]), width=3)
    img.alpha_composite(t, (cx - w // 2 - 20, fy - 56))
def draw_grid(img, cols, lanes, base_h, tiles_w, plate, occupied=None, active=None, target=None):
    """returns dict (side,lane,col)->bbox. Drawn back lane first, so near lanes overlap far ones."""
    boxes = {}
    for side, mix in (("p", MIX_P), ("e", MIX_E)):
        order = ["Back", "Mid", "Front"] if side == "p" else ["Front", "Mid", "Back"]
        for rn in order:
            for li in range(3): pass
    for li, fy in enumerate(lanes):
        for side, mix in (("p", MIX_P), ("e", MIX_E)):
            order = ["Back", "Mid", "Front"] if side == "p" else ["Front", "Mid", "Back"]
            for ci, rn in enumerate(order):
                cx = cols[side][rn]; n = mix[li][(ci if side == "p" else 2 - ci)]
                tint = "#9FE3D0" if side == "p" else "#F1B8A6"
                tile(img, cx, fy, tiles_w[rn], tint, active=(active == (side, li, rn)))
                if occupied is not None and (side, li, rn) not in occupied: continue
                bb = place(img, B(n), cx, fy + 6, maxw=int(base_h * 1.25), h=int(base_h * RS[rn] / .8), flip=(side == "e")); boxes[(side, li, rn)] = (n, bb, rn); plate(side, li, rn, n, bb)
    return boxes
def desktop():
    W, H = 1920, 1080; img = bg(W, H); shade(img, H, ([0, 100, 500, 860, 1080], [60, 0, 0, 40, 60]))
    cols = {"p": {"Back": 160, "Mid": 420, "Front": 680}, "e": {"Front": 1240, "Mid": 1500, "Back": 1760}}
    lanes = [575, 695, 815]; tw = {"Front": 250, "Mid": 220, "Back": 190}
    def plate(side, li, rn, n, bb, active=False):
        px = (bb[0] + bb[2]) // 2; py = bb[3] + 8; w = 132
        card(img, (px - w // 2, py, px + w // 2, py + 26), radius=8, sh=False, border=X["border_strong"]); img.alpha_composite(element_icon(ELEM[n], 20), (px - w // 2 + 3, py + 3))
        bar(img, (px - w // 2 + 28, py + 8, px + w // 2 - 6, py + 18), [.9, .6, .35, 1, .2, .75, .5, .85, .45][(li * 3 + ["Back", "Mid", "Front"].index(rn)) % 9])
    boxes = draw_grid(img, cols, lanes, 150, tw, plate, active=("p", 1, "Front"))
    for side in ("p", "e"):
        for rn in cols[side]: tx(img, (cols[side][rn], lanes[0] - 130), rn.upper(), 13, "#FFFFFF", "mm", stroke=3)
    dark_panel(img, (20, 18, 240, 74), 28, ticks=False); tx(img, (130, 46), "ROUND 3", 22, D["text_on_dark"], "mm")
    dark_panel(img, (330, 14, 1590, 78), 16, ticks=False); tx(img, (960, 36), BANNER, 21, D["gold_light"], "mm"); tx(img, (960, 62), "Visual exploration only. Illustrative fill (species repeat). No targeting, movement or AP is defined for the extra positions.", 14, D["text_on_dark2"], "mm", kind="sans")
    dark_panel(img, (1840, 18, 1900, 78), 18, ticks=False); tx(img, (1870, 48), "II", 24, D["text_on_dark"], "mm")
    dark_panel(img, (0, 880, W, H), 0, alpha=244, ticks=False); glowline(img, 40, W - 40, 881, D["mystic_teal"], 2)
    L = ["Layout: 3 rows (Front / Mid / Back, depth cue only, scale 0.8 / 0.64 / 0.52) x 3 lanes per side = 9 positions per side, 18 in total.",
         "Documented rules are NOT changed: active combatants 3, party capacity 6, NPC Tamer cap 3. A real battle would leave most of these positions empty.",
         "Dock unchanged from the 3-slot mockup (cards, actions, log). At 9 per side, names and statuses appear on tap or focus; the plate shows element + HP only.",
         "Open for DES: which positions a Beast may occupy, how targeting reads, what the turn-order strip shows for up to 18 units (scrolls)."]
    for i, l in enumerate(L): tx(img, (40, 904 + i * 34), l, 18, D["text_on_dark"] if i < 2 else D["text_on_dark2"], kind="sans")
    tx(img, (W - 20, H - 14), "MOCKUP v3 - 3x3 FORMATION CONCEPT - PROPOSED - pending DES review", 12, "#FFFFFF", "rb", stroke=2)
    img.convert("RGB").save(os.path.join(OUT, "ui_battle_3x3_desktop_v3.png"))
def android():
    W, H = 2340, 1080; img = bg(W, H); shade(img, H, ([0, 90, 520, 780, 1080], [60, 0, 0, 50, 70])); Lm, Rm = 96, W - 96
    cols = {"p": {"Back": 250, "Mid": 560, "Front": 880}, "e": {"Front": 1460, "Mid": 1780, "Back": 2090}}
    lanes = [560, 670, 780]; tw = {"Front": 260, "Mid": 230, "Back": 200}
    def plate(side, li, rn, n, bb):
        px = (bb[0] + bb[2]) // 2; py = bb[3] + 8; w = 110
        card(img, (px - w // 2, py, px + w // 2, py + 30), radius=8, sh=False, border=X["border_strong"]); bar(img, (px - w // 2 + 8, py + 9, px + w // 2 - 8, py + 21), [.9, .6, .35, 1, .2, .75, .5, .85, .45][(li * 3 + ["Back", "Mid", "Front"].index(rn)) % 9])
    draw_grid(img, cols, lanes, 145, tw, plate, active=("p", 1, "Front"))
    dark_panel(img, (Lm, 24, Lm + 250, 100), 38, ticks=False); tx(img, (Lm + 125, 62), "ROUND 3", 30, D["text_on_dark"], "mm")
    dark_panel(img, (Lm + 290, 20, Rm - 290, 108), 18, ticks=False); tx(img, (W // 2, 46), "3x3 FORMATION CONCEPT - PROPOSED - pending DES review", 26, D["gold_light"], "mm"); tx(img, (W // 2, 82), "Not a combat rule. Extra positions have no defined targeting, movement or AP.", 22, D["text_on_dark2"], "mm", kind="sans")
    for i, lb in enumerate(["II", "Log"]): button(img, (Rm - 126 - i * 142, 24, Rm - i * 142, 150), lb, "normal", "ghost", fs=28)
    dark_panel(img, (0, 860, W, H), 0, alpha=244, ticks=False); glowline(img, 60, W - 60, 861, D["mystic_teal"], 2)
    tx(img, (Lm, 884), "Tap a Beast to inspect (name, level, statuses, AP). At 9 per side the plate shows HP only; targets use a tap + confirm ring.", 28, D["text_on_dark"], kind="sans")
    for i, lb in enumerate(["Basic Attack", "Defend", "Cards", "More"]):
        bx = Lm + i * 545; ImageDraw.Draw(img).rounded_rectangle((bx, 934, bx + 520, 1044), 14, fill=rgb(D["emerald"] if i < 2 else D["surface_dark"]), outline=rgb(D["gold_light"]), width=1); tx(img, (bx + 260, 989), lb, 32, D["text_on_dark"], "mm")
    tx(img, (W - 40, H - 14), "ANDROID LANDSCAPE 2340x1080 - 3x3 CONCEPT PROPOSED - controls 110+ px high; Beasts about 100-150 px tall: legibility on a real phone NOT tested", 14, "#FFFFFF", "rb", stroke=2)
    ImageDraw.Draw(img).rectangle((Lm, 0, Rm, H - 36), outline=(255, 255, 255, 90), width=1); img.convert("RGB").save(os.path.join(OUT, "ui_battle_3x3_android_v3.png"))
def compare():
    W, H = 1920, 1080; sheet = Image.new("RGB", (W, H), rgb(D["bg_primary"])); tx(sheet, (30, 14), "3x3-per-side grid on each background concept (PROPOSED, empty grid + 3 occupied per side)", 26, D["forest_green"], kind="serif")
    names = {"a": "A  Mossy Sanctum Clearing (recommended)", "b": "B  Riverbank Terrace (dusk)", "c": "C  Highland Meadow Observatory"}
    for i, k in enumerate("abc"):
        M.SR = f"{M.R}/documentation/art/concepts/battle_bg/battle_bg_concept_{k}.png"; im = M.bg(960, 540)
        sc = .5; cols = {"p": {"Back": 80, "Mid": 210, "Front": 340}, "e": {"Front": 620, "Mid": 750, "Back": 880}}; lanes = [310, 370, 430]
        for li, fy in enumerate(lanes):
            for side in ("p", "e"):
                for rn in cols[side]:
                    t = Image.new("RGBA", (160, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(t); tint = "#9FE3D0" if side == "p" else "#F1B8A6"
                    d.polygon([(16, 3), (150, 3), (142, 41), (8, 41)], fill=(10, 30, 22, 60), outline=rgb(tint, 220)); im.alpha_composite(t, (cols[side][rn] - 80, fy - 30))
        occ = [("p", 1, "Front", "02"), ("p", 0, "Mid", "01"), ("p", 2, "Back", "05"), ("e", 1, "Front", "01"), ("e", 0, "Mid", "03"), ("e", 2, "Back", "04")]
        for side, li, rn, n in occ: M.place(im, B(n), cols[side][rn], lanes[li] + 4, h=int(110 * RS[rn] / .8), flip=(side == "e"))
        x = (i % 2) * 960; y = 60 + (i // 2) * 540; sheet.paste(im.convert("RGB"), (x, y)); tx(sheet, (x + 14, y + 12), names[k], 20, "#FFFFFF", stroke=4, stroke_fill="#183B2E")
    for i, l in enumerate(["Recommendation unchanged: A.", "The ground plane of A and C is deep enough for 3 lanes; B's river sits close behind", "the back lane. 18 positions leave less open ground, so a calmer, lower-contrast", "backdrop matters more: A's trees stay far back; C's sky stays above the grid.", "Pending DES: position rules. Pending director: formation decision."]):
        tx(sheet, (1000, 640 + i * 34), l, 20, D["text_primary"], kind="bold" if i == 0 else "sans")
    sheet.save(os.path.join(OUT, "ui_battle_3x3_bg_compare_v3.png"))
if __name__ == "__main__":
    desktop(); android(); compare(); print("ok")
