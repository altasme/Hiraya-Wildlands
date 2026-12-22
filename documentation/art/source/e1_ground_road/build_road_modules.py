import numpy as np, json, os
from PIL import Image
import e1_lib as L
os.makedirs("cut/road", exist_ok=True)
cols = 8; rows = (len(L.CASES)+cols-1)//cols; G = 2; CELL = L.T+2*G
atlas_m = np.zeros((rows*CELL, cols*CELL), np.uint8); atlas_o = np.zeros((rows*CELL, cols*CELL, 4), np.uint8); idx = {}
for i, m in enumerate(L.CASES):
    mask, ov = L.paint(m); r, c = divmod(i, cols); y, x = r*CELL+G, c*CELL+G
    mk = (mask*255).astype(np.uint8)
    for a, v in ((atlas_m, mk), (atlas_o, ov)):
        a[y:y+L.T, x:x+L.T] = v
        a[y-G:y, x:x+L.T] = v[:1]; a[y+L.T:y+L.T+G, x:x+L.T] = v[-1:]; a[y-G:y+L.T+G, x-G:x] = a[y-G:y+L.T+G, x:x+1]; a[y-G:y+L.T+G, x+L.T:x+L.T+G] = a[y-G:y+L.T+G, x+L.T-1:x+L.T]
    idx[str(m)] = {"col": c, "row": r, "x": x, "y": y}
Image.fromarray(atlas_m).save("cut/road/road_mask_atlas.png"); Image.fromarray(atlas_o).save("cut/road/road_kerb_overlay_atlas.png")
json.dump({"tile_px": L.T, "gutter_px": G, "cell_px": CELL, "cols": cols, "cases": L.CASES, "bitmask": {"N": 1, "NE": 2, "E": 4, "SE": 8, "S": 16, "SW": 32, "W": 64, "NW": 128}, "rule": "8-neighbour road bitmask, diagonal bit counted only when both adjacent cardinal bits are set (47 cases)", "index": idx, "geometry_px": {"inset": L.M_INSET, "convex_radius": L.R_OPEN, "concave_radius": L.R_CLOSE, "kerb_width": L.KW}}, open("cut/road/road_autotile_index.json", "w"), indent=1)
# consistency: every raw 8-bit mask renders identical to its canonical case at the centre tile
import random; worst = 0; random.seed(1)
for m in random.sample(range(256), 24):
    a, b = L.paint(m)[1].astype(int), L.paint(L.canon(m))[1].astype(int); worst = max(worst, int(np.abs(a-b).max()))
print("cases", len(L.CASES), "canon consistency max diff", worst)
