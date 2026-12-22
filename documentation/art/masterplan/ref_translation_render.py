"""Renders for the blueprint translation: (1) the reference with the DES tile map, T2 envelope and hub laid over it; (2) a coordinate plan of the translated objects on the DES map, coloured by status. Zero credits, offline PNGs."""
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ref_translation as R
OUT = os.path.abspath(HERE+"/../overworld/masterplan_v3"); os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype("DejaVuSans.ttf", 12); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 14); FS = ImageFont.truetype("DejaVuSans.ttf", 10)
COL = {"f": (70, 120, 60), "T": (40, 85, 50), "r": (150, 185, 90), "~": (60, 130, 200), "B": (150, 105, 60), "=": (205, 180, 120), "i": (205, 180, 120), "C": (130, 130, 175), "G": (220, 120, 60), "#": (85, 85, 92), ".": (170, 205, 130), "e": (255, 255, 255), "S": (255, 255, 0), "s": (240, 150, 60), "p": (240, 150, 60), "W": (240, 150, 60), " ": (0, 0, 0)}
ST = {"FITS": (60, 200, 90), "FREE_OUTSIDE_T2": (120, 200, 200), "HABITAT": (255, 170, 30), "HARD": (235, 50, 50), "OUTSIDE": (200, 40, 200), "ANCHOR": (235, 50, 50), "ZONE": (90, 150, 255)}
def overlay():
    im = Image.open("/tmp/claude-0/s/831887272466/scratchpad/ref/ref.png").convert("RGB"); W, H = im.size
    px = np.arange(W)[None, :].repeat(H, 0); py = np.arange(H)[:, None].repeat(W, 1)
    X = np.floor(R.TX0+(px-R.AX)/R.S).astype(int); Y = np.floor(R.TY0+(py-R.AY)/R.S).astype(int)
    lay = np.zeros((H, W, 3), np.uint8)
    for yy in range(H):
        pass
    cols = np.zeros((H, W, 3), np.uint8)
    for y in np.unique(Y):
        for x in np.unique(X):
            pass
    # per-tile lookup via small table
    xs = np.unique(X); ys = np.unique(Y); tab = {}
    for x in xs:
        for y in ys: tab[(x, y)] = COL.get(R.des(int(x), int(y)), (0, 0, 0)) if (0 <= y < 64 and 0 <= x < 96) else (0, 0, 0)
    xi = {v: i for i, v in enumerate(xs)}; yi = {v: i for i, v in enumerate(ys)}
    T = np.array([[tab[(x, y)] for x in xs] for y in ys], np.uint8); cols = T[np.vectorize(yi.get)(Y), np.vectorize(xi.get)(X)]
    out = (np.asarray(im, float)*0.55+cols*0.45).astype(np.uint8); G = Image.fromarray(out); d = ImageDraw.Draw(G)
    def box(x0, y0, x1, y1, c, w, lab):
        a = R.to_px(x0, y0); b = R.to_px(x1, y1); d.rectangle([a, b], outline=c, width=w); d.text((a[0]+4, a[1]+3), lab, fill=c, font=FB)
    box(R.EX0, R.EY0, R.EX1, R.EY1, (255, 255, 255), 4, "T2 ENVELOPE x40-59, y33-62"); box(R.HUB[0], R.HUB[1], R.HUB[2], R.HUB[3], (255, 255, 0), 3, "")
    for x in range(20, 73, 5):
        p = R.to_px(x, 36)[0]; d.line([(p, 0), (p, H)], fill=(255, 255, 255), width=1); d.text((p+2, H-16), f"x{x}", fill=(255, 255, 255), font=F)
    for y in range(40, 68, 5):
        p = R.to_px(46, y)[1]
        if 0 <= p < H: d.line([(0, p), (W, p)], fill=(255, 255, 255), width=1); d.text((2, p+2), f"y{y}", fill=(255, 255, 255), font=F)
    yr = R.to_px(0, 63)[1]; d.line([(0, yr), (W, yr)], fill=(255, 0, 255), width=3); d.text((R.to_px(60, 63)[0], yr+4), "REGION SOUTH EDGE (y63)", fill=(255, 0, 255), font=FB)
    G.paste(Image.new("RGB", (W, 40), (0, 0, 0)), (0, 0)); d.text((8, 3), "REFERENCE on the REAL DES MAP, approved Tamer scale (30 px = 1 tile), door anchored on entrance (46,50). White box = T2 envelope, yellow = hub.", fill=(255, 255, 255), font=F)
    d.text((8, 21), "Tint: dark green = forest habitat, light green = river bank, blue = water, tan = DES road, grey-blue = Tamer Center footprint, grey = cliff, black = outside the region.", fill=(255, 255, 255), font=F)
    G.save(OUT+"/ref_on_des_overlay.png"); print("overlay", G.size)
def plan():
    x0, x1, y0, y1 = 14, 76, 36, 70; T = 26; W, H = (x1-x0)*T, (y1-y0)*T
    G = Image.new("RGB", (W, H+60), (0, 0, 0)); d = ImageDraw.Draw(G)
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = COL.get(R.des(x, y), (0, 0, 0)) if (0 <= y < 64 and 0 <= x < 96) else (0, 0, 0)
            d.rectangle([(x-x0)*T, 60+(y-y0)*T, (x-x0+1)*T-1, 60+(y-y0+1)*T-1], fill=c)
    def P(x, y): return ((x-x0)*T, 60+(y-y0)*T)
    for x in range(x0, x1, 2): d.text(P(x, y0)[0:1]+(34,), str(x), fill=(255, 255, 255), font=FS)
    for y in range(y0, y1, 2): d.text((2, P(x0, y)[1]), str(y), fill=(255, 255, 255), font=FS)
    for (a, b, c, e, col, w) in [(R.EX0, R.EY0, R.EX1, R.EY1, (255, 255, 255), 3), (R.HUB[0], R.HUB[1], R.HUB[2], R.HUB[3], (255, 255, 0), 2), (45, 25, 51, 33, (255, 140, 0), 2)]: d.rectangle([P(a, b), P(c, e)], outline=col, width=w)
    d.text(P(R.EX0+0.2, R.EY0+0.1), "T2 envelope", fill=(255, 255, 255), font=FB)
    for r in R.ROWS_OUT:
        a, b, c, e = r["painted_tiles"]; col = ST[r["status"]]
        if r["group"] == "prop": d.rectangle([P(a, e-1), P(c, e)], fill=col); d.text(P(a, e), r["id"], fill=(255, 255, 255), font=FS); continue
        ov = Image.new("RGBA", (int((c-a)*T), int((e-b)*T)), col+(70,)); G.paste(ov, (int(P(a, b)[0]), int(P(a, b)[1])), ov); d.rectangle([P(a, b), P(c, e)], outline=col, width=3); d.text((P(a, b)[0]+3, P(a, b)[1]+2), r["id"]+" "+r["name"][:22], fill=(255, 255, 255), font=FS)
        f = r["foot_est"]; d.rectangle([P(f[0], f[1]), P(f[2], f[3])], outline=(0, 0, 0), width=1)
    mx, my = 45.6, 53.2; d.ellipse([P(mx-2, my-2), P(mx+2, my+2)], outline=(255, 215, 0), width=3)
    d.rectangle([0, 0, W, 58], fill=(0, 0, 0)); d.text((8, 5), "BLUEPRINT TRANSLATION at approved scale on the real DES map: painted rectangles of the reference objects, anchored on the Tamer Center door (46,50). Nothing moved to fit.", fill=(255, 255, 255), font=FB)
    lx = 8
    for k, lab in [("FITS", "fits T2 free ground"), ("HABITAT", "lands in forest/river habitat"), ("HARD", "overlaps road / anchor"), ("OUTSIDE", "outside region / cliff"), ("ZONE", "terrain, water, path (zone)")]:
        d.rectangle([lx, 30, lx+16, 46], fill=ST[k]); d.text((lx+22, 31), lab, fill=(255, 255, 255), font=F); lx += 240
    G.save(OUT+"/ref_translation_plan_topdown.png"); print("plan", G.size)
if __name__ == "__main__": overlay(); plan()
