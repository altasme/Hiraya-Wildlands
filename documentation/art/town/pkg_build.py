"""Builds the data and images of TOWN PACKAGE v2 (H-ART-0165). No generation, no credits."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import town_pkg as P, ref_registry as RR, buildings_spec as BS
import ref_translation as R
IM = "images/"; D = "data/"
REF = Image.open(os.path.join(HERE, "reference/director_reference_town_v1.png")).convert("RGB")
F = lambda n: ImageFont.truetype("DejaVuSans.ttf", n); FB = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n)
COL = dict(BLD=(255, 80, 60), LMK=(255, 0, 200), STR=(255, 200, 0), WAL=(160, 160, 160), FEN=(190, 120, 40), LMP=(255, 255, 60), BAN=(0, 220, 220), BEN=(255, 150, 0), PLT=(240, 120, 200), ISL=(120, 255, 120), TRE=(0, 160, 0), SHR=(90, 200, 90), ROK=(200, 200, 200), FLW=(255, 120, 120), WTR=(40, 140, 255), PTH=(230, 190, 120), PAV=(200, 170, 140), NPC=(255, 255, 255), PRP=(120, 120, 255), EMB=(0, 255, 160))
E_ = P.E_; ROWS = P.rows
# ---------- registry csv and annotated reference
with open(D+"reference_registry.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "category", "name", "ref_px_x0", "ref_px_y0", "ref_px_x1", "ref_px_y1", "ref_base_y", "tile_x0", "tile_y0", "tile_x1", "tile_y1", "base_tile_y", "note"])
    for e in E_: w.writerow([e["id"], e["cat"], e["name"], *e["box"], e["base"], *e["tile_box"], e["base_tile_y"], e["note"]])
def annotate(im, scale, off, ids=True):
    d = ImageDraw.Draw(im, "RGBA"); f = F(9 if scale == 1 else 14)
    for e in E_:
        b = e["box"]; x0 = (b[0]-off[0])*scale; y0 = (b[1]-off[1])*scale; x1 = (b[2]-off[0])*scale; y1 = (b[3]-off[1])*scale
        if x1 < 0 or y1 < 0 or x0 > im.width or y0 > im.height: continue
        c = COL[e["cat"]]; d.rectangle([x0, y0, x1, y1], outline=c+(255,), width=1 if e["cat"] in ("TRE", "SHR", "PTH", "PAV", "WTR") else 2)
        if ids and e["cat"] not in ("TRE", "SHR", "ROK", "FLW", "PTH", "PAV"):
            t = e["id"]; tw = d.textlength(t, font=f); d.rectangle([x0, y0, x0+tw+3, y0+f.size+3], fill=(0, 0, 0, 170)); d.text((x0+2, y0+1), t, fill=c+(255,), font=f)
    return im
annotate(REF.copy(), 1, (0, 0)).save(IM+"p1_reference_annotated_full.png")
for qi, (qx, qy) in enumerate([(0, 0), (836, 0), (0, 470), (836, 470)]):
    c = REF.crop((qx, qy, qx+836, qy+471)).resize((1672, 942), Image.LANCZOS); annotate(c, 2, (qx, qy)).save(IM+f"p1_reference_annotated_q{qi+1}.png")
# ---------- master blueprint (tile space)
TS = 28; FX0, FX1, FY0, FY1 = P.FX0, P.FX1, P.FY0, P.FY1; OX0, OY0 = 14, 33; OX1, OY1 = 79, 69
def tcol(ch):
    return {"T": (52, 84, 50), "C": (90, 110, 140), "~": (60, 130, 210), "B": (150, 110, 60), "=": (190, 160, 110), ".": (214, 196, 168), "f": (120, 160, 90), "r": (150, 190, 110), "e": (255, 255, 120), "S": (255, 150, 150), "s": (150, 255, 150), "#": (70, 70, 70), "G": (230, 230, 230)}.get(ch, (150, 150, 150))
def base_map(ts=TS):
    W_ = (OX1-OX0)*ts; H_ = (OY1-OY0)*ts; im = Image.new("RGB", (W_+40, H_+30), (30, 30, 30)); d = ImageDraw.Draw(im)
    for y in range(OY0, OY1):
        for x in range(OX0, OX1):
            d.rectangle([40+(x-OX0)*ts, 30+(y-OY0)*ts, 40+(x-OX0+1)*ts-1, 30+(y-OY0+1)*ts-1], fill=tcol(ROWS[y][x]))
    f = F(10)
    for x in range(OX0, OX1):
        d.line([(40+(x-OX0)*ts, 30), (40+(x-OX0)*ts, im.height)], fill=(0, 0, 0, 60) if x % 5 else (0, 0, 0), width=1)
        if x % 5 == 0: d.text((40+(x-OX0)*ts+2, 14), str(x), fill=(255, 255, 255), font=f)
    for y in range(OY0, OY1):
        d.line([(40, 30+(y-OY0)*ts), (im.width, 30+(y-OY0)*ts)], fill=(0, 0, 0), width=1)
        if y % 5 == 0: d.text((6, 30+(y-OY0)*ts+2), str(y), fill=(255, 255, 255), font=f)
    return im, d
def T2P(tx, ty, ts=TS): return 40+(tx-OX0)*ts, 30+(ty-OY0)*ts
im, d = base_map(); f = F(10); fb = FB(11)
for e in E_:
    if e["cat"] in ("TRE", "SHR", "FLW"): continue
    b = e["tile_box"]; x0, y0 = T2P(b[0], b[1]); x1, y1 = T2P(b[2], b[3]); c = COL[e["cat"]]
    d.rectangle([x0, y0, x1, y1], outline=c, width=2 if e["cat"] in ("BLD", "LMK") else 1)
    if e["cat"] in ("BLD", "LMK", "WTR") and "River" not in e["name"]:
        d.text((x0+3, y0+2), BS.B.get(e["id"], {}).get("short", e["name"][:18]), fill=(255, 255, 255), font=fb)
for e in E_:
    if e["cat"] == "TRE":
        b = e["tile_box"]; x0, y0 = T2P(b[0], b[1]); x1, y1 = T2P(b[2], b[3]); d.ellipse([x0, y0, x1, y1], outline=(20, 120, 20), width=1)
sx, sy = T2P(48.5, 51.5); d.ellipse([sx-5, sy-5, sx+5, sy+5], outline=(255, 0, 0), width=3); d.text((sx+8, sy-6), "spawn (48,51)", fill=(255, 255, 255), font=fb)
im.save(IM+"p2_master_blueprint.png")
# ---------- navigation overlay
im, d = base_map(); cam = {}
dist = P.DIST
for y in range(OY0, OY1):
    for x in range(OX0, OX1):
        if P.FX0 <= x <= P.FX1 and P.FY0 <= y <= P.FY1 and ROWS[y][x] not in "#T~C":
            d.rectangle([40+(x-OX0)*TS+3, 30+(y-OY0)*TS+3, 40+(x-OX0+1)*TS-4, 30+(y-OY0+1)*TS-4], outline=(0, 255, 0))
doors = []
for bid, s in BS.B.items():
    e = next(q for q in E_ if q["id"] == bid); px, py = s["door"]; tx, ty = R.to_tile(px, py); tx = math.floor(tx); ty0 = math.floor(ty)
    cand = [(tx, ty0), (tx, ty0+1), (tx-1, ty0), (tx+1, ty0)]
    ok = next((c for c in cand if c in dist), None)
    doors.append(dict(id=bid, name=s["short"], door_px=[px, py], door_tile=[tx, ty0], interact_tile=list(ok) if ok else None, reachable=bool(ok), steps_from_spawn=dist.get(ok) if ok else None))
    ix, iy = T2P(tx+0.5, ty+0.0); d.polygon([(ix, iy-8), (ix+7, iy), (ix, iy+8), (ix-7, iy)], fill=(255, 220, 0), outline=(0, 0, 0))
    if ok: jx, jy = T2P(ok[0]+0.5, ok[1]+0.5); d.ellipse([jx-4, jy-4, jx+4, jy+4], outline=(255, 0, 255), width=2)
for e in E_:
    if e["cat"] == "NPC":
        cx, cy = T2P(e["cx_tile"], e["base_tile_y"]-0.5); d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=(255, 0, 255), outline=(255, 255, 255))
    if e["cat"] in ("BLD", "LMK", "LMP", "BEN", "PRP", "NPC", "ISL"):
        sx_, sy_ = T2P(e["cx_tile"], e["base_tile_y"]); d.ellipse([sx_-2, sy_-2, sx_+2, sy_+2], fill=(255, 255, 255))
sx, sy = T2P(48.5, 51.5); d.ellipse([sx-6, sy-6, sx+6, sy+6], outline=(255, 0, 0), width=3)
lx = 60; ly = 34*TS//1
d.rectangle([im.width-330, 36, im.width-6, 150], fill=(0, 0, 0)); L = [("green outline: walkable tile", (0, 255, 0)), ("red: blocked (T tree/prop/wall/building, C Tamer Center)", (255, 90, 90)), ("blue: water; brown: bridge deck", (90, 160, 255)), ("yellow diamond: door; magenta ring: interaction tile", (255, 220, 0)), ("magenta dot: ambient NPC; white dot: sorting origin", (255, 0, 255))]
for i, (t, c) in enumerate(L): d.text((im.width-324, 42+i*20), t, fill=c, font=F(11))
im.save(IM+"p6_navigation_overlay.png")
# ---------- camera visibility: all 17x9 windows centred on walkable frame tiles
VIS = []; SORTED = [e for e in E_ if e["cat"] not in ("PTH", "PAV", "WTR")]
heat = np.zeros((FY1-FY0+1, FX1-FX0+1), int)
for cy in range(FY0, FY1+1):
    for cx in range(FX0, FX1+1):
        if not P.walk(cx, cy): continue
        x0, x1, y0, y1 = cx-8, cx+9, cy-4, cy+5; n = 0
        for e in SORTED:
            b = e["tile_box"]
            if b[2] > x0 and b[0] < x1 and b[3] > y0 and b[1] < y1: n += 1
        VIS.append(n); heat[cy-FY0, cx-FX0] = n
vis = dict(windows=len(VIS), min=int(min(VIS)), mean=round(sum(VIS)/len(VIS), 1), max=int(max(VIS)), p95=int(np.percentile(VIS, 95)))
hm = Image.new("RGB", ((FX1-FX0+1)*20, (FY1-FY0+1)*20), (20, 20, 20)); dh = ImageDraw.Draw(hm); mx = heat.max()
for y in range(heat.shape[0]):
    for x in range(heat.shape[1]):
        v = heat[y, x]
        if v: t = v/mx; dh.rectangle([x*20, y*20, x*20+19, y*20+19], fill=(int(255*t), int(200*(1-abs(2*t-1))), int(255*(1-t))))
hm.save(IM+"p6_camera_visibility_heatmap.png")
# ---------- side by side: reference vs blueprint redrawn in reference px space
def layout_px():
    W_, H_ = REF.size; out = Image.new("RGB", (W_, H_), (26, 38, 30)); d = ImageDraw.Draw(out)
    for ty in range(P.FY0-2, min(P.FY1+3, 70)):
        for tx in range(P.FX0-2, min(P.FX1+3, 96)):
            ch = ROWS[ty][tx]; x0, y0 = R.to_px(tx, ty); x1, y1 = R.to_px(tx+1, ty+1)
            d.rectangle([x0, y0, x1, y1], fill=tcol(ch))
    for e in E_:
        if e["cat"] in ("TRE", "SHR", "FLW", "PTH", "PAV"): continue
        b = e["box"]; c = COL[e["cat"]]; d.rectangle(b, outline=c, width=2 if e["cat"] in ("BLD", "LMK") else 1)
        if e["cat"] in ("BLD", "LMK"): d.text((b[0]+3, b[1]+2), BS.B.get(e["id"], {}).get("short", e["name"][:14]), fill=(255, 255, 255), font=FB(12))
    for e in E_:
        if e["cat"] == "TRE": d.ellipse(e["box"], outline=(20, 150, 20))
    return out
L_ = layout_px(); sb = Image.new("RGB", (REF.width*2+30, REF.height+60), (15, 15, 15)); sb.paste(REF, (0, 60)); sb.paste(L_, (REF.width+30, 60)); ds = ImageDraw.Draw(sb)
ds.text((10, 10), "LEFT: director's reference (composition source only; rendering style is NOT copied)", fill=(255, 255, 255), font=FB(20)); ds.text((REF.width+40, 10), "RIGHT: translated blueprint on the proposed 96x70 map (same pixel frame, tile grid 30 px)", fill=(255, 255, 255), font=FB(20))
sb.save(IM+"p9_reference_beside_blueprint.png")
# ---------- building sheet: reference crop + dimension diagram
bl = [e for e in E_ if e["id"] in BS.B]; rowh = 230; sheet = Image.new("RGB", (1500, rowh*len(bl)+20), (24, 24, 28)); ds = ImageDraw.Draw(sheet)
dims = {}
for i, e in enumerate(bl):
    b = e["box"]; w, h = b[2]-b[0], b[3]-b[1]; sc = min(210/h, 330/w); c = REF.crop(b).resize((max(1, int(w*sc)), max(1, int(h*sc))), Image.LANCZOS); y0 = 10+i*rowh; sheet.paste(c, (10, y0))
    tb = e["tile_box"]; wt, ht = tb[2]-tb[0], tb[3]-tb[1]; s = BS.B[e["id"]]
    n = [k for k, v in P.LAB.items() if v == e["id"]]; bw = (max(x for x, y in n)-min(x for x, y in n)+1) if n else 0; bd = (max(y for x, y in n)-min(y for x, y in n)+1) if n else 0
    dims[e["id"]] = dict(tiles_w=round(wt, 1), tiles_h=round(ht, 1), px128_w=round(wt*128), px128_h=round(ht*128), blocked_tiles=len(n), foot_w=bw, foot_d=bd)
    ds.text((370, y0+2), f'{e["id"]}  {s["short"]}', fill=(255, 220, 120), font=FB(16))
    ds.text((370, y0+26), f'painted mass {wt:.1f} x {ht:.1f} tiles  =  {round(wt*128)} x {round(ht*128)} px @128 px/tile; ground footprint {bw} x {bd} tiles ({len(n)} blocked)', fill=(220, 220, 220), font=F(12))
    for j, (k, t) in enumerate([("Facade", s["facade"]), ("Roof", s["roof"]), ("Entrance", s["entrance"])]):
        words = (k+": "+t).split(); line = ""; yy = y0+50+j*50
        for wd in words:
            if len(line)+len(wd) > 135: ds.text((370, yy), line, fill=(200, 200, 200), font=F(11)); yy += 13; line = ""
            line += wd+" "
        ds.text((370, yy), line, fill=(200, 200, 200), font=F(11))
    gx = 1260; ds.rectangle([gx, y0+10, gx+min(220, int(wt*14)), y0+10+min(200, int(ht*14))], outline=(255, 120, 90), width=2)
    ds.text((gx, y0+4), "ground/massing outline (14 px per tile)", fill=(150, 150, 150), font=F(9))
sheet.save(IM+"p3_building_sheet_reference_and_dimensions.png")
json.dump(dict(dims=dims, doors=doors, vis=vis, fixes=[list(x) for x in P.FIXES]), open(D+"_metrics.json", "w"), indent=1)
print(vis); print([ (x["id"], x["reachable"], x["steps_from_spawn"]) for x in doors])
