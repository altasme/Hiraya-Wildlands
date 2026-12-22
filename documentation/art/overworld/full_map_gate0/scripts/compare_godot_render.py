#!/usr/bin/env python3
"""Compare the Godot loader-mock renders: chunks (gutter 4 px / none) against the single big texture at the same camera and fractional scale. usage: compare_godot_render.py RENDER_DIR OUT_JSON [SEAM_IMG]"""
import sys, json, glob, numpy as np
from PIL import Image
d = sys.argv[1]; rep = []; worst = None
for i in range(len(glob.glob(d + "/cam*_single.png"))):
    s = np.asarray(Image.open(f"{d}/cam{i}_single.png").convert("RGB"), int); r = {"cam": i}
    for m in ("g4", "g0"):
        c = np.asarray(Image.open(f"{d}/cam{i}_{m}.png").convert("RGB"), int); df = np.abs(c - s).max(axis=2); r[m] = {"max_diff": int(df.max()), "px_diff_gt2": int((df > 2).sum()), "px_diff_gt8": int((df > 8).sum())}
        if m == "g0" and (worst is None or r[m]["px_diff_gt8"] > worst[0]): worst = (r[m]["px_diff_gt8"], i, df)
    rep.append(r)
json.dump(rep, open(sys.argv[2], "w"), indent=1)
for r in rep: print(r)
if len(sys.argv) > 3 and worst:
    df = np.clip(worst[2] * 8, 0, 255).astype(np.uint8); Image.fromarray(df).resize((960, 540)).save(sys.argv[3]); print("worst no-gutter camera", worst[1])
