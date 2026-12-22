"""Phase A processing (no credits): chroma-key the generated sheets, trim, split the Tamer Center into base and overhead layers, cut emblem/banner/sign/lantern pieces, write placement metadata and previews."""
import os, json, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
OUT = "../../town/phase_a"; os.makedirs(OUT, exist_ok=True)
def key(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)/255; r, g, b = im[..., 0], im[..., 1], im[..., 2]
    m = np.minimum(r, b)-g                      # magenta-ness
    a = 1-np.clip((m-0.20)/0.35, 0, 1)
    a = np.where(a < 0.04, 0, a)
    M = np.array([1, 0, 1.0]); a3 = np.maximum(a, 0.05)[..., None]
    c = np.clip((im-(1-a)[..., None]*M)/a3, 0, 1)
    # despill: edge pixels lose residual magenta by pulling red and blue toward green where they exceed it
    edge = (a < 0.98)[..., None]
    c2 = c.copy(); mx = np.maximum(c[..., 1], 0); c2[..., 0] = np.where(edge[..., 0], np.minimum(c[..., 0], mx+0.18*(c[..., 0]-mx)), c[..., 0]); c2[..., 2] = np.where(edge[..., 0], np.minimum(c[..., 2], mx+0.18*(c[..., 2]-mx)), c[..., 2])
    out = np.dstack([c2, a]); return Image.fromarray((out*255).astype(np.uint8), "RGBA")
def trim(im, pad=0):
    a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 8); return im.crop((max(xs.min()-pad, 0), max(ys.min()-pad, 0), xs.max()+1+pad, ys.max()+1+pad))
# ---- Tamer Center (selected variant TC_C)
tc = key("raw_A_TC_C_cc5522.png")
# drop the small contact shadow / stray alpha islands: keep the largest component
a = np.asarray(tc)[..., 3] > 8; lab, n = ndi.label(a); sizes = ndi.sum(a, lab, range(1, n+1)); keep = lab == (1+int(np.argmax(sizes)))
arr = np.asarray(tc).copy(); arr[~keep, 3] = 0; tc = trim(Image.fromarray(arr, "RGBA"))
W, H = tc.size; PPT = W/13.7                              # painted mass 13.7 tiles wide (registry BLD-01)
h_t = H/PPT; band = int(round(0.5*PPT))
base = tc.copy(); ov = Image.new("RGBA", tc.size, (0, 0, 0, 0)); ov.paste(tc.crop((0, 0, W, band)), (0, 0)); bpx = np.asarray(base).copy(); bpx[:band, :, 3] = 0; base = Image.fromarray(bpx, "RGBA")
base.save(f"{OUT}/town_tamer_center__base.png"); ov.save(f"{OUT}/town_tamer_center__over.png"); tc.save(f"{OUT}/town_tamer_center__full_reference_composite.png")
DOORX = 770-int(np.where(np.asarray(Image.open("raw_A_TC_C_cc5522.png").convert("RGB"))[..., 0] > 0)[1].min())  # placeholder, replaced below
# door centre measured from the raw image columns of the glass doors (px 672..905 in the raw), offset by the trim origin
raw_a = np.asarray(key("raw_A_TC_C_cc5522.png"))[..., 3] > 8; lab2, _ = ndi.label(raw_a); x0raw = np.where(lab2 == (1+int(np.argmax(ndi.sum(raw_a, lab2, range(1, _+1))))))[1].min()
DOORX = 770-int(x0raw)
# ---- sheet pieces
sh = key("raw_A_EMB_429706.png"); A = np.asarray(sh)[..., 3] > 8
lab, n = ndi.label(ndi.binary_dilation(A, iterations=6)); objs = ndi.find_objects(lab); pieces = []
for i, sl in enumerate(objs):
    ys, xs = sl; w = xs.stop-xs.start; h = ys.stop-ys.start
    if w*h < 3000: continue
    pieces.append((ys.start, xs.start, xs.stop, ys.stop))
def cx(p): return (p[1]+p[2])/2
def cy(p): return (p[0]+p[3])/2
top = sorted([p for p in pieces if cy(p) < 340], key=cx)
bot = [p for p in pieces if p[0] > 740 and (p[2]-p[1]) > 600]
mid = [p for p in pieces if p not in top and p not in bot]
ban = sorted([p for p in mid if cx(p) < 1100], key=cx); lan = sorted([p for p in mid if cx(p) >= 1100], key=cx)
rows = {"bot": bot}; names = {}
names.update({top[i]: n for i, n in enumerate(["emblem_hex_s", "emblem_hex_m", "emblem_hex_l", "emblem_plaque"][:len(top)])})
names.update({p: f"banner_{i+1:02d}" for i, p in enumerate(ban)}); names.update({p: f"lantern_head_{i+1:02d}" for i, p in enumerate(lan)})
for p in rows["bot"]: names[p] = "sign_band_blank"
man = {"pieces": []}
for p, nm in names.items():
    y0, x0, x1, y1 = p; sub = np.asarray(sh).copy(); m = np.zeros(A.shape, bool); m[y0:y1, x0:x1] = True
    # keep only this piece's own pixels (other pieces masked out)
    sub[~m, 3] = 0
    aa = sub[..., 3] > 8; lb, nn = ndi.label(ndi.binary_dilation(aa, iterations=3)); sz = ndi.sum(aa, lb, range(1, nn+1)); big = [i+1 for i, v in enumerate(sz) if v > 0.05*max(sz)]; sub[~np.isin(lb, big), 3] = 0
    im = trim(Image.fromarray(sub, "RGBA")); fn = f"town_{nm.split('_')[0]}__{nm.split('_',1)[1]}.png"; im.save(f"{OUT}/{fn}")
    man["pieces"].append(dict(id=f"town_{nm}", file=fn, size_px=list(im.size)))
# ---- manifest
man.update(dict(phase="A", status="PRODUCED (selected concept TC_C, processed). NOT imported, NOT integrated, NOT visually validated in Godot, NOT device-verified.", credits_spent=4, cap=8,
  tamer_center=dict(base="town_tamer_center__base.png", overhead="town_tamer_center__over.png", size_px=[W, H], native_px_per_tile=round(PPT, 2), draw_scale_for_64_logical=round(64/PPT, 4), painted_tiles=[13.7, round(h_t, 2)],
    sort_origin_px=[W/2, H], sort_origin_tile=[45.5, 50.0], tile_top_left=[round(45.5-13.7/2, 2), round(50.0-h_t, 2)], overhead_band_px=band, overhead_band_tiles=0.5,
    footprint_tiles=[39, 41, 13, 9], door_px_in_sprite=[DOORX, H-int(0.35*PPT)], door_tile_in_registry=[45.5, 50.0], des_entrance_tile=[46, 50], note="door centre sits ~1.0 tile west of the DES entrance tile (46,50): see register AD-19")))
json.dump(man, open(f"{OUT}/phase_a_manifest.json", "w"), indent=1); print(W, H, PPT, h_t, band, DOORX, [(p["id"], p["size_px"]) for p in man["pieces"]])
