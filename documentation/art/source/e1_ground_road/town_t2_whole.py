"""ONE image of the whole T2 town (x40-59, y33-63) at 64 px per tile: E1 ground/road art + placeholder building massing + props + NPC/sign placeholders. Zero credits. Offline PNG, not Godot."""
import sys, os; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import town_t2_windows as WN, town_t2 as T, placement_lib as P, compose_e1 as C
OUT = WN.OUT; Tl = 64; GWt = 20; GHt = 8
WN.GW = GWt; WN.GH = GHt
canvas = Image.new("RGBA", (GWt*Tl, 32*Tl), (0, 0, 0, 255))
for k, wy in enumerate((33, 41, 49, 57)):
    g = WN.ground(40, wy); g.putalpha(255); canvas.paste(g.resize((GWt*Tl, GHt*Tl), Image.LANCZOS), (0, k*GHt*Tl)); print("band", wy)
full = canvas.crop((0, 0, GWt*Tl, 31*Tl)); d = ImageDraw.Draw(full); wx0, wy0 = 40, 33
FS = ImageFont.truetype("DejaVuSans.ttf", 12); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 13)
mm = C.MED.resize((Tl*2, round(Tl*2*C.MED.height/C.MED.width)), Image.LANCZOS); full.alpha_composite(mm, (int((48.5-wx0)*Tl-mm.width/2), int((53.0-wy0)*Tl-mm.height/2)))
for b in T.B:
    r = b["rear"]; d.rectangle([(r[0]-wx0)*Tl, (r[1]-wy0)*Tl, (r[2]-wx0)*Tl, (r[3]-wy0)*Tl], fill=(46, 96, 52, 255), outline=(30, 70, 38, 255), width=2)
dl = [(b["fp"][3], (b["fp"][0]+b["fp"][2])/2, "b", b) for b in T.B]+[(i["y"], i["x"], "p", i) for i in T.items]+[(y+1, x+0.5, "n", (n, x, y)) for n, x, y in T.NPC]
for y_, x_, k, o in sorted(dl, key=lambda q: (q[0], q[1])):
    if k == "b":
        b = o
        for r in T.vrs(b):
            x0, y0, x1, y1 = [(r[0]-wx0)*Tl, (r[1]-wy0)*Tl, (r[2]-wx0)*Tl, (r[3]-wy0)*Tl]; d.rectangle([x0, y0, x1, y1], fill=WN.BCOL[b["imp"]]+(255,), outline=(250, 250, 250, 255), width=2); d.rectangle([x0, y0, x1, y0+min(0.22*(y1-y0), 1.2*Tl)], fill=(105, 100, 118, 255))
        dx = (b["door"][0]+0.5-wx0)*Tl; yb = (b["fp"][3]-wy0)*Tl; d.rectangle([dx-0.55*Tl, yb-2.1*Tl, dx+0.55*Tl, yb], fill=(62, 42, 32, 255), outline=(255, 255, 255, 255), width=2)
        r0 = T.vrs(b)[0]; d.text(((r0[0]-wx0)*Tl+5, (r0[1]-wy0)*Tl+25), f'{b["id"]} {b["name"]}', fill=(255, 255, 255, 255), font=FB); d.text(((r0[0]-wx0)*Tl+5, (r0[1]-wy0)*Tl+41), "PLACEHOLDER MASSING", fill=(255, 255, 255, 255), font=FS)
    elif k == "p":
        it = o; w_, h_ = P.visual_size(it["prop"], T.ASP[it["prop"]]); sp = T.SPR[it["prop"]].resize((max(1, round(w_*Tl)), max(1, round(h_*Tl))), Image.LANCZOS); fx = P.ANCHOR.get(it["prop"], 0.0)
        full.alpha_composite(sp, (int((it["x"]-wx0)*Tl-(0.5+fx)*sp.width), int((it["y"]-wy0)*Tl-sp.height)))
    else:
        n, x, y = o; q = ((x+0.5-wx0)*Tl, (y+0.5-wy0)*Tl); d.ellipse([q[0]-9, q[1]-9, q[0]+9, q[1]+9], outline=(255, 235, 60, 255), width=3); d.text((q[0]+11, q[1]-7), n, fill=(255, 235, 60, 255), font=FS)
for t, tx, ty in T.SIGNS: pass
G = Image.new("RGB", (full.width+8, full.height+34), (0, 0, 0)); G.paste(full.convert("RGB"), (4, 30)); ImageDraw.Draw(G).text((8, 7), "WHOLE T2 TOWN x40-59 y33-63, 64 px per tile | E1 ground and road art + PLACEHOLDER massing and unapproved props | offline PNG, not Godot", fill=(255, 255, 255), font=FB)
G.save(OUT+"/t2_whole_town_composite_64px.png"); G.convert("L").convert("RGB").save(OUT+"/t2_whole_town_composite_64px_grey.png"); print("saved", G.size)
