"""Review artefacts for the placement system: scale lineup beside the Tamer, sorting test (Tamer in front of / behind props), template gallery with automatic validation."""
import json, math
from PIL import Image, ImageDraw
import place_e1 as E
import placement_lib as P
C = E.C; OUT = E.OUT; f = E.f; TS = E.TS; K = E.K
res = {}
# ---- 1. scale lineup: every prop beside the Tamer on one baseline at gameplay scale ----
names = ["lamp", "bench", "planter", "shrub", "board", "sign", "tree"]; W = 1920; Hh = 700; im = Image.new("RGBA", (W, Hh), (82, 112, 64, 255)); d = ImageDraw.Draw(im); base = 560; x = 90
d.text((10, 6), "SCALE LINEUP at gameplay scale (1 tile = 113 px). Tamer visible height H = 1.9 tiles. Each prop drawn at its documented size; dashed line = Tamer head height.", fill=(255, 255, 255), font=f)
for n in names:
    it = dict(prop=n, x=0, y=0); sp = E.sprite_for(it); tx = x
    if n == "lamp": im.alpha_composite(E.tam, (int(tx-E.tam.width/2), base-E.tam.height)); tx += 190
    im.alpha_composite(sp, (int(tx+(60 if n == "lamp" else 0)-(0.5+P.ANCHOR.get(n, 0))*sp.width), base-sp.height)); w, h = P.visual_size(n, E.ASP[n]); d.text((tx-sp.width/2, base+10), f"{n}: {w:.2f} x {h:.2f} tiles ({h/P.H:.2f} H tall)", fill=(255, 255, 255), font=f)
    d.text((tx-sp.width/2, base+24), f"class={P.PROPS[n]['cls']}  footprint={P.PROPS[n]['foot']}  gap={P.PROPS[n]['gap']}", fill=(255, 255, 200), font=f); x = tx+sp.width/2+ (150 if n != "tree" else 0)+ (90 if n in ("lamp",) else 0)+ (230 if n == "sign" else 0)
d.line([(0, base-int(P.H*TS)), (W, base-int(P.H*TS))], fill=(255, 255, 0), width=1); d.text((W-300, base-int(P.H*TS)-14), "Tamer visible height (1.9 tiles)", fill=(255, 255, 0), font=f)
im.convert("RGB").save(f"{OUT}/e1_v2_scale_lineup.png")
# ---- 2. sorting test: Tamer behind (y smaller) and in front (y larger) of each prop; painter order by anchor y ----
cases = ["lamp", "bench", "board", "sign", "tree"]; S = Image.new("RGBA", (1920, 520), (82, 112, 64, 255)); sd = ImageDraw.Draw(S); sd.text((10, 6), "SORTING TEST: draw order by sorting origin (anchor y). Left Tamer stands BEHIND the prop (feet above its anchor), right Tamer stands IN FRONT (feet below). Expected: behind = partly hidden, in front = fully visible.", fill=(255, 255, 255), font=f)
ok_all = True
for k, n in enumerate(cases):
    ox = 190+k*370; ay = 4.3; it = dict(prop=n, x=0, y=ay, tag="t"); 
    lst = [dict(kind="prop", y=ay, x=0, im=E.sprite_for(it), name=n, fx=P.ANCHOR.get(n, 0.0)), dict(kind="actor", y=ay-0.35, x=-0.5, im=E.tam, name="Tamer behind", fx=0.0), dict(kind="actor", y=ay+0.35, x=0.5, im=E.tam, name="Tamer front", fx=0.0)]
    order = [d_["name"] for d_ in sorted(lst, key=lambda q: (q["y"], q["x"]))]; ok = order.index("Tamer behind") < order.index(n) < order.index("Tamer front"); ok_all &= ok
    E.paint(S, sorted(lst, key=lambda q: (q["y"], q["x"])), ox=ox, oy=60, ts=TS); sd.text((ox-100, 490), f"{n}: order {order} -> {'OK' if ok else 'WRONG'}", fill=(255, 255, 255), font=f)
S.convert("RGB").save(f"{OUT}/e1_v2_sorting_test.png"); res["sorting_order_ok"] = bool(ok_all)
# ---- 3. template gallery (footprints/visuals/clear zones, auto-validated) ----
def ctx_for(routes, entrances=(), landmarks=(), plaza=None):
    def surf(x, y): return "plaza" if plaza and plaza[0] <= x <= plaza[2] and plaza[1] <= y <= plaza[3] else ("route" if any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in routes) else "grass")
    return dict(aspect=E.ASP, view=(0, 0, 14, 9), max_props=14, routes=list(routes), entrances=list(entrances), landmarks=list(landmarks), surface=surf)
def strip(pts, w=0.8):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1-x0, y1-y0)/0.5))
        for k in range(n+1): t = k/n; out.append((x0+(x1-x0)*t-w, y0+(y1-y0)*t-0.4, x0+(x1-x0)*t+w, y0+(y1-y0)*t+0.4))
    return out
PAN = [
 ("plaza_frame", P.plaza_frame((3, 1, 10, 4), "W"), ctx_for([(0, 1, 3, 4)], [(3, 1, 3.7, 4)], [dict(name="medallion", circle=(6.5, 2.5, 1.4), vis=(5.5, 1.5, 7.5, 3.5))], (3, 1, 10, 4))),
 ("intersection_frame", P.intersection_frame(7, 4.5, 1.0, skip=("NE",), sign_corner="SE"), ctx_for([(6, 0, 8, 9), (0, 3.5, 14, 5.5)])),
 ("rest_area", P.rest_area(7, 4.9, 1.6), ctx_for([(0, 5.1, 14, 7)], [], [dict(name="plaza focal", circle=(7, 2.0, 1.4), vis=(6, 1, 8, 3))])),
 ("habitat_entrance", P.habitat_entrance(5.2, 1.6, "W"), ctx_for([(0, 2.4, 9, 3.8)], [(5, 2.0, 7, 3.9)])),
 ("building_entrance", P.building_entrance(7, 3.6, 1.0), ctx_for([(0, 5.5, 14, 7.5)], [(6, 2.0, 8, 4.6)])),
 ("forest_path", P.forest_path([(0.5, 6), (6, 4), (13.5, 5)]), ctx_for(strip([(0.5, 6), (6, 4), (13.5, 5)]))),
 ("point_of_interest", P.point_of_interest(7, 4.0, "board"), ctx_for([(0, 5.4, 14, 7.4)])),
]
G = Image.new("RGB", (1980, 1000), (30, 34, 30)); gd = ImageDraw.Draw(G); P_PX = 34; gal = {}
for n, (name, tmpl, cx) in enumerate(PAN):
    its = [dict(prop=p, x=x, y=y, tag=t) for p, x, y, t in tmpl]; R, F, SZ = P.validate(its, cx); gal[name] = {"props": len(its), "failures": [r["rule"] for r in F]}
    ox, oy = 10+(n % 3)*660, 30+(n//3)*320; gd.rectangle([ox, oy, ox+14*P_PX, oy+9*P_PX], fill=(70, 100, 60))
    for r in cx["routes"]: gd.rectangle([ox+r[0]*P_PX, oy+r[1]*P_PX, ox+r[2]*P_PX, oy+r[3]*P_PX], fill=(150, 130, 100))
    for r in cx["entrances"]: gd.rectangle([ox+r[0]*P_PX, oy+r[1]*P_PX, ox+r[2]*P_PX, oy+r[3]*P_PX], outline=(60, 255, 140), width=2)
    for L in cx["landmarks"]: c = L["circle"]; gd.ellipse([ox+(c[0]-c[2])*P_PX, oy+(c[1]-c[2])*P_PX, ox+(c[0]+c[2])*P_PX, oy+(c[1]+c[2])*P_PX], outline=(255, 230, 60), width=2)
    for i in its:
        v = P.vis_rect(i["prop"], i["x"], i["y"], E.ASP[i["prop"]]); fr = P.foot_rect(i["prop"], i["x"], i["y"]); a = P.apron_rect(i["prop"], i["x"], i["y"])
        gd.rectangle([ox+v[0]*P_PX, oy+v[1]*P_PX, ox+v[2]*P_PX, oy+v[3]*P_PX], outline=(255, 255, 255))
        gd.rectangle([ox+fr[0]*P_PX, oy+fr[1]*P_PX, ox+fr[2]*P_PX, oy+fr[3]*P_PX], fill=(255, 70, 70))
        if a: gd.rectangle([ox+a[0]*P_PX, oy+a[1]*P_PX, ox+a[2]*P_PX, oy+a[3]*P_PX], outline=(255, 160, 40))
        gd.text((ox+i["x"]*P_PX-8, oy+i["y"]*P_PX+2), i["prop"], fill=(255, 255, 255), font=f)
    gd.text((ox, oy-14), f"{name}: {'PASS' if not F else 'FAIL '+str([r['rule'][:2] for r in F])}  ({len(its)} props)", fill=(120, 255, 140) if not F else (255, 100, 100), font=f)
gd.text((10, 8), "PLACEMENT TEMPLATES (synthetic layouts, auto-validated): grey=route, green outline=entrance, yellow ring=focal clear zone, red=footprint, white=visual box, orange=apron", fill=(255, 255, 255), font=f)
G.save(f"{OUT}/e1_v2_placement_template_gallery.png"); res["template_gallery"] = gal
json.dump(res, open(f"{OUT}/e1_v2_review_checks.json", "w"), indent=1); print(json.dumps(res, indent=1))
