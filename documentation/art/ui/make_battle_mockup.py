#!/usr/bin/env python3
"""Battle screen mockup v1 (PROPOSED). 1920x1080. Composited from existing static battlers + procedural UI. 0 credits.
All numbers (HP, damage, levels) are PLACEHOLDER values for layout only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ui_kit import *
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
B = lambda n: Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__battler.png").convert("RGBA")
V = lambda n: f"{R}/client/assets/vfx/textures/vfx_{n}.png"
SR = os.environ.get("SR01", "/tmp/claude-0/s/831887272466/scratchpad/sr/SR-01.png")
W, H = 1920, 1080
bg = Image.open(SR).convert("RGB"); s = H / bg.height; bg = bg.resize((round(bg.width * s), H), Image.LANCZOS); bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = np.zeros((H, W), np.uint8)
for y in range(H): a[y, :] = int(np.interp(y, [0, 120, 300, 700, 780, 1080], [150, 40, 0, 0, 120, 235]))
sh.putalpha(Image.fromarray(a)); bg.alpha_composite(sh); img = bg

def ground(cx, cy, w, tint, active=False):
    g = Image.new("RGBA", (w + 80, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((40, 40, w + 40, 100), fill=(0, 0, 0, 120)); d.ellipse((40, 40, w + 40, 100), outline=rgb(tint, 170), width=3)
    if active: d.ellipse((30, 32, w + 50, 108), outline=rgb(T["gold_hi"], 255), width=4)
    g = g.filter(ImageFilter.GaussianBlur(1.2)); img.alpha_composite(g, (cx - w // 2 - 40, cy - 70))

def place(sprite, cx, feet, scale=1.0, flip=False):
    sp = sprite.transpose(Image.FLIP_LEFT_RIGHT) if flip else sprite
    sp = sp.resize((round(sp.width * scale), round(sp.height * scale)), Image.LANCZOS)
    img.alpha_composite(sp, (cx - sp.width // 2, feet - sp.height)); return (cx - sp.width // 2, feet - sp.height, cx + sp.width // 2, feet)

def plate(cx, top, name, lv, elem, hp, mx, ap, statuses=(), foe=False, active=False, target=False):
    w, h = 300, 84; x0 = cx - w // 2; y0 = top - h - 10
    panel(img, (x0, y0, x0 + w, y0 + h), border=T["gold_hi"] if (active or target) else T["bronze"], radius=9, alpha=228, studs=False, glow=T["gold"] if active else (T["bad"] if target else None))
    side = T["foe"] if foe else T["ally"]; ImageDraw.Draw(img).rounded_rectangle((x0 + 2, y0 + 8, x0 + 7, y0 + h - 8), 2, fill=rgb(side))
    img.alpha_composite(element_icon(elem, 34), (x0 + 14, y0 + 8))
    text(img, (x0 + 56, y0 + 8), name, F(18, "serif"), T["text"]); text(img, (x0 + w - 12, y0 + 10), f"Lv {lv}", F(15, "bold"), T["text2"], "ra")
    bar(img, (x0 + 56, y0 + 36, x0 + w - 12, y0 + 52), hp / mx); text(img, (x0 + w - 16, y0 + 44), f"{hp}/{mx}", F(12, "bold"), "#FFFFFF", "rm", stroke=2)
    cx2 = x0 + 56
    for nm, t in statuses: status_chip(img, (cx2, y0 + 58), nm, t); cx2 += 62
    if not foe or True: ap_pips(img, (x0 + w - 12 - 6 * 17 + 8, y0 + 69), ap, 6, r=6) if not statuses or len(statuses) < 3 else None
    if active:
        ImageDraw.Draw(img).polygon([(cx - 14, y0 - 22), (cx + 14, y0 - 22), (cx, y0 - 4)], fill=rgb(T["gold_hi"]), outline=rgb("#5A3F1E"))

# ---------- scene: player left (faces right), foe right (flipped) ----------
SP, MU, HF = B("01"), B("02"), B("03")
rows = {"p": {"Front": (700, 745), "Mid": (370, 700), "Back": (170, 660)}, "e": {"Front": (1230, 745), "Mid": (1560, 700), "Back": (1760, 660)}}
for side, tint in (("p", T["ally"]), ("e", T["foe"])):
    for rn, (cx, fy) in rows[side].items():
        ground(cx, fy, 300 if rn == "Front" else 260 if rn == "Mid" else 220, tint, active=(side == "p" and rn == "Front"))
        text(img, (cx, fy + 18), rn.upper(), F(15, "bold"), T["text2"] if True else tint, "mm")
# empty back slots (dashed outline)
d = ImageDraw.Draw(img)
for side in ("p", "e"):
    cx, fy = rows[side]["Back"]; text(img, (cx, fy - 40), "empty", F(15), T["text_off"], "mm")
mu = place(MU, *rows["p"]["Front"], 1.0)
sp_p = place(SP, *rows["p"]["Mid"], 0.92)
sp_e = place(SP, *rows["e"]["Front"], 1.0, flip=True)
hf = place(HF, *rows["e"]["Mid"], 0.92, flip=True)

# ---------- combat feedback (static + VFX textures) ----------
dust = glow_tex(V("dust"), EL["Terra"], 360, 0.9); img.alpha_composite(dust, (mu[0] - 40, mu[3] - 200))
streak = glow_tex(V("streak"), "#E8D9B8", 420, 0.85); img.alpha_composite(streak, (mu[2] - 60, mu[1] + 120))
burst = glow_tex(V("burst"), "#F6E3B0", 240, 0.7); img.alpha_composite(burst, ((sp_e[0] + sp_e[2]) // 2 - 120, sp_e[1] + 130))
tcx = (sp_e[0] + sp_e[2]) // 2
text(img, (tcx, sp_e[1] + 150), "-11", F(70, "serif"), T["gold_hi"], "mm", stroke=5)
panel(img, (tcx - 78, sp_e[1] + 196, tcx + 78, sp_e[1] + 226), radius=14, alpha=235, studs=False, border=T["warn"])
ImageDraw.Draw(img).polygon([(tcx - 62, sp_e[1] + 204), (tcx - 52, sp_e[1] + 204), (tcx - 57, sp_e[1] + 218)], fill=rgb(T["warn"]))
text(img, (tcx + 6, sp_e[1] + 211), "Resisted -20%", F(15, "bold"), T["text"], "mm", shadow=False)
# target reticle: bracket corners + ring (shape cue, not colour only)
rx0, ry0, rx1, ry1 = sp_e[0] - 16, sp_e[1] + 20, sp_e[2] + 16, sp_e[3] + 10
for (px, py, dx, dy) in ((rx0, ry0, 1, 1), (rx1, ry0, -1, 1), (rx0, ry1, 1, -1), (rx1, ry1, -1, -1)):
    ImageDraw.Draw(img).line((px, py + 36 * dy, px, py, px + 36 * dx, py), fill=rgb(T["bad"]), width=5)
# ---------- plates ----------
plate(*[(mu[0] + mu[2]) // 2, mu[1]], "PH_Mudhorn", 5, "Terra", 46, 58, 4, [("Empower", 2)], active=True)
plate((sp_p[0] + sp_p[2]) // 2, sp_p[1], "PH_Sprigdeer", 5, "Flora", 41, 52, 3, [("Guard", 1)])
plate(tcx, sp_e[1], "PH_Sprigdeer", 5, "Flora", 29, 52, 2, [("Slow", 2)], foe=True, target=True)
plate((hf[0] + hf[2]) // 2, hf[1], "PH_Hoodfang", 6, "Venom", 44, 48, 3, [("Poison", 3)], foe=True)

# ---------- top bar: round + turn order ----------
panel(img, (20, 18, 250, 78), radius=10, studs=False); text(img, (40, 28), "ROUND 3", F(24, "serif"), T["gold_hi"]); text(img, (40, 54), "Wild battle", F(13), T["text2"], shadow=False)
panel(img, (700, 14, 1220, 106), radius=12, alpha=215)
text(img, (960, 22), "TURN ORDER", F(11, "bold"), T["text2"], "mm", shadow=False)
order = [("02", False, "p"), ("01", True, "e"), ("03", True, "e"), ("01", False, "p")]
x = 745
for i, (n, fl, sd) in enumerate(order):
    big = i == 0; r = 34 if big else 26; cy = 66
    face = Image.open(f"{R}/client/assets/beasts/beast_ph_{n}/beast_ph_{n}__portrait.png").convert("RGBA").resize((2 * r - 6, 2 * r - 6), Image.LANCZOS)
    if fl: face = face.transpose(Image.FLIP_LEFT_RIGHT)
    m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse((0, 0, face.width - 1, face.height - 1), fill=255)
    d = ImageDraw.Draw(img); col = T["ally"] if sd == "p" else T["foe"]
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=rgb(T["panel_deep"]), outline=rgb(T["gold_hi"] if big else col), width=4 if big else 3)
    bgc = Image.new("RGBA", face.size, rgb("#2B2118")); bgc.alpha_composite(face); img.paste(bgc, (x - r + 3, cy - r + 3), m)
    # side marker shape: diamond for foe, round tick for ally
    mx_, my_ = x + r - 6, cy + r - 6
    d.rectangle((mx_ - 7, my_ - 7, mx_ + 7, my_ + 7), fill=rgb(col), outline=rgb("#120D08")) if sd == "e" else d.ellipse((mx_ - 7, my_ - 7, mx_ + 7, my_ + 7), fill=rgb(col), outline=rgb("#120D08"))
    x += 2 * r + 22
text(img, (1290, 90), "", F(10))
# menu
button(img, (1840, 18, 1900, 78), "||", "normal")

# ---------- bottom command area ----------
panel(img, (0, 800, W, H), fill=T["panel_deep"], radius=0, alpha=245, studs=False, border=T["bronze"])
# active Beast block
panel(img, (20, 818, 470, 1062), radius=12)
pr = Image.open(f"{R}/client/assets/beasts/beast_ph_02/beast_ph_02__portrait.png").convert("RGBA").resize((150, 150), Image.LANCZOS)
ImageDraw.Draw(img).rounded_rectangle((34, 832, 192, 990), 10, fill=rgb("#120D08"), outline=rgb(T["gold"]), width=3); img.alpha_composite(pr, (38, 836))
text(img, (210, 836), "PH_Mudhorn", F(26, "serif")); img.alpha_composite(element_icon("Terra", 30), (212, 876)); text(img, (250, 891), "Terra  -  Lv 5", F(16), T["text2"], "lm")
text(img, (34, 1000), "ACTION POINTS", F(13, "bold"), T["text2"], shadow=False); ap_pips(img, (40, 1034), 4, 6, r=13); text(img, (300, 1034), "4 / 6", F(22, "bold"), T["gold_hi"], "lm")
text(img, (210, 920), "AP regen +2 each turn", F(14), T["text2"], shadow=False)
text(img, (210, 944), "Your move", F(18, "serif"), T["gold_hi"])
# card tray
def card(x, y, w, h, name, elem, cost, txt, state="normal", cd=0, lock=None):
    sel = state == "selected"; off = -14 if sel else 0
    panel(img, (x, y + off, x + w, y + h + off), fill=T["panel_raised"] if state != "disabled" else "#241D16", border=T["gold_hi"] if sel else (T["bronze"] if state != "disabled" else "#4B4033"), radius=10, glow=T["gold"] if sel else None, studs=False)
    ax0, ay0, ax1, ay1 = x + 10, y + off + 40, x + w - 10, y + off + 40 + 96; c = rgb(EL[elem])
    art = Image.new("RGBA", (ax1 - ax0, ay1 - ay0)); ad = np.zeros((ay1 - ay0, ax1 - ax0, 4), np.uint8)
    for yy in range(ay1 - ay0): ad[yy, :, :3] = np.array(c[:3]) * (.55 - .25 * yy / (ay1 - ay0)); ad[yy, :, 3] = 255
    art = Image.fromarray(ad, "RGBA"); art.alpha_composite(element_icon(elem, 70, ring=False), ((ax1 - ax0 - 70) // 2, 14)) if False else None
    ic = element_icon(elem, 74, ring=False); ic.putalpha(ic.getchannel("A").point(lambda v: int(v * .55))); art.alpha_composite(ic, ((ax1 - ax0 - 74) // 2, 11))
    if state == "disabled": art = ImageChops.multiply(art, Image.new("RGBA", art.size, (110, 110, 110, 255)))
    img.alpha_composite(art, (ax0, ay0)); ImageDraw.Draw(img).rectangle((ax0, ay0, ax1, ay1), outline=rgb(T["bronze"]), width=2)
    text(img, (x + w // 2 - 10, y + off + 25), name, F(14, "serif"), T["text"] if state != "disabled" else T["text_off"], "mm")
    img.alpha_composite(element_icon(elem, 30), (x - 4, y + off - 6))
    d = ImageDraw.Draw(img); d.polygon([(x + w - 22, y + off - 12), (x + w + 6, y + off + 14), (x + w - 22, y + off + 40), (x + w - 50, y + off + 14)], fill=rgb(T["gold"] if state != "disabled" else "#4B4033"), outline=rgb("#5A3F1E"))
    text(img, (x + w - 22, y + off + 14), str(cost), F(22, "bold"), "#2B2118" if state != "disabled" else T["text_off"], "mm", shadow=False)
    text(img, (x + w // 2, y + off + 160), txt[0], F(13), T["text"] if state != "disabled" else T["text_off"], "mm", shadow=False)
    text(img, (x + w // 2, y + off + 178), txt[1], F(13), T["text2"], "mm", shadow=False)
    if cd: d.rounded_rectangle((x + w // 2 - 46, y + off + 198, x + w // 2 + 46, y + off + 222), 11, fill=rgb("#120D08"), outline=rgb(T["info"]), width=2); text(img, (x + w // 2, y + off + 210), f"Cooldown {cd}", F(13, "bold"), T["info"], "mm", shadow=False)
    if lock: d.rounded_rectangle((x + w // 2 - 70, y + off + 198, x + w // 2 + 70, y + off + 222), 11, fill=rgb("#120D08"), outline=rgb(T["text_off"]), width=2); text(img, (x + w // 2, y + off + 210), lock, F(13, "bold"), T["text2"], "mm", shadow=False)
    if sel: text(img, (x + w // 2, y + off + 214), "Choose a target", F(13, "bold"), T["gold_hi"], "mm", shadow=False)
card(500, 830, 210, 232, "PH_Horn Ram", "Terra", 2, ("Damage 14", "Front enemy"), "selected")
card(730, 830, 210, 232, "PH_Mud Guard", "Terra", 2, ("Damage 6, Guard self", "Front enemy"))
card(960, 830, 210, 232, "PH_Ground Stomp", "Terra", 3, ("Damage 10", "All enemies"), "disabled", lock="Unlocks at Lv 12")
# actions
acts = [("Basic Attack", "0 AP", "normal"), ("Defend", "0 AP", "normal"), ("Switch", "1 AP", "normal"), ("Reposition", "1 AP", "normal")]
for i, (lb, sb, stt) in enumerate(acts): button(img, (1200, 818 + i * 52, 1420, 862 + i * 52), lb, stt, sub=None, rpad=56, fs=20)
for i, (lb, sb, stt) in enumerate(acts): text(img, (1412, 840 + i * 52), sb, F(12, "bold"), T["text2"], "rm", shadow=False)
button(img, (1200, 1026, 1304, 1062), "Capsule", "disabled", fs=18); button(img, (1316, 1026, 1420, 1062), "Flee", "normal")
text(img, (1252, 1017), "wild battles only - art TBD", F(10), T["text_off"], "mm", shadow=False)
# log
panel(img, (1440, 818, 1900, 1062), radius=12)
text(img, (1462, 828), "BATTLE LOG", F(13, "bold"), T["text2"], shadow=False); ImageDraw.Draw(img).line((1462, 850, 1878, 850), fill=rgb(T["bronze"]), width=1)
lines = [("R2", "PH_Hoodfang is Poisoned (3 turns).", T["text2"]), ("R2", "PH_Sprigdeer (foe) uses PH_Leaf Dart. -8", T["text2"]), ("R3", "PH_Mudhorn gains Empower.", T["text"]), ("R3", "Your turn: PH_Mudhorn", T["gold_hi"]), ("R3", "PH_Horn Ram -> PH_Sprigdeer (foe)", T["text"]), ("R3", "Resisted -20%. -11", T["warn"])]
for i, (r_, s_, c_) in enumerate(lines): text(img, (1462, 862 + i * 31), r_, F(12, "bold"), T["text_off"], shadow=False); text(img, (1494, 862 + i * 31), s_, F(15), c_, shadow=False)
text(img, (1880, 1052), "MOCKUP v1 - PROPOSED - placeholder numbers", F(11), T["text_off"], "rb", shadow=False)
out = os.path.join(os.path.dirname(__file__), "ui_battle_mockup_v1.png"); img.convert("RGB").save(out); print(out)
