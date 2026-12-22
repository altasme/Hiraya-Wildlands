#!/usr/bin/env python3
"""Phase 2 review (0 credits): per-Beast concept sheets (approved reference vs variants a/b/c), eight-Beast comparison for ART's recommended picks. Approved assets read-only.
Sizing: the approved production files all have silhouette height = size class (S 360 / M 420 / L 480, feet to top, padding excluded); the same rule is used here AND a body-height proxy (measure_body_height.py) is reported beside it because the director asked that tail/decoration must not substitute for body height. Not a ruling."""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from measure_body_height import measure
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
P2 = f"{ROOT}/documentation/art/concepts/beast_direction/phase2"; SC = f"{ROOT}/documentation/art/concepts/beast_direction/scalewall_v3/refined_A_face2.png"
F = ImageFont.load_default(); BG = "#F5F3EA"
NAMES = {1: "Sprigdeer", 2: "Mudhorn", 3: "Hoodfang", 4: "Sailback", 5: "Sparkeel", 6: "Scalewall", 7: "Glimmerbat", 8: "Stinkbloom"}
ELEM = {1: "Flora", 2: "Terra", 3: "Venom", 4: "Aqua", 5: "Volt", 6: "Mecha", 7: "Arcane", 8: "Flora"}
CLS = {1: 360, 4: 360, 2: 420, 3: 420, 5: 420, 6: 420, 7: 480, 8: 480}
PICK = {1: "a", 2: "a", 3: "expr", 4: "expr", 5: "expr", 7: "expr", 8: "a"}   # DIRECTOR SELECTIONS (concept direction, not production approval); 04 restored to Variant A as reviewed (a + expression pass), H-ART-0100
def crop(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
def appr(i): return crop(Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA"))
def var(i, v): return crop(Image.open(f"{P2}/beast_ph_0{i}/cut_{v}.png").convert("RGBA"))
def fit(im, h): return im.resize((max(1, round(im.width*h/im.height)), h), Image.LANCZOS)
def at64(im): s = 64/max(im.size); return im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), Image.LANCZOS)
def n64(im):
    m = np.array(at64(im).getchannel("A")) > 100; c = np.zeros((64, 64), bool); oy, ox = (64-m.shape[0])//2, (64-m.shape[1])//2; c[oy:oy+m.shape[0], ox:ox+m.shape[1]] = m; return c
def g64(im):
    s = at64(im); g = np.array(s.convert("L"), float); a = np.array(s.getchannel("A")) > 100; c = np.full((64, 64), 128.0); oy, ox = (64-g.shape[0])//2, (64-g.shape[1])//2; c[oy:oy+g.shape[0], ox:ox+g.shape[1]] = np.where(a, g, 128.0); return c
def iou(A, B): return float((A & B).sum()/max(1, (A | B).sum()))
sca = crop(Image.open(SC).convert("RGBA")); base = {i: (sca if i == 6 else appr(i)) for i in range(1, 9)}
res = {}
def metrics(i, im):
    o = {j: base[j] for j in range(1, 9) if j != i}; n = n64(im); g = g64(im)
    sil = {NAMES[j]: round(iou(n, n64(x)), 3) for j, x in o.items()}; val = {NAMES[j]: round(float(np.abs(g-g64(x)).mean()), 1) for j, x in o.items()}
    m = measure(im); return dict(max_silhouette_overlap=max(sil.values()), most_similar=max(sil, key=sil.get), min_value_diff=min(val.values()), most_similar_value=min(val, key=val.get), aspect_w_over_h=round(im.width/im.height, 2), body_h_share_proxy=m["body_share"], body_area_share_proxy=m["body_area_share"])
def tile(im, size=140, mode="c"):
    s = at64(im); t = Image.new("RGBA", (64, 64)); t.paste(s, ((64-s.width)//2, (64-s.height)//2), s); big = t.resize((128, 128), Image.NEAREST)
    box = Image.new("RGBA", (size, size), {"c": "#CFD8CB", "s": "white", "g": "#808080", "d": "#2B3A3C"}[mode])
    if mode == "s": box.paste(Image.new("RGBA", big.size, "black"), (6, 6), big.getchannel("A").point(lambda v: 255 if v > 100 else 0))
    else:
        box.alpha_composite(big, (6, 6))
        if mode == "g": box = box.convert("L").convert("RGBA")
    return box.convert("RGB")
# ---- per-Beast sheets ----
for i in (1, 2, 3, 4, 5, 7, 8):
    VS = [v for v in ["a", "b", "c", "expr"] if os.path.exists(f"{P2}/beast_ph_0{i}/cut_{v}.png")]
    cols = [("Approved (unchanged)", base[i])] + [(("Concept " + v if v != "expr" else "a + expression pass") + (" (DIRECTOR SELECTION)" if PICK[i] == v else ""), var(i, v)) for v in VS]
    res[f"beast_ph_0{i}"] = {"approved": metrics(i, base[i])}
    for v in VS: res[f"beast_ph_0{i}"][v] = metrics(i, var(i, v))
    H = 400; sc = [(n, fit(im, H)) for n, im in cols]; W = sum(s.width for _, s in sc) + 30*(len(sc)+1); sh = Image.new("RGB", (W, H+30+140*4+110), BG); d = ImageDraw.Draw(sh)
    d.text((10, 6), f"{NAMES[i]} ({ELEM[i]}) beast_ph_0{i}: concepts only, not production. Same silhouette height for each column. Element is carried by the UI cue; body hue is not the identity.", fill="black", font=F)
    x = 30
    for k, (n, s) in enumerate(sc):
        sh.paste(s, (x, 30), s); d.text((x, 30+H+4), n, fill="black", font=F); mm = res[f"beast_ph_0{i}"][(["approved"] + VS)[k]]
        d.text((x, 30+H+16), f"64 px max overlap {mm['max_silhouette_overlap']} ({mm['most_similar']})  aspect {mm['aspect_w_over_h']}", fill="black", font=F); d.text((x, 30+H+28), f"body proxy {mm['body_h_share_proxy']} of height", fill="black", font=F)
        for r, mode in enumerate("scgd"): sh.paste(tile(cols[k][1], 140, mode), (x, 30+H+44+r*140)) if False else None
        x += s.width + 30
    # 64 px strips below, one tile per column
    for r, mode in enumerate("scg"):
        x = 30
        for k, (n, s) in enumerate(sc): sh.paste(tile(cols[k][1], 140, mode), (x, 30+H+44+r*142)); x += s.width + 30
    sh.save(f"{HERE}/phase2_beast_ph_0{i}_concepts_v1.png")
# ---- eight-Beast comparisons for the picks ----
def eight(sel, label, path_full, path64):
    ims = {j: (base[j] if j not in PICK else (var(j, PICK[j]) if sel else base[j])) for j in range(1, 9)}
    sc = [fit(ims[j], CLS[j]) for j in range(1, 9)]; W = max(sum(s.width for s in sc[:4]), sum(s.width for s in sc[4:])) + 100; sh = Image.new("RGB", (W, 1100), BG); d = ImageDraw.Draw(sh)
    d.text((10, 6), f"{label}. Silhouette height = size class (S 360 / M 420 / L 480), the rule the approved files use; body proxy reported in the notes. Concepts, not production.", fill="black", font=F)
    for row, grp in enumerate((range(1, 5), range(5, 9))):
        x = 20
        for j in grp: s = sc[j-1]; sh.paste(s, (x, 30+row*540+500-s.height), s); d.text((x, 30+row*540+506), f"{NAMES[j]} ({ELEM[j]})", fill="black", font=F); x += s.width + 20
    sh.save(path_full)
    sh2 = Image.new("RGB", (30+8*150, 40+5*150), BG); d = ImageDraw.Draw(sh2); d.text((10, 6), f"{label}: 64 px (2x). Rows: colour, silhouette, greyscale, dark, and element chip is UI-owned (not drawn).", fill="black", font=F)
    for r, mode in enumerate("scgd"):
        for k in range(8):
            sh2.paste(tile(ims[k+1], 140, mode), (15+k*150, 30+r*150))
            if r == 0: d.text((15+k*150, 18), NAMES[k+1], fill="black", font=F)
    sh2.save(path64)
eight(True, "Eight Beasts, DIRECTOR SELECTIONS + Scalewall Candidate A Face 2", f"{HERE}/phase2_eight_beasts_redesign_fullsize_v1.png", f"{HERE}/phase2_eight_beasts_redesign_64px_v1.png")
eight(False, "Eight Beasts, approved baseline + Scalewall Face 2", f"{HERE}/phase2_eight_beasts_baseline_fullsize_v1.png", f"{HERE}/phase2_eight_beasts_baseline_64px_v1.png")
# redesign-set pair matrix (max pair overlap among the eight picks)
pick = {j: (base[j] if j not in PICK else var(j, PICK[j])) for j in range(1, 9)}; mat = {}
for a in range(1, 9):
    for b in range(a+1, 9): mat[f"{NAMES[a]}-{NAMES[b]}"] = round(iou(n64(pick[a]), n64(pick[b])), 3)
res["redesign_set_pair_overlap_64px"] = dict(sorted(mat.items(), key=lambda kv: -kv[1])[:8]); basemat = {}
for a in range(1, 9):
    for b in range(a+1, 9): basemat[f"{NAMES[a]}-{NAMES[b]}"] = round(iou(n64(base[a]), n64(base[b])), 3)
res["baseline_set_pair_overlap_64px_top8"] = dict(sorted(basemat.items(), key=lambda kv: -kv[1])[:8])
res["selected_variants"] = {NAMES[k]: v for k, v in PICK.items()}
full = {}
for a in range(1, 9):
    for b in range(1, 9):
        if a != b: full[f"{NAMES[a]}|{NAMES[b]}"] = round(iou(n64(pick[a]), n64(pick[b])), 3)
res["selected_set_sailback_vs_all_64px"] = {NAMES[b]: full[f"Sailback|{NAMES[b]}"] for b in range(1, 9) if b != 4}
res["selected_set_all_pairs_64px_sorted"] = dict(sorted({k: v for k, v in full.items() if k.split("|")[0] < k.split("|")[1]}.items(), key=lambda kv: -kv[1]))
os.makedirs(f"{P2}/selected", exist_ok=True)
for k, v in PICK.items(): var(k, v).save(f"{P2}/selected/beast_ph_0{k}__concept_selected_{v}.png")
sca.save(f"{P2}/selected/beast_ph_06__concept_selected_candidateA_face2.png")
json.dump(res, open(f"{HERE}/phase2_metrics_v1.json", "w"), indent=1)
for k, v in res.items():
    if k.startswith("beast"): print(k, {x: (y["max_silhouette_overlap"], y["most_similar"], y["aspect_w_over_h"], y["body_h_share_proxy"]) for x, y in v.items()})
print(res["redesign_set_pair_overlap_64px"]); print(res["selected_set_sailback_vs_all_64px"])
