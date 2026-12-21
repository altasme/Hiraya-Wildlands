#!/usr/bin/env python3
"""ART: transparent cutout of the director-supplied logo (H-ART-0057). The logo artwork pixels are NOT redrawn or recoloured: only the
alpha channel is rebuilt (the supplied alpha was a rough soft blob with a dark-green halo baked in). Matte = the logo shape found by
flood-filling the dark halo from the outside; interior dark areas stay (enclosed). Source: documentation/art/brand_source/hiraya_logo_v1.webp.
Outputs: client/assets/brand/hiraya__logo_cutout_v1.png. 0 credits. Run from repo root. PROPOSED: needs director review."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
im = Image.open(f"{R}/documentation/art/brand_source/hiraya_logo_v1.webp").convert("RGBA"); a = np.asarray(im).astype(float)
rgb, al = a[..., :3], a[..., 3] / 255
C = rgb * al[..., None]                       # composite over black = what the artwork looked like
mx = rgb.max(2)
fg = (mx > 46) & (al > 0.2)                   # artwork is brighter than the dark-green halo (raw colour, where the supplied alpha has any weight)
fg = ndi.binary_closing(fg, iterations=3)
lab, n = ndi.label(fg); sizes = ndi.sum(fg, lab, range(1, n + 1))
keep = np.zeros_like(fg)
for i, sz in enumerate(sizes, 1):
    if sz > 600: keep |= lab == i               # main logo + leaves; drops specks of halo
keep = ndi.binary_fill_holes(ndi.binary_closing(keep, iterations=6))
keep = ndi.binary_opening(keep, iterations=2)
keep = ndi.binary_erosion(keep, iterations=1)  # trim halo fringe
alpha = ndi.gaussian_filter(keep.astype(float), 1.1)
out = np.zeros(a.shape, np.uint8); out[..., :3] = np.clip(np.where(al[..., None] > 0.5, rgb, C), 0, 255).astype(np.uint8); out[..., 3] = (alpha * 255).astype(np.uint8)
Image.fromarray(out, "RGBA").save(f"{R}/client/assets/brand/hiraya__logo_cutout_v1.png", optimize=True); print("ok", out.shape, "opaque px", int((out[..., 3] > 250).sum()))
