#!/usr/bin/env python3
"""Direction-test review images (ART, zero credit): keys the 2 new jobs, cuts, scales by the PROPOSED proportion table, composes at gameplay scale with the placeholder Tamer,
builds a Beast-vs-new 100% comparison and metrics. No filters on the artwork. Stand-ins: Stage A ground, grey placeholder Tamer."""
import os, glob, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ns = {"__file__": ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py"}; exec(open(ROOT + "/client/assets/_pipeline/cut_painted_stage_a.py").read().split("ITEMS = {")[0], ns); key_sprite, components, cut = ns["key_sprite"], ns["components"], ns["cut"]
exec(open(HERE + "/analyse_beast_vs_env.py").read().split("res = {")[0].split("def beast(i)")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, \"..\", \"..\", \"..\", \"..\"))", ""))
OUT = ROOT + "/documentation/art/overworld/direction_test_beast_match"; CUTD = HERE + "/cut"; os.makedirs(CUTD, exist_ok=True); f = ImageFont.load_default()
K = 1920 / 1088; TILE = 64; H = 120.0
def raw(k): return glob.glob(f"{HERE}/raw_DT_{k}_*.png")[0]
r = key_sprite(raw("HOME")); home = cut(r, max(components(r, min_area=20000), key=lambda t: t[4])); home.save(f"{CUTD}/dt_home.png")
r = key_sprite(raw("SHEET")); comps = components(r, min_area=3000); top = sorted([c for c in comps if (c[1] + c[3]) / 2 < 560], key=lambda c: c[0]); bot = sorted([c for c in comps if (c[1] + c[3]) / 2 >= 560], key=lambda c: c[0])
names = ["tree", "shrub", "lamp"] + ["bench", "planter", "board", "sign"]; boxes = top + bot; print(len(comps), [(n, b[:4]) for n, b in zip(names, boxes)])
spr = {n: cut(r, b) for n, b in zip(names, boxes)}
for n, im in spr.items(): im.save(f"{CUTD}/dt_{n}.png")
spr["home"] = home
TARGET = {"home_h": 1.1 * H / 0.37, "tree_h": 2.6 * H, "shrub_w": 1.2 * 64, "lamp_h": 1.6 * H, "bench_w": 1.3 * H, "planter_w": 1.0 * H, "board_h": 1.2 * H, "sign_h": 1.1 * H}
def sized(n):
    im = spr[n]; t = {"home": ("h", TARGET["home_h"]), "tree": ("h", TARGET["tree_h"]), "shrub": ("w", TARGET["shrub_w"]), "lamp": ("h", TARGET["lamp_h"]), "bench": ("w", TARGET["bench_w"]), "planter": ("w", TARGET["planter_w"]), "board": ("h", TARGET["board_h"]), "sign": ("h", TARGET["sign_h"])}[n]
    s = (t[1] / im.height if t[0] == "h" else t[1] / im.width) * K; return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w * 1.5), int(h * 1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w * .15, h * .5, w * 1.25, h * 1.4], fill=(20, 45, 25, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w * .035)))
def tile(path, size, per):
    t = Image.open(path).convert("RGB").resize((per, per), Image.LANCZOS); g = Image.new("RGB", size)
    for y in range(0, size[1], per):
        for x in range(0, size[0], per): g.paste(t, (x, y))
    return g.convert("RGBA")
SA = ROOT + "/documentation/art/source/stage_a/cut"; per = round(8 * TILE * K); cv = tile(SA + "/ground_forest_512.png", (1920, 1080), per); pave = tile(SA + "/ground_hub_512.png", (1920, 1080), per)
base = 720; m = Image.new("L", (1920, 1080), 0); md = ImageDraw.Draw(m); md.rectangle([0, base - 6, 1920, 1080], fill=255); md.rectangle([0, base - 20, 1920, base - 6], fill=140); cv.paste(pave, (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
def put(n, cx, b, sh=True):
    im = sized(n); 
    if sh: cv.alpha_composite(shadow(im.width, max(14, im.height // 6)), (int(cx - im.width * .75), int(b - max(14, im.height // 6) * 1.15)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(b - im.height))); return im
hm = put("home", 640, base, sh=False)
for n, cx, b in (("tree", 1640, base - 60), ("shrub", 1290, base - 50), ("shrub", 1010, base - 30), ("lamp", 1130, base + 80), ("lamp", 160, base + 80), ("bench", 760, base + 250), ("planter", 1380, base + 215), ("board", 1790, base + 150), ("sign", 1535, base + 280)): put(n, cx, b)
tam = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); tam = tam.resize((round(96 * K), round(144 * K)), Image.LANCZOS)
cv.alpha_composite(shadow(tam.width, 28), (int(640 - tam.width * .75), base + 40)); cv.alpha_composite(tam, (640 - tam.width // 2 + 120, base + 95 - tam.height))
d = ImageDraw.Draw(cv); d.rectangle([0, 0, 1920, 26], fill=(0, 0, 0, 150)); d.text((14, 8), f"DIRECTION TEST (2 credits): ALL objects front-facing; Beast-referenced finish. Gameplay scale 1920x1080 (17x9 tiles); proportion table applied; Stage A ground and grey Tamer are stand-ins.", fill=(255, 255, 255, 255), font=f)
cv.convert("RGB").save(f"{OUT}/dt_gameplay_scale_1920x1080.png", optimize=True)
# 100% comparison: approved Beast crops vs new assets (native px)
def beast(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
sheet = Image.new("RGB", (1500, 760), (205, 214, 190)); d = ImageDraw.Draw(sheet); x = 10
for lab, im in (("Mudhorn (approved) 100%", beast(2).crop((200, 20, 560, 300))), ("Scalewall (approved) 100%", beast(6).crop((120, 60, 480, 340))), ("Sprigdeer (approved) 100%", beast(1).crop((0, 0, 369, 300)))):
    sheet.paste(im, (x, 28), im); d.text((x, 8), lab, fill=(0, 0, 0), font=f); x += im.width + 10
d.text((10, 340), "NEW direction-test assets (front-facing, Beast-referenced), native pixels", fill=(0, 0, 0), font=f); x = 10
w, h = home.size; tr = spr["tree"]; ll = spr["lamp"]; bn = spr["bench"]; pl = spr["planter"]; bd = spr["board"]
for lab, im in (("home: door + wall", home.crop((int(w * .28), int(h * .45), int(w * .28) + 360, int(h * .45) + 300))), ("home: window + planting", home.crop((int(w * .05), int(h * .5), int(w * .05) + 360, int(h * .5) + 300))), ("tree canopy", tr.crop((20, 20, 380, 320))), ("amenities", None)):
    if im is None:
        c = Image.new("RGBA", (360, 300), (0, 0, 0, 0)); a = ll.resize((round(ll.width * 290 / ll.height), 290)); b = bn.resize((round(bn.width * 130 / bn.height), 130)); e = bd.resize((round(bd.width * 160 / bd.height), 160)); c.alpha_composite(a, (0, 5)); c.alpha_composite(b, (80, 160)); c.alpha_composite(e, (200, 130)); im = c
    sheet.paste(im, (x, 360), im); d.text((x, 662), lab, fill=(0, 0, 0), font=f); x += im.width + 10
sheet.save(f"{OUT}/dt_style_comparison_beast_vs_new_100pct.png", optimize=True)
# metrics
def met(im, long_side=640):
    s = long_side / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); a = np.asarray(im); mm = a[..., 3] > 200; rgb = a[..., :3].astype(np.float32); g = rgb.mean(2); bp = cv2.GaussianBlur(g, (0, 0), 1.0) - cv2.GaussianBlur(g, (0, 0), 3.0)
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32); er = cv2.erode(mm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; edge = mm & ~er; inner = er & ~(cv2.erode(er.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    return {"texture_midfreq_std": round(float(bp[mm].std()), 2), "mean_saturation_pct": round(float(hsv[..., 1][mm].mean() / 255 * 100), 1), "luma_p5": round(float(np.percentile(g[mm], 5)), 1), "luma_p95": round(float(np.percentile(g[mm], 95)), 1), "edge_vs_body": round(float(g[inner].mean() - g[edge].mean()), 1)}
new = {n: met(spr[n]) for n in spr}; old = json.load(open(OUT + "/beast_vs_environment_metrics.json"))
mean = lambda dct: {k: round(float(np.mean([v[k] for v in dct.values()])), 2) for k in next(iter(dct.values()))}
res = {"beast_mean": old["beast_mean"], "previous_environment_mean": old["env_mean"], "new_direction_test": new, "new_mean": mean(new)}; json.dump(res, open(OUT + "/dt_metrics.json", "w"), indent=1); print(json.dumps({"beast": old["beast_mean"], "prev_env": old["env_mean"], "new": res["new_mean"]}))
print({n: im.size for n, im in spr.items()}, "home aspect w/h", round(home.width / home.height, 2))
