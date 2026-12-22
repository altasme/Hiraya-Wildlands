"""17x9 gameplay-scale MASSING views of the T2 town masterplan on the REAL map coordinates. E1 ground/road + existing graded prop sprites (unapproved P1 look) + flat PLACEHOLDER building massing. Zero credits. Offline PNG, not Godot."""
import sys, os, json; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import compose_e1 as C, placement_lib as P, e1_lib as L
import town_t2 as T
OUT = os.path.abspath("../../overworld/masterplan_v2"); os.makedirs(OUT, exist_ok=True)
Tl = 128; GW, GH = 17, 9
FS = ImageFont.truetype("DejaVuSans.ttf", 18)
idx = json.load(open("cut/road/road_autotile_index.json")); am = np.asarray(Image.open("cut/road/road_mask_atlas.png"), float)/255; ao = np.asarray(Image.open("cut/road/road_kerb_overlay_atlas.png"), float)
def paved(x, y):
    if not (T.EX0 <= x < T.EX1 and T.EY0 <= y < T.EY1): return 0 <= x < 96 and 0 <= y < 64 and T.DES(x, y) in "=i"
    if any(b["fp"][0] <= x < b["fp"][2] and b["fp"][1] <= y < b["fp"][3] for b in T.B) or any(b["rear"][0] <= x < b["rear"][2] and b["rear"][1] <= y < b["rear"][3] for b in T.B) or T.DES(x, y) == "C": return False
    if T.DES(x, y) == "i": return True
    return (x, y) in T.ROADT or (x, y) in T.LANET or any(r[0] <= x < r[2] and r[1] <= y < r[3] for r in [T.PLAZA]+T.FORE)
def forest(x, y): return x < 40 and 0 <= x < 96 and 0 <= y < 64 and T.DES(x, y) in "fT"
def ground(wx0, wy0):
    W_, H_ = GW*Tl, GH*Tl; g = C.ground_field(W_, H_, seed=wx0*7+wy0*3+5)
    grid = np.zeros((GH+2, GW+2), bool); fo = np.zeros((GH, GW))
    for y in range(GH+2):
        for x in range(GW+2): grid[y, x] = paved(wx0+x-1, wy0+y-1)
    for y in range(GH):
        for x in range(GW): fo[y, x] = forest(wx0+x, wy0+y)
    fw = C.gf(np.kron(fo, np.ones((Tl, Tl))), 40); fm = C.sstep(fw, 0.35, 0.8)[..., None]*0.9; Fo = C.tile_at(C.TILES["FOREST"], W_, H_, 40, 200); g = g*(1-fm)+Fo*fm
    Mk = np.zeros((H_, W_)); OV = np.zeros((H_, W_, 4))
    for y in range(GH):
        for x in range(GW):
            if grid[y+1, x+1]:
                e = idx["index"][str(L.case_of(grid, x+1, y+1))]; Mk[y*Tl:(y+1)*Tl, x*Tl:(x+1)*Tl] = am[e["y"]:e["y"]+Tl, e["x"]:e["x"]+Tl]; OV[y*Tl:(y+1)*Tl, x*Tl:(x+1)*Tl] = ao[e["y"]:e["y"]+Tl, e["x"]:e["x"]+Tl]
    Pv = C.tile_at(C.TILES["PAVER_A"], W_, H_, (wx0*Tl) % 768, (wy0*Tl) % 576); pn = C.noise(W_, H_, 90, 5)[..., None]; pf = C.noise(W_, H_, 15, 6)[..., None]; Pv = Pv*(1+0.035*pn+0.04*pf)
    out0 = g*(1-Mk[..., None])+Pv*Mk[..., None]; a = OV[..., 3:4]/255; out0 = out0*(1-a)+OV[..., :3]*a
    blk = np.zeros((H_, W_))
    for (x, y), c in T.BLK.items():
        if wx0-1 <= x <= wx0+GW and wy0-1 <= y <= wy0+GH: blk[max(0, int((y-wy0-0.4)*Tl)):max(0, int((y+1-wy0+0.4)*Tl)), max(0, int((x-wx0-0.4)*Tl)):max(0, int((x+1-wx0+0.4)*Tl))] = 1
    blk[int(max(0, (51.6-wy0))*Tl):int(max(0, (54.4-wy0))*Tl), int(max(0, (47.1-wx0))*Tl):int(max(0, (49.9-wx0))*Tl)] = 1
    out, _ = C.scatter_all(out0, Mk, np.zeros((H_, W_)), C.sstep(fw, 0.35, 0.8), block=blk)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w*1.5), int(h*1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w*.15, h*.5, w*1.25, h*1.4], fill=(30, 25, 40, a)); return sh.filter(ImageFilter.GaussianBlur(max(2, w*.035)))
BCOL = {1: (150, 150, 178), 2: (205, 152, 112), 3: (180, 142, 122), 4: (165, 155, 135)}
def render(wx0, wy0, name, title):
    full = ground(wx0, wy0); d = ImageDraw.Draw(full)
    mm = C.MED.resize((2*Tl, round(2*Tl*C.MED.height/C.MED.width)), Image.LANCZOS); full.alpha_composite(mm, (int((48.5-wx0)*Tl-mm.width/2), int((53.0-wy0)*Tl-mm.height/2))) if wx0 <= 48.5 <= wx0+GW and wy0-2 <= 53 <= wy0+GH+2 else None
    for b in T.B:
        r = b["rear"]; d.rectangle([(r[0]-wx0)*Tl, (r[1]-wy0)*Tl, (r[2]-wx0)*Tl, (r[3]-wy0)*Tl], fill=(46, 96, 52, 255), outline=(30, 70, 38, 255), width=3)
    dl = []
    for b in T.B: dl.append((b["fp"][3], (b["fp"][0]+b["fp"][2])/2, "b", b))
    for it in T.items: dl.append((it["y"], it["x"], "p", it))
    for n, x, y in T.NPC: dl.append((y+1, x+0.5, "n", (n, x, y)))
    for y_, x_, k, o in sorted(dl, key=lambda q: (q[0], q[1])):
        if k == "b":
            b = o
            for r in T.vrs(b):
                x0, y0, x1, y1 = [(r[0]-wx0)*Tl, (r[1]-wy0)*Tl, (r[2]-wx0)*Tl, (r[3]-wy0)*Tl]
                if x1 < 0 or x0 > GW*Tl or y1 < 0 or y0 > GH*Tl: continue
                full.alpha_composite(shadow(x1-x0, 40), (int(x0-(x1-x0)*0.1), int(y1-30))); d.rectangle([x0, y0, x1, y1], fill=BCOL[b["imp"]]+(255,), outline=(250, 250, 250, 255), width=3); d.rectangle([x0, y0, x1, y0+min(0.22*(y1-y0), 1.2*Tl)], fill=(105, 100, 118, 255))
            dx = (b["door"][0]+0.5-wx0)*Tl; yb = (b["fp"][3]-wy0)*Tl; d.rectangle([dx-0.55*Tl, yb-2.1*Tl, dx+0.55*Tl, yb], fill=(62, 42, 32, 255), outline=(255, 255, 255, 255), width=2)
            r0 = T.vrs(b)[0]; d.text(((r0[0]-wx0)*Tl+8, (r0[1]-wy0)*Tl+6+0.3*Tl), f'{b["id"]} {b["name"]} (PLACEHOLDER MASSING)', fill=(255, 255, 255, 255), font=FS)
        elif k == "p":
            it = o; w_, h_ = P.visual_size(it["prop"], T.ASP[it["prop"]]); sp = T.SPR[it["prop"]].resize((round(w_*Tl), round(h_*Tl)), Image.LANCZOS); fx = P.ANCHOR.get(it["prop"], 0.0); cx, bb = (it["x"]-wx0)*Tl, (it["y"]-wy0)*Tl
            if cx < -300 or cx > GW*Tl+300 or bb < -50 or bb > GH*Tl+600: continue
            full.alpha_composite(shadow(sp.width*0.8, max(8, sp.height//7)), (int(cx-sp.width*.6), int(bb-max(8, sp.height//7)*1.15))); full.alpha_composite(sp, (int(cx-(0.5+fx)*sp.width), int(bb-sp.height)))
        else:
            n, x, y = o; q = ((x+0.5-wx0)*Tl, (y+0.5-wy0)*Tl)
            if 0 <= q[0] <= GW*Tl and 0 <= q[1] <= GH*Tl: d.ellipse([q[0]-16, q[1]-16, q[0]+16, q[1]+16], outline=(255, 235, 60, 255), width=3); d.text((q[0]+20, q[1]-10), "ambient NPC (placeholder): "+n, fill=(255, 235, 60, 255), font=FS)
    k = 1920/(GW*Tl); full = full.convert("RGB").resize((1920, round(GH*Tl*k)), Image.LANCZOS)
    G = Image.new("RGB", (1920, 1080), (0, 0, 0)); G.paste(full, (0, 31)); ImageDraw.Draw(G).text((12, 6), title+f"  | x{wx0}-{wx0+GW-1}, y{wy0}-{wy0+GH-1} | 17x9 gameplay scale | massing PLACEHOLDERS, unapproved props | offline PNG, not Godot", fill=(255, 255, 255), font=FS)
    G.save(f"{OUT}/{name}.png"); G.convert("L").convert("RGB").save(f"{OUT}/{name}_grey.png"); print("saved", name)
if __name__ == "__main__":
    render(40, 45, "t2_view_A_tamer_center_spawn_plaza", "VIEW A Tamer Center, spawn, plaza, workshop")
    render(42, 33, "t2_view_B_north_quarter", "VIEW B north quarter (homes, market, spine, lane)")
    render(41, 54, "t2_view_C_south_promenade", "VIEW C south side (cafe, hero tree, promenade)")
