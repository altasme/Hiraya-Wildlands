#!/usr/bin/env python3
"""Zero-credit composition test for the asset-specific camera direction (ART, no generation). Uses ONLY existing assets: R2 home (front-facing building), P0 tree/shrubs/props
(three-quarter), Stage A grass + hub paving as ground stand-ins, placeholder Tamer for scale. No mirroring (it would flip the light). Non-compliant sprites are left out and listed.
Output: documentation/art/overworld/p0_style_lock/direction_test_A_door_rule.png and direction_test_B_reference_ratio.png (1920x1080 = 17x9-tile view)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CUT = HERE + "/cut"; SA = ROOT + "/documentation/art/source/stage_a/cut"; OUT = ROOT + "/documentation/art/overworld/p0_style_lock"
K = 1920 / 1088; TILE = 64; f = ImageFont.load_default()
def S(n): return Image.open(f"{CUT}/p0_{n}.png").convert("RGBA")
tam_sheet = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); TAM = tam_sheet.resize((round(96 * K), round(144 * K)), Image.LANCZOS)
bb = np.asarray(tam_sheet)[..., 3].max(1) > 0; ys = np.where(bb)[0]; TAMER_VIS = float(ys.max() - ys.min() + 1)
def fit(im, h_logical): s = h_logical * K / im.height; return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w * 1.5), int(h * 1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w * .15, h * .5, w * 1.25, h * 1.4], fill=(20, 45, 25, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w * .035)))
def tile(path, size, per):
    t = Image.open(path).convert("RGB").resize((per, per), Image.LANCZOS); g = Image.new("RGB", size)
    for y in range(0, size[1], per):
        for x in range(0, size[0], per): g.paste(t, (x, y))
    return g.convert("RGBA")
def scene(home_h, home_base, name, caption, v2=True):
    per = round(8 * TILE * K); cv = tile(SA + "/ground_forest_512.png", (1920, 1080), per)
    pave = tile(SA + "/ground_hub_512.png", (1920, 1080), per); m = Image.new("L", (1920, 1080), 0); md = ImageDraw.Draw(m); y0 = home_base - 6
    md.rectangle([0, y0, 1920, 1080], fill=255); md.rectangle([0, y0 - 14, 1920, y0], fill=140); m = m.filter(ImageFilter.GaussianBlur(4)); cv.paste(pave, (0, 0), m)
    def put(im, cx, base, sh=True):
        if sh: cv.alpha_composite(shadow(im.width, max(14, im.height // 6)), (int(cx - im.width * .75), int(base - max(14, im.height // 6) * 1.15)))
        cv.alpha_composite(im, (int(cx - im.width / 2), int(base - im.height)))
    home = fit(S("home"), home_h); hx = 560
    veg = (("tree", 1690, home_base - 110, 403), ("shrub_blossom", 1190, home_base - 70, 71), ("bush_berry", 1295, home_base - 66, 67), ("grass_clump", 1470, home_base - 60, 54), ("wildflowers", 1840, home_base - 20, 61)) if v2 else (("tree", 1690, home_base - 110, 403), ("shrub_blossom", 1190, home_base - 70, 71), ("bush_berry", 1295, home_base - 66, 67), ("shrub_blossom", 1790, home_base - 40, 71))
    for n, cx, b, h in veg: put(fit(S(n), h), cx, b)
    put(home, hx, home_base, sh=False); cv.alpha_composite(shadow(home.width * .9, 40, 55), (int(hx - home.width * .62), home_base - 36))
    cv_b = home_base
    props = (("lamp_post", 1010, cv_b + 120, 245), ("lamp_post", 1700, cv_b + 120, 245), ("bench", 1290, cv_b + 150, 113), ("planter_box", 1515, cv_b + 170, 90), ("wildflowers", 160, cv_b + 90, 61), ("shrub_blossom", 330, cv_b + 150, 71)) if v2 else (("lamp_post", 1010, cv_b + 120, 245), ("lamp_post", 1700, cv_b + 120, 245), ("notice_board", 1330, cv_b + 170, 137), ("shrub_blossom", 330, cv_b + 150, 71))
    for n, cx, b, h in props:
        if b < 1075: put(fit(S(n), h), cx, b)
    for cx, b in ((hx - 40, cv_b + 85), (1190, cv_b + 250)):
        if b < 1078: put(TAM, cx, b)
    d = ImageDraw.Draw(cv); d.rectangle([0, 0, 1920, 26], fill=(0, 0, 0, 150)); d.text((14, 8), caption, fill=(255, 255, 255, 255), font=f)
    cv.convert("RGB").save(f"{OUT}/{name}", optimize=True)
doorH = 1.05 * TAMER_VIS / 0.255
scene(doorH, 900, "direction_test_A_door_rule.png", "SUPERSEDED by test C. DIRECTION TEST A (zero credit): R2 home front-facing, door = 1.05x Tamer. Tree/shrubs/bench/planter/lamps as generated (3/4). Ground = Stage A stand-ins. Tamer = grey placeholder, not art.")
scene(2.7 * 144, 800, "direction_test_B_reference_ratio.png", "SUPERSEDED by test C. DIRECTION TEST B (zero credit): same assets, home at the reference ratio 2.7x Tamer (door about 0.7x Tamer). Shows the scale trade-off only.")
scene(doorH, 900, "direction_test_C_function_based.png", "DIRECTION TEST C (zero credit): function-based views. Front-facing: R2 home, lamp posts, notice board. 3/4: tree, shrubs. Bench and planter OMITTED (generated 3/4, must be regenerated front-facing). Ground = Stage A stand-ins. Tamer = placeholder.", v2=False)
scene(2.7 * 144, 800, "direction_test_C2_reference_ratio.png", "DIRECTION TEST C2 (zero credit): same as C, home at the reference ratio (door about 0.7x Tamer). Scale trade-off only.", v2=False)
print("home logical h:", round(doorH), "Tamer visible:", TAMER_VIS)
