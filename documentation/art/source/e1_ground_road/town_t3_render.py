"""Stitches the E1 ground windows and draws the T3 proposal (massing, greenery, water, props, markers) at 48 px per tile; writes the whole-town composite and the reference-beside-layout comparison. Zero credits, offline PNGs."""
import sys, os, math; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import town_t3 as T3, ref_translation as R, placement_lib as P, town_t2 as T, compose_e1 as C
OUT = os.path.abspath("../../overworld/masterplan_v3"); GD = "/tmp/claude-0/s/831887272466/scratchpad/ref/ground"
S = 48; X0, Y0, NX, NY = 17, 37, 56, 32
F = ImageFont.truetype("DejaVuSans.ttf", 13); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
rows = T3.rows
def px(x, y): return ((x-X0)*S, (y-Y0)*S)
def stitch():
    cv = Image.new("RGB", (NX*S, NY*S))
    for wy in range(37, 69, 8):
        for wx in range(17, 73, 14): cv.paste(Image.open(f"{GD}/g_{wx}_{wy}.png"), ((wx-X0)*S, (wy-Y0)*S))
    return cv.convert("RGBA")
COL = {"R01": (150, 150, 178), "R05": (105, 100, 108), "R09": (170, 150, 125), "R10": (170, 150, 125)}
def draw(cv):
    d = ImageDraw.Draw(cv, "RGBA")
    for y in range(Y0, Y0+NY):
        for x in range(X0, X0+NX):
            c = rows[y][x]; q = [*px(x, y), *px(x+1, y+1)]
            if c == "~": d.rectangle(q, fill=(52, 128, 205, 255))
            elif c == "B": d.rectangle(q, fill=(150, 105, 62, 255), outline=(110, 75, 40, 255))
            elif c == "T" and (x, y) not in T3.LAB:
                d.ellipse([q[0]-5, q[1]-9, q[2]+5, q[3]+3], fill=(34, 86, 48, 235), outline=(24, 60, 34, 255))
    mx, my, md = 45.6, 53.2, 5.0; mm = C.MED.resize((round(md*S), round(md*S*C.MED.height/C.MED.width)), Image.LANCZOS); cv.alpha_composite(mm, (int(px(mx, my)[0]-mm.width/2), int(px(mx, my)[1]-mm.height/2)))
    for i in ("R14", "R15", "R16", "R17", "R11", "R12", "R13", "R18", "R19", "R20", "R09", "R10", "R05", "R01"):
        a, b, c, e = T3.painted(i); q = [*px(a, b), *px(c, e)]; col = COL.get(i, (190, 160, 130))
        d.rectangle(q, fill=col+(235,), outline=(250, 250, 250, 255), width=2); d.rectangle([q[0], q[1], q[2], q[1]+min(0.2*(q[3]-q[1]), 1.1*S)], fill=(105, 100, 118, 240))
        nm = R.ROWS_OUT[[r["id"] for r in R.ROWS_OUT].index(i)]["name"]; d.text((q[0]+4, q[1]+4), f"{i} {nm[:26]}", fill=(255, 255, 255, 255), font=F)
    # arch
    a, b, c, e = T3.painted("R03"); q = [*px(a, b), *px(c, min(e, 69))]; d.rectangle([q[0], q[1], q[0]+0.9*S, q[3]], fill=(180, 170, 150, 255)); d.rectangle([q[2]-0.9*S, q[1], q[2], q[3]], fill=(180, 170, 150, 255)); d.rectangle([q[0], q[1], q[2], q[1]+0.9*S], fill=(205, 195, 170, 255)); d.text((q[0]+4, q[1]+4), "R03 South entrance arch", fill=(60, 50, 40, 255), font=F)
    # monument
    q = px(24.0, 40.5); d.ellipse([q[0]-1.8*S, q[1]-1.2*S, q[0]+1.8*S, q[1]+1.2*S], outline=(120, 200, 230, 255), width=3, fill=(180, 230, 245, 120)); d.polygon([(q[0], q[1]-1.8*S), (q[0]-0.35*S, q[1]), (q[0], q[1]+0.2*S), (q[0]+0.35*S, q[1])], fill=(120, 210, 240, 255), outline=(255, 255, 255, 255)); d.text((q[0]-60, q[1]+1.3*S), "R04 Crystal monument", fill=(255, 255, 255, 255), font=F)
    for i in ("R21", "R22", "R23", "R24", "R25", "R26"):
        a, b, c, e = T3.painted(i); nm = "lamp"; w_, h_ = P.visual_size(nm, T.ASP[nm]); sp = T.SPR[nm].resize((max(1, round(w_*S)), max(1, round(h_*S))), Image.LANCZOS); cx, bb = px((a+c)/2, e)
        cv.alpha_composite(sp, (int(cx-(0.5+P.ANCHOR.get(nm, 0.0))*sp.width), int(bb-sp.height)))
    a, b, c, e = T3.painted("R27"); w_, h_ = P.visual_size("bench", T.ASP["bench"]); sp = T.SPR["bench"].resize((round(w_*S), round(h_*S)), Image.LANCZOS); cx, bb = px((a+c)/2, e); cv.alpha_composite(sp, (int(cx-(0.5+P.ANCHOR.get("bench", 0.0))*sp.width), int(bb-sp.height)))
    for n, ppx, ppy in R.NPCS:
        x, y = R.to_tile(ppx, ppy); q = px(x, y)
        if 0 <= q[0] <= NX*S and 0 <= q[1] <= NY*S: d.ellipse([q[0]-9, q[1]-9, q[0]+9, q[1]+9], outline=(255, 235, 60, 255), width=3)
    # DES fixed anchors
    for (x, y, lab) in [(48, 51, "spawn"), (46, 50, "TC door"), (28, 51, "Scout")]:
        q = px(x+0.5, y+0.5); d.ellipse([q[0]-7, q[1]-7, q[0]+7, q[1]+7], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255)); d.text((q[0]+9, q[1]-8), lab, fill=(255, 255, 255, 255), font=F)
    return cv
def main():
    cv = draw(stitch()); w, h = cv.size
    G = Image.new("RGB", (w, h+36), (0, 0, 0)); G.paste(cv.convert("RGB"), (0, 36)); ImageDraw.Draw(G).text((10, 8), "HIRAYA TOWN T3 PROPOSAL, whole town x17-72, y37-68 at 48 px per tile | E1 ground + PLACEHOLDER massing, greenery belt, unapproved props | offline PNG, not Godot, not final art", fill=(255, 255, 255), font=FB)
    G.save(OUT+"/t3_whole_town_composite.png")
    k = R.S/S; sm = cv.convert("RGB").resize((round(w*k), round(h*k)), Image.LANCZOS)
    ref = Image.open("/tmp/claude-0/s/831887272466/scratchpad/ref/ref.png").convert("RGB")
    off = (round((X0-R.to_tile(0, 0)[0])*R.S), round((Y0-R.to_tile(0, 0)[1])*R.S)); lay = Image.new("RGB", ref.size, (0, 0, 0)); lay.paste(sm, off)
    cmp_ = Image.new("RGB", (ref.width*2+12, ref.height+40), (0, 0, 0)); cmp_.paste(ref, (0, 40)); cmp_.paste(lay, (ref.width+12, 40)); dd = ImageDraw.Draw(cmp_)
    dd.text((10, 10), "LEFT: director's reference blueprint (style NOT used)", fill=(255, 255, 255), font=FB); dd.text((ref.width+22, 10), "RIGHT: translated HIRAYA layout on the same tile grid (placeholder massing; E1 ground; final rendering will be Beast-matched painted art)", fill=(255, 255, 255), font=FB)
    cmp_.save(OUT+"/t3_reference_beside_layout.png"); print("saved", G.size, cmp_.size)
if __name__ == "__main__": main()
