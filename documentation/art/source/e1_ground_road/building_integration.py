"""BUILDING INTEGRATION STANDARD v1 (ART, zero credits): turns any building base sprite into a grounded environment piece.
Produces, from the existing painted base only (architecture and palette untouched):
  base_graded : base with a foundation grade (contact darkening, ground bounce) in its lowest 0.4 tile
  shadow      : ground-layer decal under the base: ambient occlusion along the foundation + soft cast shadow to the lower right (key light upper left)
  glow        : ground-layer decal, warm window and doorway light pools on the apron
  fringe      : foreground layer sorted just after the base: paving laps over the stair foot, grass tufts, leaf litter and pebbles spill over planter and fence feet
Segments (px along x) say what meets the ground there: 'steps', 'planter', 'fence', 'wall'. Layer order and sort rules: documentation/art/town/BUILDING_INTEGRATION_STANDARD_v1.md."""
import random, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
import compose_e1 as C
def sstep(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def profile(alpha, thr=24):
    H, W = alpha.shape; p = np.full(W, -1)
    for x in range(W):
        ys = np.where(alpha[:, x] > thr)[0]
        if len(ys): p[x] = ys.max()
    return p
def grade_base(base, ppt):
    a = np.asarray(base).astype(float); al = a[..., 3]; prof = profile(al); H, W = al.shape; gh = 0.40*ppt
    yy = np.arange(H)[:, None]; yb = np.where(prof < 0, -9999, prof)[None, :]
    t = sstep((yy-(yb-gh))/gh, 0, 1)*(yy <= yb)
    k = np.stack([1-0.30*t, 1-0.30*t, 1-0.22*t], -1); bounce = t[..., None]*np.array([0.00, 0.00, 0.06])*255   # cool ground bounce
    a[..., :3] = np.clip(a[..., :3]*k+bounce*0.5, 0, 255); return Image.fromarray(a.astype(np.uint8), "RGBA")
def shadow_decal(base, ppt, seed=1):
    al = np.asarray(base)[..., 3] > 24; H, W = al.shape; pad = int(0.9*ppt); down = int(0.9*ppt); up = int(1.0*ppt)
    CW, CH = W+2*pad, up+down; M = np.zeros((CH, CW)); band = al[H-up:, :]; prof = profile(np.asarray(base)[..., 3])
    # ambient occlusion: dark band hugging the foundation line, falling off with distance
    ao = np.zeros((CH, CW)); yy = np.arange(CH)[:, None]
    for x in range(W):
        if prof[x] < 0: continue
        d = (yy[:, 0]-(up-(H-1-prof[x])))   # distance below the foundation line in canvas rows
        ao[:, pad+x] = np.where(d >= 0, np.exp(-np.clip(d, 0, None)/(0.20*ppt)), 0)
    ao = ndi.gaussian_filter(ao, (3.5, 0.12*ppt))*1.15
    # cast shadow: the lowest 0.7 tile of the silhouette projected right and a little down (light from the upper left)
    low = al[H-int(0.7*ppt):, :]; sh = np.zeros((CH, CW)); sx, sy = int(0.55*ppt), int(0.10*ppt); lh = low.shape[0]; r0 = up-lh+sy; sh[r0:r0+lh, pad+sx:pad+sx+W] = low
    cs = ndi.gaussian_filter(sh.astype(float), 0.12*ppt)*0.42
    amb = np.zeros((CH, CW)); amb[up-int(0.4*ppt):up, pad:pad+W] = band[-int(0.4*ppt):, :]; amb = ndi.gaussian_filter(amb, 0.5*ppt)*0.30
    A = 1-(1-ao)*(1-cs)*(1-amb); out = np.zeros((CH, CW, 4)); out[..., 0], out[..., 1], out[..., 2] = 30, 22, 44; out[..., 3] = np.clip(A, 0, 0.78)*255
    return Image.fromarray(out.astype(np.uint8), "RGBA"), (-pad, H-up)      # offset of the decal's top-left relative to the sprite's top-left
def glow_decal(base, ppt, door_x, pools):
    H = base.size[1]; W = base.size[0]; pad = int(0.9*ppt); CH = int(1.4*ppt); out = np.zeros((CH, W+2*pad, 4)); out[..., 0], out[..., 1], out[..., 2] = 255, 205, 120
    yy, xx = np.mgrid[0:CH, 0:W+2*pad]; A = np.zeros((CH, W+2*pad))
    for cx, rx, ry, a in pools:
        A += a*np.exp(-(((xx-(pad+cx))/rx)**2+((yy-0.25*ppt)/ry)**2)*1.6)
    out[..., 3] = np.clip(A, 0, 0.62)*255; return Image.fromarray(out.astype(np.uint8), "RGBA"), (-pad, H-int(0.25*ppt))
def fringe_layer(base, ppt, segs, seed=5):
    rng = random.Random(seed); W, H = base.size; prof = profile(np.asarray(base)[..., 3]); FH = int(0.9*ppt); oy = H-int(0.55*ppt)
    cv = Image.new("RGBA", (W, FH), (0, 0, 0, 0)); pav = C.tile_at(C.TILES["PAVER_A"], W, FH, 211, 97)
    def yb(x): x = min(max(int(x), 0), W-1); return prof[x] if prof[x] >= 0 else None
    for kind, x0, x1 in segs:
        if kind == "steps":
            x = x0; m = np.zeros((FH, W))
            while x < x1:
                bw = rng.randint(30, 70); ht = rng.randint(3, 9); b_ = yb(min(x+bw//2, x1-1))
                if b_ is not None: m[max(b_-oy-ht, 0):b_-oy+1, x:min(x+bw, x1)] = 1      # paving laps only ABOVE the foundation line: the bottom edge is the real stair foot, meets ground paving without a seam
                x += bw
            m = ndi.gaussian_filter(m, (2.2, 5.0)); m = np.clip(m*1.3, 0, 1)*np.asarray(Image.fromarray((np.asarray(base)[H-FH-int(0.0):, :, 3] if False else np.zeros((FH, W)))))[...]*0+np.clip(m*1.3, 0, 1)
            arr = np.asarray(cv).astype(float); arr[..., :3] = pav*m[..., None]+arr[..., :3]*(1-m[..., None]); arr[..., 3] = np.maximum(arr[..., 3], m*235); cv = Image.fromarray(arr.astype(np.uint8), "RGBA")
        else:
            x = x0
            while x < x1:
                b = yb(x)
                if b is not None:
                    v = rng.randrange(len(C.KT)); C.paste(cv, C.KT[v], x, b-oy+rng.randint(0, 7), ppt*(0.30+0.12*rng.random()))
                    r = rng.random()
                    if r < 0.30: C.paste(cv, C.DB[8+rng.randrange(6)], x+rng.randint(-10, 10), b-oy+rng.randint(10, 20), 0.26*ppt)
                    elif r < 0.42: C.paste(cv, C.DB[rng.randrange(8)], x+rng.randint(-10, 10), b-oy+rng.randint(8, 16), 0.15*ppt)
                    elif r < 0.50 and kind == "planter": C.paste(cv, C.DA[rng.randrange(5)], x+rng.randint(-8, 8), b-oy+rng.randint(6, 14), 0.34*ppt)
                x += rng.choice([16, 22, 30, 44, 70])
    return cv, (0, oy)
def flank_decal(base, ppt):
    """ground-layer ambient occlusion on the lawn beside the side walls (drawn BEFORE the base): a soft dark halo hugging the silhouette, fading out upward, so walls do not end in a flat cut against the grass"""
    al = (np.asarray(base)[..., 3] > 24).astype(float); H, W = al.shape; pad = int(0.6*ppt); S = np.zeros((H, W+2*pad)); S[:, pad:pad+W] = al
    halo = np.clip(ndi.gaussian_filter(S, 0.11*ppt)*1.9-S*1.9, 0, 1); yy = np.arange(H)[:, None]/H; fade = sstep(yy, 0.42, 0.9)
    out = np.zeros((H, W+2*pad, 4)); out[..., 0], out[..., 1], out[..., 2] = 26, 30, 30; out[..., 3] = np.clip(halo*fade*0.55, 0, 0.5)*255
    return Image.fromarray(out.astype(np.uint8), "RGBA"), (-pad, 0)
def side_fringe(base, ppt, seed=9):
    """foreground-ish decal (drawn after the flank AO, before the base so the wall overlaps it): grass tufts and litter growing against the side walls of the outermost wings, breaking the straight cut between wall and lawn"""
    rng = random.Random(seed); al = np.asarray(base)[..., 3] > 24; H, W = al.shape; pad = int(0.6*ppt)
    cv = Image.new("RGBA", (W+2*pad, H), (0, 0, 0, 0))
    for side in ("L", "R"):
        y = int(H*0.50)
        while y < H-int(0.45*ppt):
            row = np.where(al[y])[0]
            if len(row):
                x = row.min() if side == "L" else row.max()
                x += pad+(rng.randint(-6, 3) if side == "L" else rng.randint(-3, 6))
                C.paste(cv, C.KT[rng.randrange(len(C.KT))], x, y+rng.randint(0, 10), ppt*(0.26+0.12*rng.random()))
                if rng.random() < 0.3: C.paste(cv, C.DB[8+rng.randrange(6)], x+rng.randint(-14, 14), y+rng.randint(6, 18), 0.22*ppt)
            y += rng.choice([26, 40, 64, 90])
    return cv, (-pad, 0)
def lamp_states(lamp):
    """zero-credit recolour of the approved front-facing lamp: off (day), on (dusk = the approved asset unchanged), bright (night). Only the lantern glass is recoloured, silhouette untouched."""
    a = np.asarray(lamp).astype(float); H, W = a.shape[:2]; rgb = a[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1); warm = (rgb[..., 0] > rgb[..., 2]+25) & (mx > 150) & (np.arange(H)[:, None] < 0.22*H) & (a[..., 3] > 24)
    m = ndi.gaussian_filter(warm.astype(float), 1.2)[..., None]; out = {}
    lum = rgb.mean(-1, keepdims=True)
    off = rgb*(1-m)+ (lum*0.55*np.array([0.95, 0.95, 0.9])+30)*m; on = rgb
    br = np.clip(rgb*(1-m)+np.clip(rgb*1.18+np.array([14, 8, -6]), 0, 255)*m, 0, 255)
    for n, v in (("off", off), ("on", on), ("bright", br)):
        o = a.copy(); o[..., :3] = np.clip(v, 0, 255); out[n] = Image.fromarray(o.astype(np.uint8), "RGBA")
    return out
