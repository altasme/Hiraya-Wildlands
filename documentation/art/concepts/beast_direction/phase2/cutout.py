"""Clean cut-out from a magenta-field render (0 credits): key, keep the main body, decontaminate edge colour from the interior, soften alpha. Same edge method as the Scalewall treatment; no recolouring. Usage: cutout.py raw.png out.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
b = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); r, g, bl = b[..., 0], b[..., 1], b[..., 2]
d = np.sqrt((r-255)**2 + g**2 + (bl-255)**2); a = np.clip((d-70)/70, 0, 1)
body = a > 0.5; lab, n = ndi.label(body); sz = ndi.sum(body, lab, range(1, n+1)); keep = np.isin(lab, [i+1 for i, s in enumerate(sz) if s > 0.002*sz.sum()])   # keep every substantial part (wings, crystals), drop specks
a = a*ndi.binary_dilation(keep, iterations=2)
core = ndi.binary_erosion(a > 0.98, iterations=2); tint = (r-g > 38) & (bl-g > 38) & (r > 150) & (bl > 150) & ~core; a[tint] = 0   # magenta spill outside the trusted interior
core = ndi.binary_erosion(a > 0.98, iterations=2); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
rgb = b[idx[0], idx[1]]; rgb[core] = b[core]
a = ndi.gaussian_filter((a > 0.5).astype(np.float32), 0.9); a = np.clip((a-0.15)/0.7, 0, 1)
im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a*255]).astype(np.uint8), 'RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); im.save(sys.argv[2])
