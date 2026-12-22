"""E1 composition v2 built with the Placement System (zero credit): template layout -> validator -> render (gameplay scale 17x9) + nav overlay + sorting test + scale lineup + template gallery."""
import numpy as np, json, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import binary_dilation
import sys; sys.path.insert(0, "../../placement")
import compose_e1 as C
import placement_lib as P
OUT = C.OUT; f = ImageFont.load_default(); K = C.K; TS = 1920/C.GW; OY = 31
SD = C.ROOT+"/documentation/art/source/direction_test_beast_match/cut"
SPR = {n: Image.open(f"{SD}/dt_{n}_graded.png").convert("RGBA") for n in ("tree", "shrub", "lamp", "bench", "planter", "board", "sign")}
ASP = {n: im.width/im.height for n, im in SPR.items()}
for n, im in SPR.items(): P.ANCHOR[n] = P.measure_anchor(im)
print("measured anchors (fraction of width from centre):", {k: round(v, 3) for k, v in P.ANCHOR.items()})
# ---- plaza: remove the old islands (focal point = medallion, no bench in it) ----
C.grid[2, 10] = True; C.grid[2, 11] = True
PLAZA = (9, 1, 16, 4); MED = (12.5, 2.5)
CTX = dict(aspect=ASP, view=(0, 0, 17, 9), max_props=14,
           routes=[(7, 0, 9, 9), (0, 5, 15, 7), (13, 7, 15, 9)], entrances=[(9, 1, 9.7, 4)],
           landmarks=[dict(name="plaza medallion", circle=(MED[0], MED[1], 1.4), vis=(MED[0]-1, MED[1]-1, MED[0]+1, MED[1]+1))])
out0, M0, ew, fw, g0 = C.build_world()
def surface(x, y):
    cx, cy = int(min(max(x, 0), 16.99)), int(min(max(y, 0), 8.99)); px, py = int(min(max(x*128, 0), C.WW-1)), int(min(max(y*128, 0), C.WH-1))
    if C.grid[cy, cx]: return "plaza" if (PLAZA[0] <= x <= PLAZA[2] and PLAZA[1] <= y <= PLAZA[3]) else "route"
    if ew[py, px] > 0.5: return "earth"
    if fw[py, px] > 0.5: return "forest"
    return "grass"
CTX["surface"] = surface
# ---- layout from templates ----
items = []
for t in (P.plaza_frame(PLAZA, "W"), P.intersection_frame(8.0, 6.0, 1.0, skip=("NE", "SW"), sign_corner="SE"), P.rest_area(12.5, 4.9, 1.6), P.habitat_entrance(5.2, 1.55, "W"), P.edge_frame(17.0, 8.9), P.edge_soften(4.5, 4.85)):
    items += [dict(prop=p, x=round(x, 2), y=round(y, 2), tag=tag) for p, x, y, tag in t]
RES, FAIL, SIZES = P.validate(items, CTX)
WAY = [("avenue west to east end", (0.3, 6.0), (14.7, 6.0)), ("north-south road top to bottom", (8.0, 0.3), (8.0, 8.7)), ("plaza entrance to medallion", (8.0, 2.5), (12.5, 2.5)), ("plaza entrance to far (east) side", (8.0, 2.5), (15.3, 2.5)),
       ("junction to notice board apron", (8.0, 2.5), (5.2, 2.0)), ("junction to sign apron", (8.0, 8.5), (9.55, 8.7)), ("avenue to bench 1 apron", (8.0, 6.0), (10.7, 5.3)), ("avenue to bench 2 apron", (8.0, 6.0), (13.9, 5.3)), ("Tamer spot to avenue", (8.0, 4.6), (3.0, 6.0))]
NAV, BLK = P.nav_check(items, CTX, WAY)
print("FAILURES:", [(r["rule"], r["detail"]) for r in FAIL]); print("NAV:", [(n["pair"], n["ok"]) for n in NAV]); print("SIZES:", SIZES)
# ---- render ----
blk = np.zeros((C.WH, C.WW))
for i in items:
    for r in (P.foot_rect(i["prop"], i["x"], i["y"]), P.apron_rect(i["prop"], i["x"], i["y"]) or (0, 0, 0, 0)):
        blk[max(0, int((r[1]-0.3)*128)):int((r[3]+0.3)*128), max(0, int((r[0]-0.3)*128)):int((r[2]+0.3)*128)] = 1
blk[int((MED[1]-1.5)*128):int((MED[1]+1.5)*128), int((MED[0]-1.5)*128):int((MED[0]+1.5)*128)] = 1
out, placed = C.scatter_all(out0, M0, ew, fw, block=blk)
cv = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA"); mm = C.MED.resize((2*C.T, round(2*C.T*C.MED.height/C.MED.width)), Image.LANCZOS); cv.alpha_composite(mm, (int(MED[0]*C.T-mm.width/2), int(MED[1]*C.T-mm.height/2)))
world = cv.convert("RGB"); world.save("cut/e1_world_v2_authored.png")
def beast(i): return Image.open(f"{C.ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
tam = Image.open(C.ROOT+"/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); tam = tam.resize((round(96*K), round(144*K)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w*1.5), int(h*1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w*.15, h*.5, w*1.25, h*1.4], fill=(30, 25, 40, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w*.035)))
def sprite_for(i):
    w, h = P.visual_size(i["prop"], ASP[i["prop"]]); return SPR[i["prop"]].resize((round(w*TS), round(h*TS)), Image.LANCZOS)
def draw_list(extra=()):
    L = [dict(kind="prop", y=i["y"], x=i["x"], im=sprite_for(i), name=i["prop"], fx=P.ANCHOR.get(i["prop"], 0.0)) for i in items]
    L += [dict(kind="actor", y=y, x=x, im=im, name=n, fx=0.0) for n, x, y, im in extra]; return sorted(L, key=lambda d: (d["y"], d["x"]))
def paint(base, lst, ox=0, oy=OY, ts=TS, shadows=True):
    for d in lst:
        im = d["im"]; cx, b = ox+d["x"]*ts, oy+d["y"]*ts
        fx = d.get("fx", 0.0); lx = cx-(0.5+fx)*im.width
        if shadows: base.alpha_composite(shadow(im.width*0.8, max(14, im.height//7)), (int(cx-im.width*.6), int(b-max(14, im.height//7)*1.15)))
        base.alpha_composite(im, (int(lx), int(b-im.height)))
def frame(grey=False, props=True, cap="", name="x.png"):
    full = Image.new("RGBA", (1920, 1080), (0, 0, 0, 255)); full.alpha_composite(world.resize((1920, round(C.WH*1920/C.WW)), Image.LANCZOS).convert("RGBA"), (0, OY))
    if props:
        ex = [("Tamer", 8.0, 4.6, tam)]
        for n, x, y, sc in ((2, 2.6, 4.0, .50), (1, 11.0, 8.2, .60)):
            bm = beast(n); ex.append((f"Beast {n}", x, y, bm.resize((round(bm.width*sc), round(bm.height*sc)), Image.LANCZOS)))
        paint(full, draw_list(ex))
    d = ImageDraw.Draw(full); d.rectangle([0, 0, 1920, 28], fill=(0, 0, 0, 255)); d.text((12, 9), cap, fill=(255, 255, 255, 255), font=f)
    im = full.convert("RGB"); im = im.convert("L").convert("RGB") if grey else im; im.save(f"{OUT}/{name}", optimize=True); return full
if __name__ == "__main__":
    cap = "E1 v2 (placement-standard layout, zero credit): 17x9 gameplay scale. ART test layout, NOT a DES map. Props from templates; Tamer/Beasts pasted for scale and readability only."
    frame(False, True, cap, "e1_v2_assembled_17x9_1920x1080.png"); frame(True, True, "E1 v2 GREYSCALE hierarchy check", "e1_v2_assembled_greyscale.png")
    # nav/footprint overlay
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); S = lambda x, y: (x*TS, OY+y*TS)
    for r in CTX["routes"]: d.rectangle([*S(r[0], r[1]), *S(r[2], r[3])], fill=(60, 140, 255, 60), outline=(60, 140, 255, 200))
    for r in CTX["entrances"]: d.rectangle([*S(r[0], r[1]), *S(r[2], r[3])], fill=(40, 220, 120, 90), outline=(40, 220, 120, 255))
    d.ellipse([*S(MED[0]-1.4, MED[1]-1.4), *S(MED[0]+1.4, MED[1]+1.4)], outline=(255, 230, 60, 255), width=3)
    for i in items:
        fr = P.foot_rect(i["prop"], i["x"], i["y"]); d.rectangle([*S(fr[0], fr[1]), *S(fr[2], fr[3])], fill=(255, 60, 60, 140), outline=(255, 255, 255, 255))
        a = P.apron_rect(i["prop"], i["x"], i["y"]); 
        if a: d.rectangle([*S(a[0], a[1]), *S(a[2], a[3])], outline=(255, 160, 40, 255), width=2)
        d.ellipse([S(i["x"], i["y"])[0]-4, S(i["x"], i["y"])[1]-4, S(i["x"], i["y"])[0]+4, S(i["x"], i["y"])[1]+4], fill=(255, 255, 0, 255)); d.text((S(i["x"], i["y"])[0]+6, S(i["x"], i["y"])[1]-6), i["prop"], fill=(255, 255, 255, 255), font=f)
    base = Image.open(f"{OUT}/e1_v2_assembled_17x9_1920x1080.png").convert("RGBA"); base.alpha_composite(ov); dd = ImageDraw.Draw(base); dd.rectangle([0, 0, 1920, 28], fill=(0, 0, 0, 255))
    dd.text((12, 9), "E1 v2 collision/placement overlay: blue=routes (clear), green=entrance (clear), yellow ring=medallion clear zone, red=PROPOSED footprints, orange=interaction aprons, yellow dot=sorting origin", fill=(255, 255, 255, 255), font=f); base.convert("RGB").save(f"{OUT}/e1_v2_nav_overlay.png")
    json.dump(dict(items=items, rules=RES, failures=[r["rule"] for r in FAIL], nav=NAV, sizes=SIZES), open(f"{OUT}/e1_v2_placement_validation.json", "w"), indent=1)
