#!/usr/bin/env python3
"""ART: Stinkbloom shader masks (H-ART-0054; combat_vfx_spec §5). Derived from the approved battler by colour segmentation, so they
match its pixels exactly. Output next to the battler, same size, white = effect strength (alpha channel carries the mask; RGB white):
  beast_ph_08__mask_core.png   bloom core (cream disc): pulse / brighten / scale 3-5 %
  beast_ph_08__mask_petals.png outer petals only (orange-red ring incl. its cream spots, NOT the core, stalk, leaves or arms): sway warp
Run from repo root after make_static_beast_assets.py. 0 credits."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "beasts", "beast_ph_08")
im = np.asarray(Image.open(os.path.join(D, "beast_ph_08__battler.png")).convert("RGBA")).astype(int)
H, W = im.shape[:2]; R, G, B, A = (im[..., i] for i in range(4))
CORE_XY = (202, 150)    # centre of the cream disc in the 337x496 battler (enhanced v2 build, H-ART-0068; measured)
orange = (A > 200) & (R > 120) & (R - G > 45) & (R - B > 70)
cream = (A > 200) & (R > 215) & (G > 185) & (B > 110) & (B < 215)
# core: cream pixels connected to CORE_XY, filled and smoothed
lab, _ = ndi.label(cream); core = lab == lab[CORE_XY[1], CORE_XY[0]]
core = ndi.binary_closing(ndi.binary_fill_holes(core), iterations=3)
# bloom = orange petals + their cream spots (fill holes) + the core, above the stalk join
bloom = ndi.binary_closing(orange | core, iterations=9); bloom = ndi.binary_fill_holes(bloom)
lab, n = ndi.label(bloom); sizes = ndi.sum(bloom, lab, range(1, n + 1)); bloom = lab == (1 + int(np.argmax(sizes)))
petals = bloom & ~ndi.binary_dilation(core, iterations=2)
# clean thin slivers (stalk/arm edge bleed): opening removes <~7 px wide bits, then keep only the largest piece, then regrow a little
petals = ndi.binary_opening(petals, iterations=6); lab, n = ndi.label(petals); petals = lab == (1 + int(np.argmax(ndi.sum(petals, lab, range(1, n + 1))))); petals = ndi.binary_dilation(petals, iterations=5) & bloom & ~ndi.binary_dilation(core, iterations=2); petals = ndi.binary_opening(petals, iterations=3); lab, n = ndi.label(petals); petals = lab == (1 + int(np.argmax(ndi.sum(petals, lab, range(1, n + 1)))))
def soft(m, px):   # feathered 0..255 alpha
    return np.clip(ndi.gaussian_filter(m.astype(float), px) * 1.0, 0, 1)
def save(m, name):
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = 255; out[..., 3] = (m * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(D, name)); print(name, W, H, "coverage px:", int((m > .5).sum()))
save(soft(core, 1.5), "beast_ph_08__mask_core.png")
body = ndi.binary_fill_holes(ndi.binary_opening(A > 128, iterations=2))  # solid sprite body (ignores 1-2 px fur-fringe hairs)
pm = soft(petals, 2.0) * ndi.gaussian_filter(body.astype(float), 1.0); pm[pm < 0.12] = 0; lab, n = ndi.label(pm > 0); pm = pm * (lab == (1 + int(np.argmax(ndi.sum(pm > 0, lab, range(1, n + 1))))))
save(pm, "beast_ph_08__mask_petals.png")
