"""17x9 gameplay-scale views of the BLUEPRINT TRANSLATION (reference objects at approved scale on the real DES coordinates, nothing moved to fit). E1 ground/road art, flat massing boxes coloured by status, unapproved prop sprites. Zero credits. Offline PNG, not Godot."""
import sys, os, math; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import town_t2_windows as WN, town_t2 as T, placement_lib as P, compose_e1 as C, ref_translation as R
OUT = os.path.abspath("../../overworld/masterplan_v3"); os.makedirs(OUT, exist_ok=True)
Tl = 128; WN.GW = 17; WN.GH = 9; GW, GH = 17, 9
FS = ImageFont.truetype("DejaVuSans.ttf", 17); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
ST = {"FITS": (60, 200, 90), "FREE_OUTSIDE_T2": (120, 200, 200), "HABITAT": (255, 170, 30), "HARD": (235, 50, 50), "OUTSIDE": (200, 40, 200), "ANCHOR": (235, 50, 50), "ZONE": (90, 150, 255)}
PX = [(330, 400, 1130, 830), (50, 520, 480, 745), (1130, 510, 1340, 565)]     # paved areas read off the reference (px)
BUILD = [r for r in R.ROWS_OUT if r["group"] in ("building", "landmark") and r["id"] != "R02"]
def inpaved(x, y):
    p = R.to_px(x+0.5, y+0.5); return any(a <= p[0] <= c and b <= p[1] <= e for a, b, c, e in PX)
def infoot(x, y): return any(r["foot_est"][0] <= x+0.5 <= r["foot_est"][2] and r["foot_est"][1] <= y+0.5 <= r["foot_est"][3] for r in BUILD if r["id"] != "R01") or (44 <= x < 48 and 47 <= y < 50)
def paved(x, y):
    if not (0 <= x < 96 and 0 <= y < 64): return False
    if infoot(x, y) or R.des(x, y) in "CT#~B": return False
    return R.des(x, y) in "=i" or inpaved(x, y)
WN.paved = paved
T.BLK = {(x, y): "B" for r in BUILD for y in range(math.floor(r["foot_est"][1]), math.ceil(r["foot_est"][3])) for x in range(math.floor(r["foot_est"][0]), math.ceil(r["foot_est"][2]))}
def view(wx0, wy0, name, title):
    full = WN.ground(wx0, wy0); d = ImageDraw.Draw(full, "RGBA")
    for y in range(wy0-1, wy0+GH+1):
        for x in range(wx0-1, wx0+GW+1):
            c = R.des(x, y) if (0 <= x < 96 and 0 <= y < 64) else " "; q = [(x-wx0)*Tl, (y-wy0)*Tl, (x-wx0+1)*Tl, (y-wy0+1)*Tl]
            if c == "~": d.rectangle(q, fill=(55, 130, 205, 255))
            elif c == "B": d.rectangle(q, fill=(150, 105, 60, 255))
            elif c == "#": d.rectangle(q, fill=(70, 70, 78, 255))
            elif c == " ": d.rectangle(q, fill=(0, 0, 0, 255))
            elif c == "r": d.rectangle(q, fill=(160, 195, 90, 70))
            elif c == "T": d.ellipse([q[0]+6, q[1]+6, q[2]-6, q[3]-6], fill=(30, 80, 45, 235), outline=(20, 55, 30, 255), width=3)
    for (a, b, c, e, col, w) in [(R.EX0, R.EY0, R.EX1, R.EY1, (255, 255, 255, 255), 5), (R.HUB[0], R.HUB[1], R.HUB[2], R.HUB[3], (255, 255, 0, 255), 3)]:
        d.rectangle([(a-wx0)*Tl, (b-wy0)*Tl, (c-wx0)*Tl, (e-wy0)*Tl], outline=col, width=w)
    mx, my = 45.6, 53.2; mm = C.MED.resize((4*Tl, round(4*Tl*C.MED.height/C.MED.width)), Image.LANCZOS); full.alpha_composite(mm, (int((mx-wx0)*Tl-mm.width/2), int((my-wy0)*Tl-mm.height/2)))
    dl = [(r["painted_tiles"][3] if r["group"] != "prop" else r["painted_tiles"][3], r["painted_tiles"][0], r) for r in R.ROWS_OUT if r["group"] in ("building", "landmark", "prop") and r["id"] != "R02"]
    for _, _, r in sorted(dl, key=lambda t: (t[0], t[1])):
        a, b, c, e = r["painted_tiles"]; col = ST[r["status"]]
        if c < wx0-3 or a > wx0+GW+3 or e < wy0-3 or b > wy0+GH+3: continue
        if r["group"] == "prop":
            nm = "lamp" if "Lamp" in r["name"] else "bench"; w_, h_ = P.visual_size(nm, T.ASP[nm]); sp = T.SPR[nm].resize((max(1, round(w_*Tl)), max(1, round(h_*Tl))), Image.LANCZOS); fx = P.ANCHOR.get(nm, 0.0); cx, bb = ((a+c)/2-wx0)*Tl, (e-wy0)*Tl
            full.alpha_composite(sp, (int(cx-(0.5+fx)*sp.width), int(bb-sp.height))); d.rectangle([cx-30, bb-8, cx+30, bb+2], outline=col+(255,), width=4); d.text((cx+34, bb-26), r["id"], fill=col+(255,), font=FS); continue
        q = [(a-wx0)*Tl, (b-wy0)*Tl, (c-wx0)*Tl, (e-wy0)*Tl]
        fill = {"R01": (150, 150, 178), "R03": (170, 150, 130), "R04": (120, 200, 230), "R05": (110, 105, 110)}.get(r["id"], (190, 160, 130)); d.rectangle(q, fill=fill+(225,), outline=col+(255,), width=6); d.rectangle([q[0], q[1], q[2], q[1]+min(0.22*(q[3]-q[1]), 1.1*Tl)], fill=(105, 100, 118, 230))
        d.text((q[0]+8, q[1]+8), f'{r["id"]} {r["name"][:30]}', fill=(255, 255, 255, 255), font=FS); d.text((q[0]+8, q[1]+30), f'{r["status"]}  {r["painted_size"][0]}x{r["painted_size"][1]} tiles  PLACEHOLDER MASSING', fill=col+(255,), font=FS)
        if r["id"] == "R01":
            d.rectangle([(44-wx0)*Tl, (47-wy0)*Tl, (48-wx0)*Tl, (50-wy0)*Tl], outline=(255, 255, 255, 255), width=4); d.text(((44-wx0)*Tl+6, (47-wy0)*Tl+6), "DES fixed footprint 4x3", fill=(255, 255, 255, 255), font=FS)
            dx = (46.5-wx0)*Tl; yb = (50-wy0)*Tl; d.rectangle([dx-0.55*Tl, yb-2.1*Tl, dx+0.55*Tl, yb], fill=(62, 42, 32, 255), outline=(255, 255, 255, 255), width=2)
    for n, px, py in R.NPCS:
        x, y = R.to_tile(px, py); q = ((x-wx0)*Tl, (y-wy0)*Tl)
        if 0 <= q[0] <= GW*Tl and 0 <= q[1] <= GH*Tl: d.ellipse([q[0]-14, q[1]-14, q[0]+14, q[1]+14], outline=(255, 235, 60, 255), width=3); d.text((q[0]+18, q[1]-9), "NPC placeholder: "+n, fill=(255, 235, 60, 255), font=FS)
    k = 1920/(GW*Tl); full = full.convert("RGB").resize((1920, round(GH*Tl*k)), Image.LANCZOS)
    G = Image.new("RGB", (1920, 1080), (0, 0, 0)); G.paste(full, (0, 31)); ImageDraw.Draw(G).text((12, 6), title+f" | x{wx0}-{wx0+GW-1}, y{wy0}-{wy0+GH-1} | 17x9 gameplay scale | white = T2, yellow = hub | status colours as plan | PLACEHOLDER massing, offline PNG, not Godot", fill=(255, 255, 255), font=FS)
    G.save(f"{OUT}/{name}.png"); print("saved", name, flush=True)
if __name__ == "__main__":
    which = sys.argv[1:] or ["1", "2", "3", "4", "5"]
    V = {"1": (40, 46, "v1_plaza_medallion_tamer_center_door", "VIEW 1 plaza, medallion, Tamer Center door, right houses"), "2": (24, 48, "v2_left_cluster_in_forest_habitat", "VIEW 2 reference LEFT cluster at its translated position"),
         "3": (52, 43, "v3_east_road_and_river", "VIEW 3 right houses, DES east road, river and DES bridge"), "4": (40, 55, "v4_south_plaza_and_arch", "VIEW 4 south plaza, lamps and the arch (arch lies below the region edge)"),
         "5": (40, 38, "v5_north_tower_over_the_spine", "VIEW 5 north: Tamer Center tower over the N spine, north path")}
    for w in which: a, b, n, t = V[w]; view(a, b, n, t)
