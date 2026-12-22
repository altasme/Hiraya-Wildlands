#!/usr/bin/env python3
"""Ground + full composition test at gameplay scale (ART, zero credit after the 3rd generation). Cuts the 4 ground swatches from DT_GROUND, makes them seamless (Stage A functions),
applies a deterministic readability grade (saturation, local-contrast compression, luma), applies a deterministic colour grade toward the Beast statistics to the previous front-facing sprites,
and composes the whole scene at 1920x1080 with the placeholder Tamer and two approved Beast sprites (style reference only). Outputs in documentation/art/overworld/direction_test_beast_match/."""
import os, glob, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
src = open(ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py").read(); head = src.split("# ---------- ground: seamless 512 family, graded ----------")[1].split("metrics = {}")[0]
ns = {"np": np, "Image": Image, "__file__": ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py"}; exec("def luma(a): return float((0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).mean() / 255 * 100)\n" + head, ns); seamless, seam_ratio, luma = ns["seamless"], ns["seam_ratio"], ns["luma"]
OUT = ROOT + "/documentation/art/overworld/direction_test_beast_match"; CUTD = HERE + "/cut"; f = ImageFont.load_default(); K = 1920 / 1088; TILE = 64
raw = np.asarray(Image.open(glob.glob(HERE + "/raw_DT_GROUND_*.png")[0]).convert("RGB"), float)
BOX = {"grass": (128, 32), "paving": (768 + 128, 32), "earth": (128, 576 + 32), "water": (768 + 128, 576 + 32)}
def sat(a): hsv = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV); return float(hsv[..., 1].mean() / 255 * 100)
def calm(a, local=0.8, s=0.85, luma_t=None):
    bl = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 6); a = bl + local * (a - bl); g = a.mean(2, keepdims=True); a = g + (a - g) * s
    if luma_t: a = a * (luma_t / luma(a))
    return np.clip(a, 0, 255)
TARGET = {"grass": (None, 0.70, 0.84), "paving": (None, 0.80, 0.90), "earth": (None, 0.80, 0.80), "water": (None, 0.80, 0.70)}; gm = {}; tiles = {}
for n, (x, y) in BOX.items():
    t = raw[y:y + 512, x:x + 512]; before = {"luma": round(luma(t), 1), "sat": round(sat(t), 1), "seam_raw": seam_ratio(t)}
    lf = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 60, borderType=cv2.BORDER_REFLECT); t = np.clip(t - lf + lf.mean((0, 1), keepdims=True), 0, 255)   # remove the painted low-frequency light gradient so the tile repeats without visible blocks
    s = seamless(t); _, lc, sa = TARGET[n]; g = calm(s, lc, sa)
    tiles[n] = g; Image.fromarray(g.astype(np.uint8)).save(f"{CUTD}/ground_{n}_512_seamless_graded.png")
    gm[n] = {**before, "luma_after": round(luma(g), 1), "sat_after": round(sat(g), 1), "seam_after": seam_ratio(g)}
print(json.dumps(gm))
# colour grade for previous front-facing sprites toward Beast statistics (saturation 65 -> about 52, greens less olive, shadows slightly cooler)
def grade_sprite(im):
    a = np.asarray(im.convert("RGBA")); rgb = a[..., :3]; hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] *= 0.80; h = hsv[..., 0]; m = (h > 22) & (h < 48); hsv[..., 0] = np.where(m, h + (np.clip(h - 22, 0, 12) * 0 + 5), h)     # olive/yellow-green hue 22-48 (OpenCV) shifted 5 toward green
    out = cv2.cvtColor(np.clip(hsv, 0, [180, 255, 255]).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32); lum = out.mean(2, keepdims=True) / 255; cool = np.clip(1 - lum * 1.6, 0, 1)
    out[..., 2] += 14 * cool[..., 0]; out[..., 0] -= 6 * cool[..., 0]
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), a[..., 3]]).astype(np.uint8))
spr = {n: Image.open(f"{CUTD}/dt_{n}.png").convert("RGBA") for n in ("home", "tree", "shrub", "lamp", "bench", "planter", "board", "sign")}; sprg = {n: grade_sprite(i) for n, i in spr.items()}
for n, i in sprg.items(): i.save(f"{CUTD}/dt_{n}_graded.png")
H = 120.0; TG = {"home": ("h", 1.1 * H / 0.37), "tree": ("h", 2.6 * H), "shrub": ("w", 1.2 * 64), "lamp": ("h", 1.6 * H), "bench": ("w", 1.3 * H), "planter": ("w", 1.0 * H), "board": ("h", 1.2 * H), "sign": ("h", 1.1 * H)}
def sized(n, S):
    im = S[n]; k, v = TG[n]; s = (v / im.height if k == "h" else v / im.width) * K; return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w * 1.5), int(h * 1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w * .15, h * .5, w * 1.25, h * 1.4], fill=(30, 25, 40, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w * .035)))
def tilefill(g, size, per):
    t = Image.fromarray(g.astype(np.uint8)).resize((per, per), Image.LANCZOS); o = Image.new("RGB", size)
    for y in range(0, size[1], per):
        for x in range(0, size[0], per): o.paste(t, (x, y))
    return o.convert("RGBA")
def beast(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
tam = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); tam = tam.resize((round(96 * K), round(144 * K)), Image.LANCZOS)
def scene(S, name, caption, per_tiles=4, with_beasts=True, grey=False):
    per = round(per_tiles * TILE * K); cv = tilefill(tiles["grass"], (1920, 1080), per); base = 720
    pave = tilefill(tiles["paving"], (1920, 1080), per); earth = tilefill(tiles["earth"], (1920, 1080), per)
    m = Image.new("L", (1920, 1080), 0); md = ImageDraw.Draw(m); md.rectangle([0, base - 6, 1920, 1080], fill=255); md.rectangle([0, base - 18, 1920, base - 6], fill=120); cv.paste(pave, (0, 0), m.filter(ImageFilter.GaussianBlur(5)))
    m2 = Image.new("L", (1920, 1080), 0); ImageDraw.Draw(m2).rectangle([1010, 0, 1150, base - 10], fill=255); cv.paste(earth, (0, 0), m2.filter(ImageFilter.GaussianBlur(14)))
    def put(n, cx, b, sh=True):
        im = sized(n, S)
        if sh: cv.alpha_composite(shadow(im.width, max(14, im.height // 6)), (int(cx - im.width * .75), int(b - max(14, im.height // 6) * 1.15)))
        cv.alpha_composite(im, (int(cx - im.width / 2), int(b - im.height)))
    put("home", 600, base, sh=False)
    for n, cx, b in (("tree", 1640, base - 60), ("shrub", 1280, base - 50), ("lamp", 1090, base + 80), ("lamp", 130, base + 80), ("bench", 560, base + 250), ("planter", 1330, base + 215), ("board", 1790, base + 150), ("sign", 1500, base + 285)): put(n, cx, b)
    cv.alpha_composite(shadow(tam.width, 28), (int(720 - tam.width * .75), base + 40)); cv.alpha_composite(tam, (720 - tam.width // 2, base + 95 - tam.height))
    if with_beasts:
        for i, cx, b, sc in ((2, 1000, 1040, .50), (1, 1230, 1000, .62)):
            bm = beast(i); bm = bm.resize((round(bm.width * sc), round(bm.height * sc)), Image.LANCZOS); cv.alpha_composite(shadow(bm.width, 40), (int(cx - bm.width * .75), b - 36)); cv.alpha_composite(bm, (int(cx - bm.width / 2), b - bm.height))
    d = ImageDraw.Draw(cv); d.rectangle([0, 0, 1920, 26], fill=(0, 0, 0, 150)); d.text((14, 8), caption, fill=(255, 255, 255, 255), font=f)
    im = cv.convert("RGB")
    if grey: im = im.convert("L").convert("RGB")
    im.save(f"{OUT}/{name}", optimize=True); return im
scene(sprg, "dt2_full_composition_1920x1080.png", "FULL COMPOSITION TEST (3 credits total): Beast-referenced ground + colour-graded front-facing assets + placeholder Tamer + approved Beasts pasted (style reference only, battle sprites 50-62%). Gameplay scale 17x9.")
scene(spr, "dt2_full_composition_ungraded_sprites.png", "Same scene with the ungraded generated sprites (colour comparison).", with_beasts=True)
scene(sprg, "dt2_full_composition_greyscale.png", "GREYSCALE hierarchy check of the full composition.", grey=True)
# ground families sheet (3x3 tile repeats) + 100% crops vs Beast
fam = Image.new("RGB", (1560, 820), (205, 214, 190)); d = ImageDraw.Draw(fam); x = 10
for n in ("grass", "paving", "earth", "water"):
    t = Image.fromarray(tiles[n].astype(np.uint8)); big = Image.new("RGB", (512 * 2, 512 * 2)); [big.paste(t, (a * 512, b * 512)) for a in range(2) for b in range(2)]; big = big.resize((370, 370), Image.LANCZOS); fam.paste(big, (x, 30)); d.text((x, 10), f"{n} (seamless 2x2 repeat, graded; seam {gm[n]['seam_after']})", fill=(0, 0, 0), font=f); x += 380
d.text((10, 420), "Approved Beast crops (100%) for the same palette/rim-light/material reading", fill=(0, 0, 0), font=f); x = 10
for lab, im in (("Mudhorn", beast(2).crop((200, 20, 560, 300))), ("Scalewall", beast(6).crop((120, 60, 480, 340))), ("Sprigdeer", beast(1).crop((0, 0, 369, 300)))): fam.paste(im, (x, 440), im); d.text((x, 745), lab, fill=(0, 0, 0), font=f); x += im.width + 10
fam.save(f"{OUT}/dt2_ground_families_vs_beast.png", optimize=True)
json.dump({"ground": gm}, open(OUT + "/dt2_ground_metrics.json", "w"), indent=1)
