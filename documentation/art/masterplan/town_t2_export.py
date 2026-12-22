"""Exports the T2 masterplan: validation json, per-tile csv + ascii mask, footprint sheet, asset inventory/cost model, top-down plan png. Zero credits."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import town_t2 as T, placement_lib as P
from PIL import Image, ImageDraw, ImageFont
from collections import deque
OUT = HERE+"/v2"; IMG = HERE+"/../overworld/masterplan_v2"; os.makedirs(OUT, exist_ok=True); os.makedirs(IMG, exist_ok=True)
LEG = {".": "walkable open ground (grass)", "p": "walkable paved (plaza, forecourt, promenade)", "=": "walkable road (DES, existing)", "l": "walkable lane (NEW secondary route, 2 wide, PROPOSED)", "E": "walkable door/interaction tile (directly in front of a door)", "S": "walkable spawn (48,51)",
       "B": "BLOCKED building ground footprint", "h": "BLOCKED rear garden (hedge, planting) under the painted facade", "T": "BLOCKED tree trunk (1 tile)", "L": "BLOCKED lamp (1 tile)", "b": "BLOCKED bench (2x1 tiles)", "P": "BLOCKED planter (1 tile)", "s": "BLOCKED shrub (1 tile)", "N": "BLOCKED notice board (1 tile)", "G": "BLOCKED signpost placeholder (1 tile)", "n": "BLOCKED ambient NPC placeholder (stands still, no function)", "C": "BLOCKED Tamer Center (DES)", "#": "BLOCKED cliff/wall (DES)"}
ID = {"B": "building", "h": "rear garden", "T": "tree", "L": "lamp", "b": "bench", "P": "planter", "s": "shrub", "N": "board", "G": "signpost", "n": "npc", "C": "Tamer Center", "#": "wall"}
rows = []
for y in range(T.EY0, T.EY1):
    for x in range(T.EX0, T.EX1):
        c = T.letter(x, y); rows.append(dict(x=x, y=y, code=c, walkable=int(c in ".pElS=l"), meaning=LEG.get(c, c), sort_y=(y+1)))
with open(OUT+"/town_t2_tiles.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
hdr = "# per-tile walkability mask, envelope x40-59 (columns) y33-63 (rows), PROPOSED, ART. Legend:\n"+"\n".join(f"#   {k}  {v}" for k, v in LEG.items())+"\n# x: "+"".join(str(x % 10) for x in range(T.EX0, T.EX1))+"\n"
open(OUT+"/town_t2_mask.txt", "w").write(hdr+"\n".join(f"{T.EY0+i:02d} {r}" for i, r in enumerate(T.MASK))+"\n")
nwalk = sum(r["walkable"] for r in rows); nblk = len(rows)-nwalk
# ---------------- footprint sheet ----------------
def px(v): return round(v*64)
sheet = []
for b in T.B:
    fp = b["fp"]; cx = (fp[0]+fp[2])/2; vr = T.vrs(b); vx0 = min(r[0] for r in vr); vx1 = max(r[2] for r in vr); vy0 = min(r[1] for r in vr)
    sheet.append(dict(id=b["id"], name=b["name"], placeholder_name="PH_"+b["name"].replace(" ", "_"), function_class=b["cls"], importance=b["imp"],
        painted_tiles=f'{vx1-vx0:g} x {fp[3]-vy0:g}', painted_px_at_64=f'{px(vx1-vx0)} x {px(fp[3]-vy0)}', painted_px_authored_128=f'{round((vx1-vx0)*128)} x {round((fp[3]-vy0)*128)}',
        ground_footprint_tiles=f'x{fp[0]}-{fp[2]-1}, y{fp[1]}-{fp[3]-1} ({fp[2]-fp[0]}x{fp[3]-fp[1]} = {(fp[2]-fp[0])*(fp[3]-fp[1])} blocked tiles)',
        rear_garden_blocked_tiles=f'x{b["rear"][0]}-{b["rear"][2]-1}, y{b["rear"][1]}-{b["rear"][3]-1} ({(b["rear"][2]-b["rear"][0])*(b["rear"][3]-b["rear"][1])} tiles)',
        visual_overhang=("west 2 (eaves, roof level), no east overhang above y47 (taper over the spine x47-49)" if b["id"] == "B01" else f'north {min(1.0, (b["rear"][1]-vy0)):g} (parapet over the first tile behind the rear garden); none sideways'),
        entrance_door_tile=f'({b["door"][0]},{b["door"][1]})', facing="south (camera)", interaction_tile=f'({b["door"][0]},{b["door"][1]})  walkable, clear; next tile south ({b["door"][0]},{b["door"][1]+1}) walkable',
        sorting_origin_tiles=f'({cx:g}, {fp[3]}) = bottom edge of the footprint, centre', sorting_origin_px=f'({px(cx)}, {px(fp[3])})', elevation="none (flat; no stairs)", asset=b["art"], note=b.get("note", "")))
json.dump(sheet, open(OUT+"/town_t2_footprint_sheet.json", "w"), indent=1)
pr = []
for it in T.items:
    s = P.PROPS[it["prop"]]; pr.append(dict(prop=it["prop"], tile=f'({it["tx"]},{it["ty"]})', tiles_blocked=len(T.prop_tiles(it["prop"], it["tx"], it["ty"])), anchor_tiles=f'({it["x"]},{it["y"]})', sorting_origin_px=f'({round(it["x"]*64)}, {round(it["y"]*64)})', cls=s["cls"], tag=it["tag"], visual_tiles="%.1f x %.1f" % P.visual_size(it["prop"], T.ASP[it["prop"]]), min_gap=s["gap"]))
npcs = [dict(kind="ambient NPC placeholder (unapproved, no function)", label=n, tile=f"({x},{y})", sorting_origin_px=f"({round((x+0.5)*64)}, {round((y+1)*64)})") for n, x, y in T.NPC]
sgn = [dict(kind="signpost placeholder (unapproved text)", tile=f"({tx},{ty})", sorting_origin_px=f"({round((tx+0.5)*64)}, {round((ty+0.92)*64)})") for _, tx, ty in T.SIGNS]
# ---------------- asset inventory and cost model ----------------
def ceil(v): return int(math.ceil(v))
PH = [
 ("E2a Tamer Center hero", "Tamer Center stepped hero facade 3 candidates + 1 corrective", 4), ("E2b Homes", "home sheets (2 designs x colour variants)", 2), ("E2c Shops", "market hall, workshop, cafe (2 sheets, awnings, shutters)", 2), ("E2d Small structures", "tea kiosk, greenhouse (1 sheet)", 1),
 ("E3a Trees", "hero tree + tree sheet incl. blossom variant", 2), ("E3b Shrubs and flowers", "shrubs, flower planters, hedge", 1), ("E3c Street furniture", "lamp, bench, planter, notice board, signpost, wall lanterns (2 sheets, Beast-matched redo of the unapproved P1 sprites)", 2),
 ("E3d Set dressing", "cafe tables/umbrellas, crates, barrels, bike rack, stall goods (1 sheet)", 1), ("E3e Garden walls and hedges", "rear-garden modules and fence pieces (1 sheet)", 1)]
phases = []
for n, c, base in PH:
    exp = ceil(base*1.3); cont = max(1, ceil(exp*0.2)); phases.append(dict(phase=n, content=c, jobs_base=base, jobs_expected=exp, contingency=cont, cap=exp+cont))
tot = dict(base=sum(p["jobs_base"] for p in phases), expected=sum(p["jobs_expected"] for p in phases), cap=sum(p["cap"] for p in phases))
def tex_mb(w_t, h_t): return w_t*128*h_t*128*4/1048576
tex = {b["id"]: round(tex_mb(max(r[2] for r in T.vrs(b))-min(r[0] for r in T.vrs(b)), b["fp"][3]-min(r[1] for r in T.vrs(b))), 2) for b in T.B}
buildings_mb = round(sum(tex.values()), 1)
props_n = {}
for it in T.items: props_n[it["prop"]] = props_n.get(it["prop"], 0)+1
inv = dict(ground_zero_credit=["grass A/B, forest floor, earth path, paver (E1, produced)", "road/lane/plaza autotile 47 cases (E1, produced)", "decals (E1 produced) scattered by rules with the exclusion mask", "plaza medallion (E1 produced)", "lane and promenade use the same paver module (zero credit)"],
    buildings=[dict(id=b["id"], name=b["name"], painted_tiles=s["painted_tiles"], tex_mb_rgba_at_128=tex[b["id"]], art=b["art"]) for b, s in zip(T.B, sheet)],
    props_placed=props_n, phases=phases, totals=tot, building_texture_rgba_mb=buildings_mb)
json.dump(dict(envelope=[T.EX0, T.EY0, T.EX1-1, T.EY1-1], buildings=sheet, props=pr, npc_placeholders=npcs, signposts=sgn, lanes=T.LANES, plaza=T.PLAZA, promenade=T.PROM, inventory=inv, placement_rules=T.RES, tile_rules=T.TR, nav=[dict(route=n, steps=d) for n, d in T.NAV], blocked_tiles=nblk, walkable_tiles=nwalk), open(OUT+"/town_t2_masterplan.json", "w"), indent=1)

# ---------------- per-asset size and load model (ESTIMATES) ----------------
import glob
RATIO = (0.25, 0.35, 0.45)   # PNG bytes / raw RGBA bytes: measured mean 0.35, range 0.24-0.45 on the 7 graded sprites; buildings unknown
FIRST = {"B01", "B05", "B06", "B07"}   # visible from the spawn camera (x39.5-56.5, y46.5-55.5) or one screen away
assets = []
for b, s_ in zip(T.B, sheet):
    wt = max(r[2] for r in T.vrs(b))-min(r[0] for r in T.vrs(b)); ht = b["fp"][3]-min(r[1] for r in T.vrs(b)); raw = wt*128*ht*128*4/1048576
    assets.append(dict(id=b["id"], name=b["name"], px_128=f"{round(wt*128)} x {round(ht*128)}", px_64=f"{round(wt*64)} x {round(ht*64)}", raw_rgba_mb_128=round(raw, 2), raw_rgba_mb_64=round(raw/4, 2), png_mb_128=[round(raw*r, 2) for r in RATIO], load="first load (hub)" if b["id"] in FIRST else "stream after the world appears"))
cutd = HERE+"/../source/e1_ground_road/cut"
def kb(pat): return sum(os.path.getsize(f) for f in glob.glob(pat))/1048576
ground = dict(tiles_png_mb=round(kb(cutd+"/tile_*_final.png"), 2), decals_png_mb=round(kb(cutd+"/decals/*.png"), 2), road_atlases_png_mb=round(kb(cutd+"/road/*.png"), 2), medallion_png_mb=round(os.path.getsize(glob.glob(HERE+"/../source/e1_ground_road/raw_E1_MEDALLION_*.png")[0])/1048576, 2))
propf = {n: round(os.path.getsize(f"{HERE}/../source/direction_test_beast_match/cut/dt_{n}_graded.png")/1048576, 2) for n in ("tree", "shrub", "lamp", "bench", "planter", "board", "sign")}
first_b = sum(a["png_mb_128"][1] for a in assets if a["load"].startswith("first")); stream_b = sum(a["png_mb_128"][1] for a in assets if a["load"].startswith("stream"))
sizes = dict(assumption="PNG size = raw RGBA x 0.35 (range 0.25-0.45); Godot web export recompresses, ENG measures", assets=assets, ground_e1_on_disk=ground, prop_sprites_current_mb=propf,
    first_load_buildings_png_mb_est=round(first_b, 2), stream_buildings_png_mb_est=round(stream_b, 2), first_load_buildings_png_mb_at_64=round(first_b/4, 2), des_browser_headroom_mb="about 6 compressed (24 of 30 MB used, D-DES-073)")
json.dump(sizes, open(OUT+"/town_t2_asset_sizes.json", "w"), indent=1)
print("sizes", json.dumps({k: v for k, v in sizes.items() if k != "assets"}))
# ---------------- plan render ----------------
S = 34; X0, Y0, X1, Y1 = 36, 30, 64, 64; PW, PH_ = (X1-X0)*S, (Y1-Y0)*S
im = Image.new("RGB", (PW+360, PH_+60), (22, 24, 28)); d = ImageDraw.Draw(im)
try: F = ImageFont.truetype("DejaVuSans.ttf", 11); FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 12); FT = ImageFont.truetype("DejaVuSans-Bold.ttf", 16)
except Exception: F = FB = FT = ImageFont.load_default()
COL = {".": (92, 142, 74), "p": (222, 198, 158), "=": (196, 170, 128), "l": (206, 184, 140), "E": (255, 170, 40), "S": (255, 255, 255), "B": (120, 90, 90), "h": (60, 110, 70), "T": (40, 90, 40), "L": (255, 225, 90), "b": (150, 100, 60), "P": (230, 120, 160), "s": (70, 160, 80), "N": (200, 160, 100), "G": (210, 175, 110), "n": (255, 235, 60), "C": (140, 140, 170), "#": (50, 52, 58)}
for y in range(Y0, Y1):
    for x in range(X0, X1):
        inenv = T.EX0 <= x < T.EX1 and T.EY0 <= y < T.EY1
        if inenv: c = T.letter(x, y)
        else:
            dc = T.DES(x, y) if 0 <= x < 96 and 0 <= y < 64 else "#"; c = {"f": ".", "T": "T", "r": ".", "c": ".", "=": "=", "C": "C", "#": "#", "~": "#", ".": ".", "G": "#"}.get(dc, ".")
        col = COL.get(c, (92, 142, 74)); col = tuple(int(v*(1.0 if inenv else 0.5)) for v in col)
        d.rectangle([(x-X0)*S, (y-Y0)*S+30, (x-X0+1)*S-1, (y-Y0+1)*S+29], fill=col)
        if inenv and c in "TLbPsNGn": d.text(((x-X0)*S+S//2-3, (y-Y0)*S+30+S//2-6), c, fill=(0, 0, 0), font=F)
def tx(x): return (x-X0)*S
def ty(y): return (y-Y0)*S+30
d.rectangle([tx(T.EX0), ty(T.EY0), tx(T.EX1), ty(T.EY1)], outline=(255, 90, 90), width=3)
for b in T.B:
    for r in T.vrs(b): d.rectangle([tx(r[0]), ty(r[1]), tx(r[2]), ty(r[3])], outline=(255, 255, 255), width=2)
    fp = b["fp"]; cx = (fp[0]+fp[2])/2; d.ellipse([tx(cx)-5, ty(fp[3])-5, tx(cx)+5, ty(fp[3])+5], fill=(0, 0, 0), outline=(255, 255, 255))
    d.text((tx(fp[0])+3, ty(b["rear"][1])+2), b["id"]+" "+b["name"], fill=(255, 255, 255), font=FB)
d.ellipse([tx(48.5-1.4), ty(53.0-1.4), tx(48.5+1.4), ty(53.0+1.4)], outline=(230, 190, 80), width=3); d.text((tx(47.4), ty(52.8)), "MEDALLION", fill=(255, 255, 255), font=F)
d.text((tx(47.0), ty(59.2)), "HERO TREE", fill=(255, 255, 255), font=F)
def path(a, b):
    s = {a: None}; q = deque([a])
    while q:
        c = q.popleft()
        if c == b: break
        for n in T.nb(c):
            if n not in s and T.inenv(n) and T.walkable(*n): s[n] = c; q.append(n)
    p = []; c = b
    while c is not None and c in s: p.append(c); c = s[c]
    return p[::-1]
for tgt, colr in (((46, 50), (80, 200, 255)), ((48, 33), (255, 120, 255)), ((59, 48), (120, 255, 120))):
    p = path(T.SPAWN, tgt); d.line([(tx(a+0.5), ty(b+0.5)) for a, b in p], fill=colr, width=4)
d.text((8, 6), "HIRAYA TOWN T2 MASTERPLAN v2 (ART PROPOSAL, planning drawing): real DES coordinates, envelope x40-59 y33-63 (red). 1 tile = 64 px.", fill=(255, 255, 255), font=FT)
lx = PW+14; yy = 34
for k, v in LEG.items():
    d.rectangle([lx, yy, lx+14, yy+12], fill=COL.get(k, (90, 140, 70)), outline=(0, 0, 0)); d.text((lx+20, yy-1), f"{k}  {v[:46]}", fill=(230, 230, 230), font=F); yy += 18
yy += 10
for t in ["White outline = painted building area (incl. eaves)", "Black dot = sorting origin (footprint bottom centre)", "Cyan line = spawn to Tamer Center entrance (3 steps)", "Magenta = spawn to Cave Gate approach (spine, unchanged)", "Green = spawn to east road / bridge (unchanged)", "Dimmed area = DES map outside the envelope (unchanged)", "", f"Envelope tiles: {len(rows)}; walkable {nwalk}; blocked {nblk}", f"Buildings {len(T.B)} (1 service + {len(T.B)-1} decorative)", f"Props {len(T.items)}; ambient NPC slots {len(T.NPC)}; signposts {len(T.SIGNS)}", f"Placement rules: {sum(r['ok'] for r in T.RES)}/{len(T.RES)} pass", f"Tile rules: {sum(r['ok'] for r in T.TR)}/{len(T.TR)} pass", f"Navigation: {sum(d_ is not None for _, d_ in T.NAV)}/{len(T.NAV)} destinations reachable"]:
    d.text((lx, yy), t, fill=(230, 230, 230), font=F); yy += 17
im.save(IMG+"/town_t2_masterplan_topdown.png"); print("exported", im.size, "tiles", len(rows), "walk", nwalk, "blocked", nblk); print(json.dumps(tot), buildings_mb, "MB building textures RGBA"); print(tex)
