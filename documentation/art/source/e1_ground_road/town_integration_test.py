"""Zero-credit environment composition test of the Tamer Center (Phase A outputs only) at gameplay scale, BEFORE (pasted sprite) vs AFTER (integration standard). Offline Pillow render, NOT Godot."""
import sys, os, json, math, random; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan"); sys.path.insert(0, "../../town")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import compose_e1 as C, e1_lib as L, building_integration as BI, town_pkg as P
OUT = os.path.abspath("../../town/integration"); os.makedirs(OUT, exist_ok=True); PH = os.path.abspath("../../town/phase_a")
Tl = 128; rows = P.rows; KERB = 0.45
idx = json.load(open("cut/road/road_autotile_index.json")); am = np.asarray(Image.open("cut/road/road_mask_atlas.png"), float)/255; ao = np.asarray(Image.open("cut/road/road_kerb_overlay_atlas.png"), float)
def ch(x, y): return rows[y][x] if 0 <= x < 96 and 0 <= y < 70 else "#"
def paved(x, y):
    c = ch(x, y)
    if c in ".=eSsB": return True
    if y >= 48 and 37 <= x <= 53 and y <= 55: return True   # apron + lamp bases: paving runs right up to the foundation, no grass rectangle, no kerb at the base (lamps/planters stand ON the paving)
    return False
def ground(wx0, wy0, GW, GH):
    W_, H_ = GW*Tl, GH*Tl; g = C.ground_field(W_, H_, seed=wx0*7+wy0*3+5)
    grid = np.zeros((GH+2, GW+2), bool)
    for y in range(GH+2):
        for x in range(GW+2): grid[y, x] = paved(wx0+x-1, wy0+y-1)
    Mk = np.zeros((H_, W_)); OV = np.zeros((H_, W_, 4))
    for y in range(GH):
        for x in range(GW):
            if grid[y+1, x+1]:
                e = idx["index"][str(L.case_of(grid, x+1, y+1))]; Mk[y*Tl:(y+1)*Tl, x*Tl:(x+1)*Tl] = am[e["y"]:e["y"]+Tl, e["x"]:e["x"]+Tl]; OV[y*Tl:(y+1)*Tl, x*Tl:(x+1)*Tl] = ao[e["y"]:e["y"]+Tl, e["x"]:e["x"]+Tl]
    Pv = C.tile_at(C.TILES["PAVER_A"], W_, H_, (wx0*Tl) % 768, (wy0*Tl) % 576); pn = C.noise(W_, H_, 90, 5)[..., None]; pf = C.noise(W_, H_, 15, 6)[..., None]; Pv = Pv*(1+0.035*pn+0.04*pf)
    # organic edges: displace the paving mask with low-frequency noise, soften it, and thin the kerb overlay so lanes read as worn roads, not channels
    nx = C.noise(W_, H_, 26, 31)*7; ny = C.noise(W_, H_, 26, 32)*7; yy, xx = np.mgrid[0:H_, 0:W_]
    import cv2; Mk = cv2.remap(Mk.astype(np.float32), (xx+nx).astype(np.float32), (yy+ny).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); OVa = cv2.remap(OV.astype(np.float32), (xx+nx).astype(np.float32), (yy+ny).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    OVa[..., 3] *= KERB; Mk = np.clip(Mk, 0, 1)
    out0 = g*(1-Mk[..., None])+Pv*Mk[..., None]; a = OVa[..., 3:4]/255; out0 = out0*(1-a)+OVa[..., :3]*a
    blk = np.zeros((H_, W_))
    for (x0, y0, x1, y1) in [(38.5, 41, 52.6, 50.3)]:
        blk[int((y0-wy0)*Tl):int((y1-wy0)*Tl), int((x0-wx0)*Tl):int((x1-wx0)*Tl)] = 1
    blk = np.clip(blk, 0, 1)
    out, _ = C.scatter_all(out0, Mk, np.zeros((H_, W_)), np.zeros((H_, W_)), block=blk)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
man = json.load(open(PH+"/phase_a_manifest.json"))["tamer_center"]; PPT = man["native_px_per_tile"]
base0 = Image.open(PH+"/town_tamer_center__base.png"); over0 = Image.open(PH+"/town_tamer_center__over.png")
W0, H0 = base0.size; DOORX = man["door_px_in_sprite"][0]
SEGS = [("fence", 0, 140), ("planter", 140, 465), ("steps", 452, 892), ("planter", 878, 1190), ("fence", 1190, W0)]
pools = [(DOORX, 1.7*PPT, 0.5*PPT, 0.34), (300, 1.6*PPT, 0.42*PPT, 0.20), (1080, 1.6*PPT, 0.42*PPT, 0.20)]
base_g = BI.grade_base(base0, PPT); shd, shd_off = BI.shadow_decal(base0, PPT); glw, glw_off = BI.glow_decal(base0, PPT, DOORX, pools); frg, frg_off = BI.fringe_layer(base0, PPT, SEGS); fl, fl_off = BI.flank_decal(base0, PPT); sf, sf_off = BI.side_fringe(base0, PPT)
for n, im in [("town_tamer_center__base_graded", base_g), ("town_tamer_center__shadow", shd), ("town_tamer_center__glow", glw), ("town_tamer_center__fringe", frg), ("town_tamer_center__flank", fl), ("town_tamer_center__sidefringe", sf)]: im.save(f"{PH}/{n}.png")
json.dump({"shadow_offset_px": shd_off, "glow_offset_px": glw_off, "fringe_offset_px": frg_off, "flank_offset_px": fl_off, "sidefringe_offset_px": sf_off, "segments": SEGS}, open(PH+"/integration_offsets.json", "w"))
# APPROVED FRONT-FACING lamp post (Beast-matched direction test, D-ART-087/088): dt_lamp_graded.png. The three-quarter p0_lamp_post.png is REJECTED, DO NOT USE.
lamp = Image.open("../direction_test_beast_match/cut/dt_lamp_graded.png").convert("RGBA"); _a = np.asarray(lamp)[..., 3]; _ys = np.where(_a > 24)[0].max(); LAMP_AX = float(np.where(_a[_ys-6] > 24)[0].mean())/lamp.width
tam = Image.open("../../../../client/assets/world/placeholder/world_ph__npc_player.png").convert("RGBA")
for _n, _im in BI.lamp_states(lamp).items(): _im.save(f"{PH}/town_lamp__{_n}.png")
def sc(im, k): return im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
def compose(wx0, wy0, GW, GH, S, integrated, title, name):
    g = ground(wx0, wy0, GW, GH).resize((round(GW*S), round(GH*S)), Image.LANCZOS); cv = g.copy(); k = S/PPT
    def P2(tx, ty): return ((tx-wx0)*S, (ty-wy0)*S)
    x0t, y0t = man["tile_top_left"]; bx, by = P2(x0t, y0t)
    def put(layer, off, dx=0.0, dy=0.0):
        im = sc(layer, k); cv.alpha_composite(im, (round(bx+off[0]*k), round(by+off[1]*k))) if True else None
    if integrated:
        put(fl, fl_off); put(sf, sf_off); put(shd, shd_off); put(glw, glw_off); put(base_g, (0, 0)); put(frg, frg_off)
    else:
        put(base0, (0, 0))
    # props sorted with the Tamer by feet row
    items = []
    for tx, ty in [(39.0, 52.6), (52.3, 52.7)]:
        lw = sc(lamp, (3.0*S)/lamp.height); items.append((ty, lw, tx, ty, LAMP_AX))
    th = sc(tam, (1.9*S)/tam.height); items.append((50.95, th, 46.5, 50.95, 0.5))
    for _, im, tx, ty, ax in sorted(items, key=lambda i: i[0]):
        px, py = P2(tx, ty)
        if integrated:
            pd = int(S*0.3); sw = int(im.width*0.9); sh = Image.new("RGBA", (sw+2*pd, int(S*0.3)+2*pd), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([pd, pd, pd+sw, pd+int(S*0.3)], fill=(30, 22, 44, 105)); sh = sh.filter(ImageFilter.GaussianBlur(S*0.06)); cv.alpha_composite(sh, (round(px-sh.width/2+S*0.18), round(py-sh.height/2)))
        cv.alpha_composite(im, (round(px-ax*im.width), round(py-im.height)))
    put(over0, (0, 0))
    out = cv.convert("RGB"); d = ImageDraw.Draw(out); d.rectangle([0, 0, out.width, 26], fill=(0, 0, 0)); d.text((8, 5), title, fill=(255, 255, 255), font=ImageFont.truetype("DejaVuSans-Bold.ttf", 15)); out.save(f"{OUT}/{name}.png"); return out
S = 1920/17
b17 = compose(38, 46, 17, 9, S, False, "BEFORE: sprite pasted on the ground (17x9 view, 1920x1080 equivalent). Pillow composite, NOT Godot.", "before_17x9")
a17 = compose(38, 46, 17, 9, S, True, "AFTER: integration standard (grade, AO and cast shadow, window light, paving lap, tufts and litter). Pillow composite, NOT Godot.", "after_17x9")
bw = compose(32, 38, 30, 18, 64, False, "BEFORE (wide context, 64 px per tile)", "before_wide"); aw = compose(32, 38, 30, 18, 64, True, "AFTER (wide context, 64 px per tile)", "after_wide")
print(a17.size, aw.size)
