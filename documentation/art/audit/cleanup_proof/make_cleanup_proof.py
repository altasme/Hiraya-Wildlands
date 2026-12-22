"""Cleanup PROOF for KI-ART-014 (0 credits, read-only on client/). Approved Beast files are NOT modified and no cleaned copy is committed.
Rule under test: for pixels with alpha <= 24 and RGB near the key colour (#FF00FF), replace RGB with the nearest solid colour; alpha unchanged.
Measures (1) visible change at full size on several mattes, (2) the effect of mip generation with straight alpha, original vs cleaned."""
import glob, json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
files = sorted(glob.glob(ROOT + "/client/assets/beasts/beast_ph_0*/*__battler.png") + glob.glob(ROOT + "/client/assets/beasts/beast_ph_0*/*__portrait.png"))
MATTES = {"white": (255, 255, 255), "dark": (24, 36, 30), "forest": (96, 156, 84), "sand": (206, 186, 144)}
RULE = os.environ.get('RULE', 'A')   # A: alpha <= 24 and key colour; B: partial-alpha pixels (0 < alpha < 200) within 2 px of fully transparent area take the nearest solid colour
def clean(a):
    rgb = a[..., :3].astype(np.int32); al = a[..., 3]
    d = np.sqrt(((rgb - [255, 0, 255]) ** 2).sum(-1)); bad = (al <= 24) & (d < 60) if RULE == 'A' else (al > 0) & (al < 200) & (cv2.dilate((al <= 8).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    solid = ((al > 127) if RULE == 'A' else (al >= 200)).astype(np.uint8)
    _, lab = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(solid); idx = np.full(lab.max() + 1, -1, np.int64); idx[lab[ys, xs]] = np.arange(len(ys))
    out = a.copy(); by, bx = np.where(bad); src = idx[lab[by, bx]]
    out[by, bx, :3] = a[ys[src], xs[src], :3]
    return out, bad
def comp(a, m):
    al = a[..., 3:4].astype(float) / 255; return a[..., :3] * al + np.array(m, float) * (1 - al)
def mip(a):   # Godot-style box downsample of straight (non-premultiplied) RGBA, as an assumption to be verified by ENG
    h, w = a.shape[:2]; a = a[:h // 2 * 2, :w // 2 * 2].astype(float)
    return ((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4).round().astype(np.uint8)
res = []; best = None
for p in files:
    a = np.array(Image.open(p).convert("RGBA")); c, bad = clean(a)
    r = {"file": p.split("client/assets/")[1], "pixels_rewritten": int(bad.sum()), "alpha_changed": int((a[..., 3] != c[..., 3]).sum())}
    full = max(float(np.abs(comp(a, m) - comp(c, m)).max()) for m in MATTES.values()); r["max_composite_diff_full_size_0_255"] = round(full, 2)
    ma, mc = a, c; lv = {}
    for L in (1, 2, 3):
        ma, mc = mip(ma), mip(mc)
        d = max(float(np.abs(comp(ma, m) - comp(mc, m)).max()) for m in MATTES.values())
        n = int((np.abs(comp(ma, MATTES["dark"]) - comp(mc, MATTES["dark"])).max(-1) > 3).sum()); lv[f"mip{L}"] = {"max_diff": round(d, 1), "pixels_over_3": n}
    r["mip_levels"] = lv; res.append(r)
    if best is None or r["pixels_rewritten"] > best[0]: best = (r["pixels_rewritten"], p, a, c, bad)
out = {"rule": RULE + ": " + ("alpha <= 24 and RGB within 60 of #FF00FF -> RGB of nearest solid pixel; alpha untouched" if RULE == "A" else "0 < alpha < 200 within 2 px of transparent (alpha <= 8) -> RGB of nearest pixel with alpha >= 200; alpha untouched"), "files": res,
       "total_pixels_rewritten": sum(r["pixels_rewritten"] for r in res), "any_alpha_changed": any(r["alpha_changed"] for r in res),
       "max_full_size_diff": max(r["max_composite_diff_full_size_0_255"] for r in res),
       "max_mip_diff": max(v["max_diff"] for r in res for v in r["mip_levels"].values()),
       "assumption": "mip generation modelled as a straight-alpha box filter; ENG to confirm what Godot 4 Web does with premult_alpha=false and mipmaps on"}
json.dump(out, open(os.path.join(os.path.dirname(__file__), f"cleanup_proof_metrics_rule{RULE}_v1.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("total_pixels_rewritten", "any_alpha_changed", "max_full_size_diff", "max_mip_diff")}))
# visual proof: worst file, crop around the densest cluster, original / cleaned / difference x16 on dark matte, full size and mip2 (x4 zoom)
n, p, a, c, bad = best; dd = np.abs(comp(a, MATTES['dark']) - comp(c, MATTES['dark'])).max(-1); cy, cx = np.unravel_index(int(dd.argmax()), dd.shape)
y0 = max(0, min(a.shape[0] - 96, cy - 48)); x0 = max(0, min(a.shape[1] - 96, cx - 48)); sl = (slice(y0, y0 + 96), slice(x0, x0 + 96))
def tile(arr, m): return Image.fromarray(np.clip(comp(arr, m), 0, 255).astype(np.uint8)).resize((288, 288), Image.NEAREST)
def f(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
sh = Image.new("RGB", (3 * 300 + 20, 2 * 330 + 120), (246, 244, 238)); d = ImageDraw.Draw(sh)
d.text((10, 10), f"Cleanup PROOF for KI-ART-014 on {os.path.basename(p)} (largest case, {n} px). Nothing in client/ was changed.", fill=(30, 30, 36), font=f(18))
d.text((10, 40), "96x96 crop at 3x, dark matte. Left: original. Middle: cleaned. Right: difference x16. Top row full size; bottom row after two mip steps.", fill=(30, 30, 36), font=f(15))
ma, mc = a, c
for row in (0, 1):
    if row == 1: ma, mc = mip(mip(a)), mip(mip(c))
    k = 1 if row == 0 else 4
    sl2 = sl if row == 0 else (slice(y0 // 4, y0 // 4 + 24), slice(x0 // 4, x0 // 4 + 24))
    o, cl = ma[sl2], mc[sl2]
    dif = np.abs(comp(o, MATTES["dark"]) - comp(cl, MATTES["dark"])) * 16
    for j, im in enumerate((tile(o, MATTES["dark"]), tile(cl, MATTES["dark"]), Image.fromarray(np.clip(dif, 0, 255).astype(np.uint8)).resize((288, 288), Image.NEAREST))):
        sh.paste(im, (10 + j * 300, 90 + row * 330))
sh.save(os.path.join(os.path.dirname(__file__), f"cleanup_proof_sheet_rule{RULE}_v1.png"), optimize=True)
if len(sys.argv) > 2 and sys.argv[1] == "--write":   # optional, outside the repo only
    os.makedirs(sys.argv[2], exist_ok=True)
