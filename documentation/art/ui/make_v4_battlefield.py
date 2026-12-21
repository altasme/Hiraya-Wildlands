#!/usr/bin/env python3
"""Battlefield layout v4 on approved background A (PROPOSED; background A = approved visual direction, mockups are NOT final UI).
Slot-count-agnostic stage: VS-1 (1 lane = 3 active Beasts, one per row) and the 3x3 ceiling (3 rows x 3 lanes per side). Addresses DES section 12:
plates with status icons + turns, no sprite/plate overlap, Front/Mid/Back labels, default-target marker, turn-order strip with scroll. 0 credits.
Outputs: ui_battle_vs1_v4.png, ui_battle_3x3_desktop_v4.png, ui_battle_vs1_android_v4.png, ui_battle_3x3_android_v4.png, ui_battlefield_zones_v4.png"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import make_v3_battle as M
from make_v3_battle import *
from make_v2_vfx_corrections import sicon, ST
RS = {"Front": .8, "Mid": .64, "Back": .52}
NAME = {"01": "Sprigdeer", "02": "Mudhorn", "03": "Hoodfang", "04": "Sailback", "05": "Sparkeel", "06": "Scalewall", "07": "Glimmerbat", "08": "Stinkbloom"}
ELEM = {"01": "Flora", "02": "Terra", "03": "Venom", "04": "Aqua", "05": "Volt", "06": "Mecha", "07": "Arcane", "08": "Flora"}
MIX_P = [["03", "06", "02"], ["01", "05", "04"], ["07", "08", "01"]]; MIX_E = [["02", "04", "03"], ["06", "07", "01"], ["08", "05", "02"]]
STAT = {("p", 1, "Front"): [("empower", 2)], ("p", 0, "Mid"): [("guard", 1)], ("e", 1, "Front"): [("slow", 2), ("poison", 3)], ("e", 0, "Mid"): [("burn", 2)], ("e", 2, "Mid"): [("stun", 1)], ("p", 2, "Back"): [("guard", 2), ("empower", 1)]}
def shade(img, stops):
    H, W = img.height, img.width; g = np.zeros((H, W), np.uint8)
    for y in range(H): g[y, :] = int(np.interp(y, *stops))
    sh = Image.new("RGBA", (W, H), (10, 30, 22, 0)); sh.putalpha(Image.fromarray(g)); img.alpha_composite(sh)
def mini_plate(img, cx, top, hp, elem, stats, w=200, ic=22, fs=11, fainted=False):
    """one-row plate under the feet: element + HP bar + up to 2 status icons with turns (server numbers)."""
    h = ic + 10; x0 = cx - w // 2
    card(img, (x0, top, x0 + w, top + h), radius=8, sh=False, border=X["border_strong"]); img.alpha_composite(element_icon(elem, ic - 2), (x0 + 4, top + 5))
    n = min(len(stats), 2); bx1 = x0 + w - 6 - n * (ic + 24)
    bar(img, (x0 + ic + 8, top + h // 2 - 5, bx1, top + h // 2 + 5), hp)
    for i, (k, t) in enumerate(stats[:2]): img.alpha_composite(sicon(k, t, ic), (bx1 + 6 + i * (ic + 24), top + 5))
    return h
def label(img, cx, y, text, fs=14, fg=D["text_on_dark"], bg=D["forest_green"]):
    w = int(len(text) * fs * .72) + 22; ImageDraw.Draw(img).rounded_rectangle((cx - w // 2, y, cx + w // 2, y + fs + 12), (fs + 12) // 2, fill=rgb(bg, 225), outline=rgb(D["gold_light"]), width=1); tx(img, (cx, y + (fs + 12) // 2), text, fs, fg, "mm")
def target_mark(img, bb, tag=True, fs=14):
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = bb[0] - 8, bb[1] - 8, bb[2] + 8, bb[3] + 8
    for (px, py, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): d.line((px, py + 22 * dy, px, py, px + 22 * dx, py), fill=rgb(D["gold"]), width=4)
    if tag: ww = int(14 * (fs - 2) * .72) + 22; label(img, x0 - ww // 2 - 10, (y0 + y1) // 2 - fs // 2, "DEFAULT TARGET", fs - 2, "#26352E", "#F2D58A")
def turn_strip(img, x, y, w, order, window, big=False, fs=14):
    """turn-order strip: window of N chips, current first and larger; '+k' overflow; < > scroll; a text count."""
    h = 92 if big else 80; dark_panel(img, (x, y, x + w, y + h), 18, ticks=False); glowline(img, x + 24, x + w - 24, y + h - 2, D["mystic_teal"], 2)
    tx(img, (x + w // 2, y + 8), f"TURN ORDER  {len(order)} units", fs - 3, D["gold_light"], "mm", kind="sans")
    cx = x + 52; shown = order[:window]; cy = y + h // 2 + 6
    tx(img, (x + 22, cy), "<", fs + 8, D["text_on_dark2"], "mm")
    step = (w - 150) // max(window, 1)
    for i, (n, side) in enumerate(shown):
        r = (30 if big else 25) if i == 0 else (24 if big else 19); px = cx + 18 + i * step
        face = P(n, 2 * r - 6); face = face.transpose(Image.FLIP_LEFT_RIGHT) if side == "e" else face
        m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse((0, 0, face.width - 1, face.height - 1), fill=255); d = ImageDraw.Draw(img)
        d.ellipse((px - r, cy - r, px + r, cy + r), fill=rgb("#E7EDE5"), outline=rgb(D["gold"] if i == 0 else (D["mystic_teal"] if side == "p" else "#F1B8A6")), width=4 if i == 0 else 3)
        bgc = Image.new("RGBA", face.size, rgb("#E7EDE5")); bgc.alpha_composite(face); img.paste(bgc, (px - r + 3, cy - r + 3), m)
        mx_, my_ = px + r - 4, cy + r - 4; (d.rectangle((mx_ - 5, my_ - 5, mx_ + 5, my_ + 5), fill=rgb(X["foe"]), outline=rgb("#FFFFFF")) if side == "e" else d.ellipse((mx_ - 5, my_ - 5, mx_ + 5, my_ + 5), fill=rgb(X["ally"]), outline=rgb("#FFFFFF")))
    over = len(order) - window
    if over > 0: tx(img, (x + w - 70, cy), f"+{over}", fs + 6, D["text_on_dark"], "mm")
    tx(img, (x + w - 26, cy), ">", fs + 8, D["text_on_dark2"], "mm")
def stage(W, H, grid, android=False, bgk="a"):
    M.SR = f"{M.R}/documentation/art/concepts/battle_bg/battle_bg_concept_{bgk}.png"; img = M.bg(W, H)
    dock_top = H - (190 if android else 170); gtop = int(H * .40)
    shade(img, ([0, 110, gtop, dock_top, H], [55, 0, 0, 35, 60]))
    colx = ({"p": {"Back": .09, "Mid": .22, "Front": .35}, "e": {"Front": .65, "Mid": .78, "Back": .91}} if grid else {"p": {"Back": .10, "Mid": .215, "Front": .37}, "e": {"Front": .63, "Mid": .785, "Back": .90}})
    cols = {s: {r: int(v * W) for r, v in d.items()} for s, d in colx.items()}
    if grid:      # 3 rows x 3 lanes. Lane pitch holds sprite + plate; sprite height = row scale x lane density factor.
        pitch = int((dock_top - gtop - 30) / 3); lanes = [gtop + 30 + pitch * (i + 1) - 52 for i in range(3)]
        base = (pitch - (58 if android else 48)) / .8
    else:         # VS-1: one lane (the middle lane), full size
        lanes = [dock_top - 70]; base = 300 if not android else 290
    boxes = []
    mixes = ((("p", MIX_P), ("e", MIX_E)))
    for li, fy in enumerate(lanes):
        for side, mix in mixes:
            order = ["Back", "Mid", "Front"] if side == "p" else ["Front", "Mid", "Back"]
            for ci, rn in enumerate(order):
                cx = cols[side][rn]; fy0 = fy; fy = fy0 - ({"Front": 0, "Mid": 40, "Back": 75}[rn] if not grid else 0)
                if grid: n = mix[li][(ci if side == "p" else 2 - ci)]
                else: n = {"p": {"Front": "02", "Mid": "01", "Back": "05"}, "e": {"Front": "01", "Mid": "03", "Back": "04"}}[side][rn]
                tint = "#9FE3D0" if side == "p" else "#F1B8A6"; tw = int(W * (.13 if grid else .15) * (1.0 if rn == "Front" else .9 if rn == "Mid" else .8))
                t = Image.new("RGBA", (tw + 40, 70), (0, 0, 0, 0)); td = ImageDraw.Draw(t); td.polygon([(24, 4), (tw + 16, 4), (tw + 2, 62), (10, 62)], fill=(10, 30, 22, 70), outline=rgb(tint, 210)); img.alpha_composite(t, (cx - tw // 2 - 20, fy - 44))
                h = int(base * RS[rn]); bb = M.place(img, B(n), cx, fy, maxw=int(tw * 1.25) if grid else int(W * .2), h=h, flip=(side == "e"))
                hp = [.9, .6, .35, 1, .2, .75, .5, .85, .45][(li * 3 + ["Back", "Mid", "Front"].index(rn)) % 9]
                st = STAT.get((side, li, rn), []) if grid else {("p", "Front"): [("empower", 2)], ("p", "Mid"): [("guard", 1), ("defend", None)], ("e", "Front"): [("slow", 2)], ("e", "Mid"): [("poison", 3)]}.get((side, rn), [])
                if grid or android: mini_plate(img, (bb[0] + bb[2]) // 2, bb[3] + 8, hp, ELEM[n], st, w=200 if not android else 250, ic=22 if not android else 32)
                else: boxes.append((side, rn, n, bb, hp, st))
                if side == "e" and rn == "Front" and li == (1 if grid else 0): tgt = bb
                fy = fy0
    if boxes:     # VS-1 desktop: large plates ABOVE the head (sprites never reach them)
        for side, rn, n, bb, hp, st in boxes:
            cx = (bb[0] + bb[2]) // 2; w = 240; x0 = cx - w // 2; y0 = bb[1] - 100
            card(img, (x0, y0, x0 + w, y0 + 92), radius=12, border=X["border"]); d = ImageDraw.Draw(img); d.rounded_rectangle((x0, y0, x0 + 7, y0 + 92), 3, fill=rgb(X["foe"] if side == "e" else X["ally"]))
            img.alpha_composite(element_icon(ELEM[n], 34), (x0 + 16, y0 + 8)); tx(img, (x0 + 56, y0 + 8), "PH_" + NAME[n], 16, D["text_primary"]); bar(img, (x0 + 56, y0 + 34, x0 + w - 12, y0 + 50), hp)
            for i, (k, t) in enumerate(st): img.alpha_composite(sicon(k, t, 30), (x0 + 58 + i * 58, y0 + 56))
    for side in ("p", "e"):
        for rn, cx in cols[side].items(): label(img, cx, gtop - 16 if grid else gtop + 6, rn.upper(), 15 if not android else 20)
    target_mark(img, tgt, True, 14 if not android else 20)
    # HUD
    sw = int(W * (.52 if not android else .55)); order = ([(n, "p") for n in ("02", "01", "05", "04", "07", "08", "03", "06", "01")] + [(n, "e") for n in ("01", "03", "04", "05", "02", "06", "07", "08", "01")]) if grid else [("02", "p"), ("01", "e"), ("03", "e"), ("01", "p"), ("05", "p"), ("04", "e")]
    turn_strip(img, (W - sw) // 2, 14, sw, order, 8 if grid and not android else 5 if grid else 6, big=android, fs=14 if not android else 20)
    safe = 96 if android else 20
    dark_panel(img, (safe, 18, safe + (250 if android else 220), 80), 28, ticks=False); tx(img, (safe + (125 if android else 110), 49), "ROUND 3", 30 if android else 22, D["text_on_dark"], "mm")
    dark_panel(img, (W - safe - 60, 18, W - safe, 80), 18, ticks=False); tx(img, (W - safe - 30, 49), "II", 26, D["text_on_dark"], "mm")
    # dock (simplified; same content as the v3 mockups)
    dark_panel(img, (0, dock_top, W, H), 0, alpha=244, ticks=False); glowline(img, 40, W - 40, dock_top + 1, D["mystic_teal"], 2)
    lab = ("3x3 CONCEPT" if grid else "VS-1: 3 ACTIVE BEASTS PER SIDE") + " - PROPOSED layout; background A = approved visual direction only; not final UI, not a rule"
    tx(img, (40, dock_top + 8), lab, 18 if not android else 24, D["gold_light"], kind="bold")
    note = ("Ceiling 3 rows x 3 lanes (18). Rules unchanged: active 3, party 6, NPC cap 3; position/targeting rules are DES's. Plates sit under the feet." if grid else "One slot per row. Plates above the head; row labels and default target always shown. The same stage scales to 3 lanes.")
    tx(img, (40, dock_top + 40 if not android else dock_top + 44), note, 15 if not android else 20, D["text_on_dark2"], kind="sans")
    bw = (W - 80 - 3 * 14) // 4; bh = 66 if not android else 86
    for i, lb in enumerate(["Basic Attack", "Defend", "Cards", "More"]):
        bx = 40 + i * (bw + 14); by = H - bh - (14 if not android else 20); ImageDraw.Draw(img).rounded_rectangle((bx, by, bx + bw, by + bh), 14, fill=rgb(D["emerald"] if i < 2 else D["surface_dark"]), outline=rgb(D["gold_light"]), width=1); tx(img, (bx + bw // 2, by + bh // 2), lb, 22 if not android else 32, D["text_on_dark"], "mm")
    tx(img, (W - 20, dock_top + 16), "MOCKUP v4 - PROPOSED - not final UI, not a combat rule - stand-in fonts", 12, "#B9CBBE", "rt")
    return img
def zones():
    W, H = 1920, 1080; img = stage(W, H, True); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    gtop, dock = int(H * .40), H - 170
    bands = [(0, 110, "HUD + turn strip (UI layer, 0-110 px)", (24, 59, 46)), (110, gtop, "BACKGROUND zone: trees, mist, pylons. Low contrast, no gameplay (110-432)", (89, 182, 160)), (gtop, dock, "STAGE / GROUND plane: battlers, plates, effects (432-910). Painted open ground, no props in the middle", (184, 141, 67)), (dock, H, "DOCK (UI layer, 910-1080): not part of the stage", (24, 59, 46))]
    for y0, y1, t, c in bands: d.rectangle((0, y0, W, y1), fill=c + (50,), outline=c + (255,), width=3); d.text((12, y0 + 6), t, font=font(18, "bold"), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(10, 30, 22, 255))
    d.rectangle((W // 2 - 140, gtop, W // 2 + 140, dock), fill=(255, 255, 255, 40), outline=(255, 255, 255, 220), width=2); d.text((W // 2, gtop + 34), "open centre ~280 px: effects travel here", font=font(16, "bold"), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(10, 30, 22, 255))
    img.alpha_composite(ov); img.convert("RGB").save(os.path.join(OUT, "ui_battlefield_zones_v4.png"))
if __name__ == "__main__":
    stage(1920, 1080, False).convert("RGB").save(os.path.join(OUT, "ui_battle_vs1_v4.png")); stage(1920, 1080, True).convert("RGB").save(os.path.join(OUT, "ui_battle_3x3_desktop_v4.png"))
    stage(2340, 1080, False, True).convert("RGB").save(os.path.join(OUT, "ui_battle_vs1_android_v4.png")); stage(2340, 1080, True, True).convert("RGB").save(os.path.join(OUT, "ui_battle_3x3_android_v4.png")); zones(); print("ok")
