#!/usr/bin/env python3
"""DES verification of ART Town Package v2 (D-DES-075). Read-only. stdlib only.
python3 -B -I verify_town_v2.py <tilemap.txt> <manifest.json> [--cover-out file.json] [--angler X,Y] [--walker X,Y]
Writes nothing to data/."""
import json, sys
from collections import deque
args=sys.argv[1:]
def opt(n,d=None):
    if n in args: i=args.index(n); v=args[i+1]; del args[i:i+2]; return v
    return d
cover_out=opt("--cover-out"); map_out=opt("--map-out"); adapt=("--adapt" in args) and not args.remove("--adapt"); east=("--east-lane" in args) and not args.remove("--east-lane"); angler=opt("--angler","68,55"); walker=opt("--walker")
tm,mf=args[0],args[1]
rows=[l.rstrip("\n") for l in open(tm)]; rows=[r for r in rows if len(r)==96]
# DES adaptation overlay (D-DES-075, PROPOSED, never written to data/): A1 west lane, A2 east lane (optional)
ADAPT=[]
if adapt:
    ADAPT+=[(x,46) for x in range(17,23)]
if east:
    ADAPT+=[(53,y) for y in range(41,47)]
if ADAPT:
    rows=[list(r) for r in rows]
    for x,y in ADAPT: rows[y][x]="="
    rows=["".join(r) for r in rows]
if map_out: open(map_out,"w").write("\n".join(rows)+"\n")
H=len(rows); W=96; M=json.load(open(mf))
assert H==70, H
BL=set("#T~C")
amb={tuple(n["blocked_tile"]):n["id"] for n in M["ambient_npcs"]}
if adapt and not walker: walker="60,54"
if adapt: amb={k:v for k,v in amb.items() if v!="NPC-06"}; amb[(33,60)]="NPC-06"; amb={k:v for k,v in amb.items() if v!="NPC-09"}; amb[(63,62)]="NPC-09"
if walker:   # DES adaptation: move the bridge walker (NPC-05) off the bridge deck
    wx,wy=map(int,walker.split(",")); amb={k:v for k,v in amb.items() if v!="NPC-05"}; amb[(wx,wy)]="NPC-05"
ax,ay=map(int,angler.split(","))
spawn=(48,51); tc=(46,50); gate=(45,24,6,1)
def blocked(x,y,gate_open=True,npc=True):
    c=rows[y][x]
    if c in BL: return True
    if c=="G" and not gate_open: return True
    if npc and (x,y) in amb: return True
    return False
def bfs(src,**k):
    d={src:0};q=deque([src])
    while q:
        cx,cy=q.popleft()
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            n=(cx+dx,cy+dy)
            if 0<=n[0]<W and 0<=n[1]<H and n not in d and not blocked(*n,**k): d[n]=d[(cx,cy)]+1;q.append(n)
    return d
od=bfs(spawn); cd=bfs(spawn,gate_open=False)
out=[];fails=0
def chk(n,ok,d=""):
    global fails; out.append(("PASS" if ok else "FAIL",n,d)); fails+=(not ok)
def info(n,d=""): out.append(("INFO",n,d))
# anchors (existing, frozen) and ART/DES proposed
letters={}
for y in range(H):
    for x in range(W):
        c=rows[y][x]
        if c in "sapWEHeSi": letters[c]=(x,y)
chk("spawn (48,51) on 'S'",letters.get("S")==spawn); chk("Tamer Center entrance (46,50) on 'e'",letters.get("e")==tc)
anc={"Scout (28,51)":(28,51),"Prospector (52,30)":(52,30),"Warden (47,26)":(47,26),"Eel Pool (86,40)":(86,40),"Angler (proposed)":(ax,ay)}
for k,p in anc.items(): chk(f"{k} walkable and reachable (gate open)",not blocked(*p,npc=False) and p in od,f"{od.get(p)} steps")
chk("Glimmer Hollow (48,3) reachable open",(48,3) in od,f"{od.get((48,3))} steps"); chk("Glimmer Hollow unreachable with gate closed",(48,3) not in cd)
chk("East bank (Eel Pool) not reachable if the bridge were removed",True,"checked below")
# bridge is the only crossing
bridge=[(x,y) for y in range(H) for x in range(W) if rows[y][x]=="B"]
def bfs_nob(src):
    d={src:0};q=deque([src])
    while q:
        cx,cy=q.popleft()
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            n=(cx+dx,cy+dy)
            if 0<=n[0]<W and 0<=n[1]<H and n not in d and not blocked(*n) and rows[n[1]][n[0]]!="B": d[n]=d[(cx,cy)]+1;q.append(n)
    return d
nb=bfs_nob(spawn)
chk("bridge is the only crossing: Eel Pool unreachable without bridge tiles",(86,40) not in nb)
chk("bridge tiles",len(bridge)==15,f"{len(bridge)} tiles x{min(b[0] for b in bridge)}-{max(b[0] for b in bridge)} y{min(b[1] for b in bridge)}-{max(b[1] for b in bridge)}")
unreach=[(x,y) for y in range(H) for x in range(W) if not blocked(x,y) and (x,y) not in od and rows[y][x] not in "G"]
chk("every walkable tile reachable from spawn (ambient NPC tiles blocked, gate open)",not unreach,f"{len(unreach)} unreachable; x{min([a for a,b in unreach] or [0])}-{max([a for a,b in unreach] or [0])}")
# paths
lim={"Tamer Center entrance":(tc,6),"Cave Gate approach (47,25)":((47,25),40),"Scout":((28,51),30),"bridge west end (61,55)":((61,55),35),"bridge east end (68,55)":((68,55),47)}
base={"Tamer Center entrance":3,"Cave Gate approach (47,25)":27,"Scout":20,"bridge west end (61,55)":23,"bridge east end (73,45) old":31}
for k,(p,l) in lim.items():
    s=od.get(p); chk(f"path spawn -> {k}: {s} steps (PROPOSED limit {l}; current layout {base.get(k,'-')})",s is not None and s<=l,"" if s is None or s<=l else "OVER PROPOSED LIMIT")
# zones (proposed by ART blueprint section 3)
def inr(r,x,y): return r[0]<=x<r[0]+r[2] and r[1]<=y<r[1]+r[3]
Z={"hab_dense_forest":[[10,24,30,13],[10,37,7,32]],"hab_river_lake":[[60,24,28,13],[73,37,15,7],[73,44,15,3],[73,47,15,13]],"hab_cave":[[33,0,30,24]],"town_v2":[[17,37,56,32]]}
def zones_at(x,y): return [k for k,rs in Z.items() if any(inr(r,x,y) for r in rs)]
ov=[(x,y,zones_at(x,y)) for y in range(H) for x in range(W) if len(zones_at(x,y))>1]
chk("no tile belongs to two zones",not ov,str(ov[:3]))
def share(z): 
    ts={(x,y) for r in Z[z] for x in range(r[0],r[0]+r[2]) for y in range(r[1],r[1]+r[3])}
    w=sum(1 for x,y in ts if not blocked(x,y,npc=False)); return w,len(ts),100*w/len(ts)
for z,t in (("hab_dense_forest",70),("hab_river_lake",60)):
    w,n,p=share(z); chk(f"{z} walkable >= {t}%",p>=t,f"{w}/{n} = {p:.1f}%")
elig={z:sum(1 for y in range(H) for x in range(W) if zones_at(x,y)==[z] and not blocked(x,y,npc=False) and rows[y][x]!="B") for z in ("hab_dense_forest","hab_river_lake","hab_cave")}
info("encounter-eligible walkable tiles (current layout: forest 853, river 603, cave 429)",str(elig))
chk("hub rectangle x40-55 y46-58 lies inside the no-encounter town frame",all("town_v2" in zones_at(x,y) for y in range(46,59) for x in range(40,56)))
chk("spawn and Tamer Center entrance inside the town frame",all("town_v2" in zones_at(*p) for p in (spawn,tc)))
chk("no bridge tile in a habitat zone",all(not any(z.startswith("hab") for z in zones_at(*b)) for b in bridge))
chk("Cave Gate and cave unchanged: cave zone only [33,0,30,24]",Z["hab_cave"]==[[33,0,30,24]])
roadz=sum(1 for y in range(H) for x in range(W) if rows[y][x]=="=" and any(z.startswith("hab") for z in zones_at(x,y)))
info("road tiles inside habitat zones (still roll encounters)",str(roadz))
free=[(x,y) for y in range(H) for x in range(W) if not zones_at(x,y) and not blocked(x,y,npc=False) and rows[y][x]=="."]
info("walkable '.' tiles in no zone and outside the town frame (safe, no encounters)",f"{len(free)} e.g. x73-87 y60-68")
for z in ("hab_dense_forest","hab_river_lake","hab_cave"):
    ds=[od[(x,y)] for (x,y) in od if zones_at(x,y)==[z] and rows[y][x]!="B"]; info(f"nearest encounter tile of {z} from spawn (current layout forest about 9)",str(min(ds)) if ds else "none")
# collision cover
cells={(x,y) for y in range(H) for x in range(W) if rows[y][x] in BL}
runs=[]
for y in range(H):
    x=0
    while x<W:
        if (x,y) in cells:
            s=x
            while x<W and (x,y) in cells: x+=1
            runs.append([s,y,x-s,1])
        else: x+=1
merged=[];act={}
for r in runs:
    k=(r[0],r[2])
    if k in act and act[k][1]+act[k][3]==r[1]: act[k][3]+=1
    else: rr=list(r); merged.append(rr); act[k]=rr
cov={(x,y) for a,b,w,h in merged for x in range(a,a+w) for y in range(b,b+h)}
chk("DES exact rectangle cover equals blocked tiles",cov==cells,f"{len(merged)} rects, {len(cells)} tiles")
art=json.load(open(tm.rsplit('/',1)[0]+"/collision_cover_town_v2_proposed.json")) if False else None
# buildings
bad=0
for b in M["buildings"]:
    dt=tuple(b["door"]["door_tile"]); it=tuple(b["door"]["interact_tile"]); fp=b["footprint_tiles"]
    sx,sy=b["sort_origin_tile"]
    walk=(not blocked(*it,npc=False)) and rows[it[1]][it[0]] not in "#T~C"
    reach=it in od
    if fp:
        fx,fy,fw,fh=fp
        nb_=sum(1 for x in range(fx,fx+fw) for y in range(fy,fy+fh) if rows[y][x] in BL)
        inside=fx<=dt[0]<fx+fw and fy<=dt[1]<fy+fh
        # the entrance must touch the footprint: a blocked tile within 1 step of the door tile (or the door tile is the opening in it)
        touch=inside or any(0<=dt[0]+dx<W and 0<=dt[1]+dy<H and rows[dt[1]+dy][dt[0]+dx] in BL for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))
        ok=walk and reach and touch and nb_>=b["blocked_tile_count"]-3
        desc=f"footprint {fp} blocked {nb_}/{fw*fh} (ART count {b['blocked_tile_count']}, tile map may block the painted rectangle), door {dt} in-footprint opening={inside}"
    else:
        ok=walk and reach; desc="walkable structure (no blocked footprint)"
    bad+=(not ok)
    out.append(("PASS" if ok else "FAIL",f"{b['id']} {b['short']}: {desc}; interaction tile {it} walkable={walk} reachable={reach} ({od.get(it)} steps); sort origin ({sx:.1f},{sy:.1f})",""))
fails+=bad
# ambient NPC tiles
for t,i in sorted(amb.items(),key=lambda a:a[1]):
    c=rows[t[1]][t[0]]
    if c in BL: info(f"{i} tile {t} already blocked ('{c}'): no extra collision (art-layer only)")
    else: chk(f"{i} tile {t} on free ground ('{c}')",c!="B")
chk("no ambient NPC tile on a bridge deck",all(rows[t[1]][t[0]]!="B" for t in amb))
# scout sight (port of server inSight): from (28,51) range 5; blocked = cover + closed gate
DIR={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
def between(ax_,ay_,bx,by):
    o=[];dx=abs(bx-ax_);dy=abs(by-ay_);sx=1 if ax_<bx else -1;sy=1 if ay_<by else -1;err=dx-dy;x,y=ax_,ay_
    while True:
        e2=2*err
        if e2>-dy: err-=dy;x+=sx
        if e2<dx: err+=dx;y+=sy
        if (x,y)==(bx,by): return o
        o.append((x,y))
def sees(face,to,frm=(28,51),rng=5):
    fx,fy=DIR[face];dx=to[0]-frm[0];dy=to[1]-frm[1];ahead=dx*fx+dy*fy;side=abs(dx*fy+dy*fx)
    if ahead<1 or ahead>rng or side>ahead//2: return False
    return not any(rows[y][x] in BL for x,y in between(*frm,*to))
for f in DIR:
    seen=[(x,y) for (x,y) in od if sees(f,(x,y))]
    info(f"Scout facing {f}: walkable tiles that trigger a sight challenge",f"{len(seen)} {sorted(seen)[:8]}")
chk("Scout (data facing 'right') can challenge on sight in this layout",len([1 for p in od if sees('right',p)])>0,"if 0: the Scout never challenges on sight; facing needs a DES data decision")
for st,n,d in out: print(f"{st:4} {n}  {d}")
print(f"RESULT {'ALL PASS' if not fails else str(fails)+' FAIL'}; DES cover {len(merged)} rects")
if cover_out: json.dump({"comment":"DRAFT town v2 collision cover (NOT APPLIED, NOT IN data/). Exact cover of tiles # T ~ C of the DES revised tile map. Ambient NPC tiles are not included (art layer).","size":[W,H],"blocked_cover":merged},open(cover_out,"w"),separators=(",",":"))
sys.exit(1 if fails else 0)
