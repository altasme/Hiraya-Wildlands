#!/usr/bin/env python3
"""Sabotage the stand-in so the checker's detection can be demonstrated: (1) water look painted over three walkable-looking river-bank tiles' neighbour... see code; (2) high-detail clutter on open hub ground (false obstacle); (3) bridge deck painted like water."""
import sys, numpy as np
from PIL import Image
from gate0_common import *
src, dst = sys.argv[1], sys.argv[2]; im = Image.open(src).convert("RGB"); P = PPT; x0, y0 = SLICE[0], SLICE[1]
def box(x, y, w=1, h=1): return ((x - x0) * P, (y - y0) * P, (x - x0 + w) * P, (y - y0 + h) * P)
# (1) a blocked rock/tree tile made to look like open hub paving: copy paving over blocked tile (44,42)? use first blocked T tile near hub: find one
A = load_map(); S = slice_grid(A); T_tiles = [(x + x0, y + y0) for y in range(S.shape[0]) for x in range(S.shape[1]) if S[y, x] == "T"]
tx, ty = [t for t in T_tiles if t[0] >= 36][4]; src_tile = im.crop(box(46, 52)); im.paste(src_tile, box(tx, ty)[:2])
# also blocked water tile painted like road
wx, wy = [(x + x0, y + y0) for y in range(S.shape[0]) for x in range(S.shape[1]) if S[y, x] == "~"][40]; im.paste(im.crop(box(60, 46)), box(wx, wy)[:2])
# (2) clutter: random high-frequency noise on 3 open hub tiles
rng = np.random.default_rng(5)
for (x, y) in ((52, 48), (53, 48), (52, 49)):
    b = box(x, y); a = np.asarray(im.crop(b), float); n = rng.integers(-90, 90, a.shape[:2])[..., None]; im.paste(Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8)), b[:2])
# (3) bridge deck tile painted like the adjacent water
bx, by = 69, 45; im.paste(im.crop(box(68, 47)), box(bx, by)[:2])
im.save(dst); print("negative test master", dst, "sabotaged: blocked tree tile", (tx, ty), "blocked water tile", (wx, wy), "clutter (52,48),(53,48),(52,49)", "bridge (69,45)")
