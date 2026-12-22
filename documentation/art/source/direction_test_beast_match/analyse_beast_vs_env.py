#!/usr/bin/env python3
"""Zero-credit: measure the approved Beast artwork vs the P0/P1a environment assets and build the side-by-side comparison (ART).
Beast benchmark = client/assets/beasts/beast_ph_01..08/*__battler.png (the integrated, approved Beasts). Metrics are crude proxies; the director's eye decides."""
import os, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = ROOT + "/documentation/art/overworld/direction_test_beast_match"; f = ImageFont.load_default()
def beast(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
ENV = {"home R2": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_home.png", "home P1a V1": ROOT + "/documentation/art/source/p1a_finish_calibration/cut/p1a_V1.png", "home P1a V2": ROOT + "/documentation/art/source/p1a_finish_calibration/cut/p1a_V2.png",
       "tree": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_tree.png", "lamp post": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_lamp_post.png", "bench": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_bench.png", "planter": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_planter_box.png", "notice board": ROOT + "/documentation/art/source/p0_style_lock/cut/p0_notice_board.png"}
def metrics(im, long_side=640):
    s = long_side / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); a = np.asarray(im); m = a[..., 3] > 200; rgb = a[..., :3].astype(np.float32)
    g = rgb.mean(2); bp = cv2.GaussianBlur(g, (0, 0), 1.0) - cv2.GaussianBlur(g, (0, 0), 3.0)
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32); sat = hsv[..., 1][m].mean() / 255 * 100
    er = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; edge = m & ~er; inner = er & ~(cv2.erode(er.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    edge_dark = (g[inner].mean() - g[edge].mean()) if edge.any() and inner.any() else 0   # darker rim than the body just inside: >0 means a darker edge line
    return {"texture_midfreq_std": round(float(bp[m].std()), 2), "mean_saturation_pct": round(float(sat), 1), "luma_p5": round(float(np.percentile(g[m], 5)), 1), "luma_p95": round(float(np.percentile(g[m], 95)), 1), "edge_darker_than_body": round(float(edge_dark), 1)}
res = {"beasts": {f"beast_ph_0{i}": metrics(beast(i)) for i in range(1, 9)}, "environment": {n: metrics(Image.open(p).convert("RGBA")) for n, p in ENV.items()}}
bs = list(res["beasts"].values()); res["beast_mean"] = {k: round(float(np.mean([b[k] for b in bs])), 2) for k in bs[0]}; res["env_mean"] = {k: round(float(np.mean([b[k] for b in res["environment"].values()])), 2) for k in bs[0]}
json.dump(res, open(OUT + "/beast_vs_environment_metrics.json", "w"), indent=1); print(json.dumps({"beast_mean": res["beast_mean"], "env_mean": res["env_mean"]}))
# side-by-side at the same native detail (100% crops at about 1.0 px of source per px)
def crop_beast(i, box): return beast(i).crop(box)
panels = [("Mudhorn (approved) fur + stones, 100%", crop_beast(2, (200, 20, 560, 300))), ("Scalewall (approved) plates, 100%", crop_beast(6, (120, 60, 480, 340))), ("Sprigdeer (approved) leaves + coat, 100%", crop_beast(1, (0, 0, 369, 300)))]
env = lambda n: Image.open(ENV[n]).convert("RGBA")
h2 = env("home P1a V2"); w, h = h2.size; tr = env("tree"); lp = env("lamp post"); nb = env("notice board")
panels2 = [("P1a V2 home, door/stucco at 1:1 source", h2.crop((int(w * .28), int(h * .45), int(w * .28) + 360, int(h * .45) + 300))), ("P1a V1 home wall/window at 1:1 source", env("home P1a V1").crop((int(w * .05), int(h * .45), int(w * .05) + 360, int(h * .45) + 300))),
           ("P0 tree canopy at 1:1 source", tr.crop((150, 40, 510, 340))), ("P0 lamp + P0 notice board (1:1 source)", None)]
sheet = Image.new("RGB", (1500, 760), (205, 214, 190)); d = ImageDraw.Draw(sheet); x = 10
for lab, im in panels:
    sheet.paste(im, (x, 28), im); d.text((x, 8), lab, fill=(0, 0, 0), font=f); x += im.width + 10
d.text((10, 340), "ENVIRONMENT (current P0 / P1a assets), same px density", fill=(0, 0, 0), font=f); x = 10
for lab, im in panels2:
    if im is None:
        c = Image.new("RGBA", (360, 300), (0, 0, 0, 0)); a = lp.resize((round(lp.width * 290 / lp.height), 290)); b = nb.resize((round(nb.width * 220 / nb.height), 220)); c.alpha_composite(a, (0, 5)); c.alpha_composite(b, (180, 78)); im = c
    sheet.paste(im, (x, 360), im); d.text((x, 345 + 0), lab, fill=(0, 0, 0), font=f) if False else d.text((x, 662), lab, fill=(0, 0, 0), font=f); x += im.width + 10
d.text((10, 700), "Beast mean vs environment mean (proxies): see beast_vs_environment_metrics.json", fill=(0, 0, 0), font=f)
sheet.save(OUT + "/style_comparison_beast_vs_environment.png", optimize=True)
# full-roster strip at equal height (reference for the director)
ims = [beast(i) for i in range(1, 9)]; ims = [im.resize((round(im.width * 300 / im.height), 300)) for im in ims]; strip = Image.new("RGB", (sum(i.width for i in ims) + 90, 320), (205, 214, 190)); x = 10
for im in ims: strip.paste(im, (x, 10), im); x += im.width + 10
strip.save(OUT + "/approved_beasts_strip.png", optimize=True)
