#!/usr/bin/env python3
"""DES layout verifier (D-DES-073). Read-only: reads a tile map (ASCII, legend in its header) plus the region, NPC and POI data, and reports
reachability, mandatory path lengths, zone compatibility and a collision-rectangle cover. Writes nothing to data/.
Usage: python3 -B -I verify_layout.py <tilemap.txt> [<repo_root>] [--draft-out <file.json>]   (stdlib only)"""
import json, sys
from collections import deque
args=[a for a in sys.argv[1:]]
draft=None
if "--draft-out" in args:
    i=args.index("--draft-out"); draft=args[i+1]; del args[i:i+2]
tm=args[0]; root=args[1] if len(args)>1 else "."
rows=[l.rstrip("\n") for l in open(tm) if not l.startswith("#  ") and not l.startswith("# ")]
rows=[r for r in rows if len(r)==96]
H=len(rows); W=96
assert H==64, f"expected 64 rows, got {H}"
reg=json.load(open(f"{root}/data/regions/region_ph_01.json"))
spawn=tuple(reg["spawn"]); gate=reg["gates"][0]["rect"]
BLOCK=set("#T~C")          # rock, tree/boulder cluster, water, Tamer Center footprint (gate G handled separately)
def inr(r,x,y): return r[0]<=x<r[0]+r[2] and r[1]<=y<r[1]+r[3]
def blocked(x,y,gate_open): 
    c=rows[y][x]
    if c in BLOCK: return True
    if c=="G" and not gate_open: return True
    return False
def bfs(src,gate_open):
    d={src:0}; q=deque([src])
    while q:
        x,y=q.popleft()
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny=x+dx,y+dy
            if 0<=nx<W and 0<=ny<H and (nx,ny) not in d and not blocked(nx,ny,gate_open): d[(nx,ny)]=d[(x,y)]+1; q.append((nx,ny))
    return d
open_=bfs(spawn,True); closed=bfs(spawn,False)
res=[]; fail=0
def chk(name,ok,detail=""):
    global fail
    res.append(("PASS" if ok else "FAIL",name,detail)); fail+= (not ok)
chk("spawn walkable",not blocked(*spawn,True),str(spawn))
anch={}
import glob
for f in sorted(glob.glob(f"{root}/data/npcs/*.json")):
    n=json.load(open(f)); p=n.get("pos") or n.get("position"); anch[n["id"]]=tuple(p[:2]) if p else None
for f in sorted(glob.glob(f"{root}/data/pois/*.json")):
    n=json.load(open(f)); p=n.get("pos") or n.get("position"); anch[n["id"]]=tuple(p[:2]) if p else None
for k,p in anch.items():
    if p is None: chk(f"{k} has a position",False); continue
    chk(f"{k} {p} reachable (gate open)",p in open_,f"{open_.get(p)} steps" if p in open_ else "")
chk("Glimmer Hollow unreachable with gate closed",anch.get("poi_ph_02") not in closed)
# mandatory paths (gate open): entrance of the Tamer Center, gate approach, west road to the Scout, bridge ends
tc=(46,50); gate_app=(47,gate[1]+gate[3]); br_w=(65,45); br_e=(73,45); scout=anch.get("npc_ph_01")
paths={"spawn -> Tamer Center entrance (46,50)":tc,"spawn -> Cave Gate approach (47,25)":gate_app,"spawn -> Scout":scout,"spawn -> bridge west end (65,45)":br_w,"spawn -> bridge east end (73,45)":br_e}
for k,p in paths.items(): chk(k,p in open_,f"{open_.get(p)} steps")
chk("spawn is in the no-encounter hub rectangle x40-55 y46-58",40<=spawn[0]<=55 and 46<=spawn[1]<=58)
# zone compatibility
zones={z["habitat"]:z["rects"] for z in reg["habitat_zones"]}
def zone(x,y):
    for h,rs in zones.items():
        if any(inr(r,x,y) for r in rs): return h
    return None
roadz=sum(1 for y in range(H) for x in range(W) if rows[y][x]=="=" and zone(x,y))
bridge_in=sum(1 for y in range(44,47) for x in range(66,73) if zone(x,y))
chk("no bridge tile in a habitat zone",bridge_in==0,f"{bridge_in}")
town=[(x,y) for y in range(33,64) for x in range(40,60)]
chk("T2 envelope x40-59 y33-63 contains no habitat tile",all(zone(x,y) is None for x,y in town))
chk("hub rectangle contains no habitat tile",all(zone(x,y) is None for y in range(46,59) for x in range(40,56)))
print(f"road tiles inside habitat zones (still roll encounters): {roadz}")
walk=lambda x,y: not blocked(x,y,True)
forest=[(x,y) for y in range(24,64) for x in range(10,40)]
chk("forest walkable >= 70%",sum(walk(x,y) for x,y in forest)/len(forest)>=0.70,f"{100*sum(walk(x,y) for x,y in forest)/len(forest):.1f}%")
rv=[(x,y) for y in range(24,60) for x in range(60,88)]
chk("river rectangle walkable >= 60%",sum(walk(x,y) for x,y in rv)/len(rv)>=0.60,f"{100*sum(walk(x,y) for x,y in rv)/len(rv):.1f}%")
unreach=[(x,y) for y in range(H) for x in range(W) if rows[y][x] in "frc=.sapWEHiBeS" and (x,y) not in open_]
chk("every walkable tile reachable from spawn (gate open)",not unreach,f"{len(unreach)} unreachable")
# collision cover: greedy rows-then-merge rectangle cover of blocked tiles (gate tiles excluded: they are gates)
cells={(x,y) for y in range(H) for x in range(W) if rows[y][x] in BLOCK}
runs=[]
for y in range(H):
    x=0
    while x<W:
        if (x,y) in cells:
            s=x
            while x<W and (x,y) in cells: x+=1
            runs.append([s,y,x-s,1])
        else: x+=1
merged=[]; active={}
for r in runs:
    key=(r[0],r[2]); 
    if key in active and active[key][1]+active[key][3]==r[1]: active[key][3]+=1
    else:
        rr=list(r); merged.append(rr); active[key]=rr
cover=set()
for x,y,w,h in merged:
    for yy in range(y,y+h):
        for xx in range(x,x+w): cover.add((xx,yy))
chk("collision rectangle cover equals the blocked tiles exactly",cover==cells,f"{len(merged)} rects, {len(cells)} tiles")
bad=[a for a in list(anch.values())+[spawn,tc] if a and a in cells]
chk("no anchor, spawn or entrance inside a collision rectangle",not bad,str(bad))
for st,n,d in res: print(f"{st}  {n}  {d}")
print(f"RESULT: {'ALL PASS' if not fail else str(fail)+' FAIL'}; blocked-tile cover {len(merged)} rectangles")
if draft:
    json.dump({"comment":"DRAFT collision cover (NOT APPLIED, NOT IN data/). Exact rectangle cover of tiles '#','T','~','C' of the tile map; the gate and the two cave walls already in region data are covered by '#' too. Needs director approval before DES writes it into data/regions.","size":[W,H],"blocked_cover":merged},open(draft,"w"),separators=(",",":"))
sys.exit(1 if fail else 0)
