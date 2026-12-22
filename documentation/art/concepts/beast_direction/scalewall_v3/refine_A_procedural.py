"""Candidate A procedural refinement (0 credits): (1) clean cut-out with colour decontamination, (2) restrained orange. Reads raw_A.png only; writes refined_A_p1.png."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
b = np.asarray(Image.open('raw_A.png').convert('RGB')).astype(np.float32); r, g, bl = b[..., 0], b[..., 1], b[..., 2]
d = np.sqrt((r-255)**2 + g**2 + (bl-255)**2); a = np.clip((d-70)/70, 0, 1)
body = a > 0.5; lab, n = ndi.label(body); sz = ndi.sum(body, lab, range(1, n+1)); keep = lab == (1+int(np.argmax(sz)))
keep = ndi.binary_fill_holes(keep); a = a*ndi.binary_dilation(keep, iterations=2)
core = ndi.binary_erosion(a > 0.98, iterations=2)                         # trusted interior
idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
rgb = b[idx[0], idx[1]]; rgb[core] = b[core]                              # edge colour comes from the interior (no magenta spill)
a = ndi.gaussian_filter(np.where(ndi.binary_erosion(a > 0.5, iterations=1), 1.0, a*0.0 + (a > 0.5)*1.0), 0.9)
a = np.clip((a-0.15)/0.7, 0, 1)
# restrained orange: keep the eye, tone every other bright-orange pixel to dim brass-amber
import cv2
hsv = cv2.cvtColor(np.clip(rgb/255.0, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
orange = (h > 8) & (h < 42) & (s > 0.55) & (v > 0.6) & (a > 0.5)
lo, nlab = ndi.label(ndi.binary_dilation(orange, iterations=3))
H, W = a.shape; ys, xs = np.nonzero(a > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
keepfull = np.zeros_like(orange); keeptail = np.zeros_like(orange)
for i in range(1, nlab+1):
    m = (lo == i) & orange
    if m.sum() < 25: continue
    cy, cx = ndi.center_of_mass(m); fx = (cx-x0)/(x1-x0); fy = (cy-y0)/(y1-y0)
    if fx > 0.85 and fy < 0.62: keepfull |= m            # the eye stays the one bright accent
    elif fx < 0.30 and fy < 0.62: keeptail |= m          # tail-joint glows kept at reduced strength (approved v2 'glowing joints')
tone = orange & ~keepfull
hh = h.copy(); ss = s.copy(); vv = v.copy()
f = np.where(keeptail, 0.82, 0.50)
vv[tone] = (v*f)[tone]; ss[tone] = 0.9*s[tone]
out = cv2.cvtColor(np.dstack([hh, ss, vv]).astype(np.float32), cv2.COLOR_HSV2RGB)*255
im = Image.fromarray(np.dstack([np.clip(out, 0, 255), a*255]).astype(np.uint8), 'RGBA'); im = im.crop(im.getbbox()); im.save('refined_A_p1.png')
print(im.size, 'eye px', int(keepfull.sum()), 'tail px', int(keeptail.sum()), 'toned px', int(tone.sum()))
