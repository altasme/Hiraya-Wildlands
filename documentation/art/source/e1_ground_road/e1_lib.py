"""E1 road autotile geometry + painting (deterministic, zero credit). 128 px per tile authored. Road cells are 'R'; the kerb sits inside the road cell.
Module = (road_mask alpha, overlay RGBA: outer soft shadow + inner contact shade + rounded stone kerb band). The paver fill is the world-aligned seamless tile clipped by the mask."""
import numpy as np, glob
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, label
T = 128; M_INSET = 12; R_OPEN = 26; R_CLOSE = 14; KW = 15
BIT = {"N": 1, "NE": 2, "E": 4, "SE": 8, "S": 16, "SW": 32, "W": 64, "NW": 128}
OFF = {"N": (0, -1), "NE": (1, -1), "E": (1, 0), "SE": (1, 1), "S": (0, 1), "SW": (-1, 1), "W": (-1, 0), "NW": (-1, -1)}
def canon(m):
    if not (m & 1 and m & 4): m &= ~2
    if not (m & 4 and m & 16): m &= ~8
    if not (m & 16 and m & 64): m &= ~32
    if not (m & 64 and m & 1): m &= ~128
    return m
CASES = sorted({canon(m) for m in range(256)})
def case_of(grid, x, y):
    h, w = grid.shape; m = 0
    for k, (dx, dy) in OFF.items():
        xx, yy = x+dx, y+dy
        if 0 <= xx < w and 0 <= yy < h and grid[yy, xx]: m |= BIT[k]
    return canon(m)
def shape_for(m):
    g = np.zeros((3, 3), bool); g[1, 1] = True
    for k, (dx, dy) in OFF.items():
        if m & BIT[k]: g[1+dy, 1+dx] = True
    g = np.pad(g, 2, mode="edge"); R0 = np.kron(g, np.ones((T, T), bool)).astype(bool)
    if R0.all(): return np.full(R0.shape, 1e3)
    Re = edt(R0) > M_INSET
    E = edt(Re) >= R_OPEN if not Re.all() else Re
    Ro = edt(~E) < R_OPEN
    D = edt(~Ro) < R_CLOSE if not Ro.all() else Ro
    Rc = edt(D) >= R_CLOSE if not D.all() else D
    return edt(Rc) - edt(~Rc)       # signed distance, inside positive
_KERB = None
def kerb_tex():
    global _KERB
    if _KERB is None:
        a = np.asarray(Image.open(glob.glob("raw_E1_KERB_*.png")[0]).convert("RGB"), float)
        fg = (np.abs(a - np.array([255, 0, 255])).sum(2) > 160); lab, n = label(fg)
        best = max(range(1, n+1), key=lambda i: (lab == i).sum() if (lab == i).sum() < 200000 else 0)
        ys, xs = np.where(lab == best); piece = a[ys.min():ys.max()+1, xs.min():xs.max()+1]; mk = (lab[ys.min():ys.max()+1, xs.min():xs.max()+1] == best)
        inner = edt(mk) > 7; vals = piece[inner]; mean = vals.mean(0)
        L = piece.mean(2); grain = (L - gf(L, 3)); grain = gf(np.where(inner, grain, 0), 0.8)[8:-8, 12:-12]
        _KERB = (mean, grain)
    return _KERB
def paint(m):
    """-> mask (T,T float 0..1), overlay (T,T,4 uint8) for canonical case m"""
    sd = shape_for(m); c = slice(3*T, 4*T)
    if sd.max() >= 999: return np.ones((T, T)), np.zeros((T, T, 4), np.uint8)
    sds = gf(sd, 2.0); gy, gx = np.gradient(sds); nn = np.hypot(gx, gy)+1e-6; nx, ny = -gx/nn, -gy/nn   # outward normal
    lit = nx*(-0.7071) + ny*(-0.7071)
    mean, grain = kerb_tex(); gh, gw = grain.shape
    yy, xx = np.mgrid[0:sd.shape[0], 0:sd.shape[1]]
    base = np.array([205, 190, 168.0])*0.55 + mean*0.45          # pale warm grey-beige, kerb stone tinted from the generated kerb
    gr = grain[yy % gh, xx % gw]
    t = np.clip(sd/KW, 0, 1)
    s = np.where(t < 0.38, lit*(0.38-t)/0.38*0.7, 0) + np.where(t > 0.72, -lit*(t-0.72)/0.28*0.7, 0)
    col = np.empty(sd.shape+(3,))
    for ch, (wm, cm) in enumerate(((1.0, 0.94), (0.92, 0.97), (0.78, 1.06))):
        col[..., ch] = base[ch]*np.where(s > 0, 1+0.55*s*wm, 1+0.45*s*cm)
    col += gr[..., None]*0.45
    # joints (stone lengths 64 px straight; one joint per quarter arc)
    th = np.arctan2(ny, nx); straight_h = np.abs(ny) > 0.97; straight_v = np.abs(nx) > 0.97
    jd = np.where(straight_h, np.abs((xx % 64) - 32), np.where(straight_v, np.abs((yy % 64) - 32), np.abs(np.radians((np.degrees(th) % 90) - 45))*20.0))
    jw = np.clip(1.4 - jd, 0, 1); col *= (1 - 0.34*jw)[..., None]
    a_band = np.clip(sd+0.5, 0, 1)*np.clip(KW+0.5-sd, 0, 1)
    a_out = 0.34*np.exp(np.clip(sd, -60, 0)/6.0)*(sd < 0)*(0.2+0.8*np.clip(-lit, 0, 1)) * np.clip(1+sd/40, 0, 1)
    a_in = 0.30*np.clip(1-(sd-KW)/16, 0, 1)**1.5*(sd > KW)*(0.3+0.7*np.clip(lit, 0, 1))
    shadow_col = np.array([34, 26, 30.0])
    out = np.zeros(sd.shape+(4,)); 
    def over(dst, c_, a_):
        a0 = dst[..., 3:4]; a1 = a_[..., None]; ao = a1 + a0*(1-a1)
        rgb = (c_*a1 + dst[..., :3]*a0*(1-a1))/np.maximum(ao, 1e-6); return np.concatenate([rgb, ao], -1)
    out = over(out, np.broadcast_to(shadow_col, sd.shape+(3,)), a_out)
    out = over(out, np.broadcast_to(shadow_col, sd.shape+(3,)), a_in)
    out = over(out, np.clip(col, 0, 255), a_band)
    mask = np.clip(sd+0.5, 0, 1)
    ov = np.concatenate([out[..., :3], out[..., 3:]*255], -1)[c, c]
    return mask[c, c], np.clip(ov, 0, 255).astype(np.uint8)
