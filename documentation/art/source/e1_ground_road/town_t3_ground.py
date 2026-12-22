"""Ground tiles of the T3 proposal frame (x17-72, y37-68) rendered with the E1 pipeline in 14x8 windows (zero credits), saved for stitching. Offline."""
import sys, os, math, pickle; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image
import town_t2_windows as WN, town_t2 as T, town_t3 as T3
OUT = "/tmp/claude-0/s/831887272466/scratchpad/ref/ground"; os.makedirs(OUT, exist_ok=True)
rows = T3.rows
def ch(x, y): return rows[y][x] if 0 <= x < 96 and 0 <= y < 70 else "#"
WN.paved = lambda x, y: ch(x, y) in ".=eSsB" and not (ch(x, y) == "." and False)
WN.forest = lambda x, y: ch(x, y) in "fTC~" or (x < 40 and ch(x, y) in "r")
T.BLK = {(x, y): "B" for y in range(37, 69) for x in range(17, 73) if ch(x, y) in "TC" and False}
WN.GW, WN.GH = 14, 8; Tl = 128; S = 48
WN.T.DES = lambda x, y: ch(x, y)
for wy in range(37, 69, 8):
    for wx in range(17, 73, 14):
        fn = f"{OUT}/g_{wx}_{wy}.png"
        if os.path.exists(fn): continue
        g = WN.ground(wx, wy).convert("RGB").resize((14*S, 8*S), Image.LANCZOS); g.save(fn); print("win", wx, wy, flush=True)
