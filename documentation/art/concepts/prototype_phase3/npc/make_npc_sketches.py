"""NPC Tamer concept sketches (0 credits): procedural, flat-colour construction drawings.
They test the DES briefs (silhouette hooks, palette direction, layer budget); they are NOT painted art.
Units: 1 unit = 1 px of the 112 px overworld Tamer. y=0 is the ground; x=0 is the foot centre."""
import json, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2

SS = 4
OUT = (20, 20, 24, 255)

class Fig:
    def __init__(self, k, w=140, h=140, ox=70):
        self.k, self.W, self.H, self.ox = k * SS, int(w * k * SS), int(h * k * SS), ox * k * SS
        self.im = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
        self.lw = max(1, int(round(1.1 * self.k)))
    def P(self, x, y): return (self.ox + x * self.k, self.H - 6 * self.k - y * self.k)
    def poly(self, pts, c, o=True): self.d.polygon([self.P(*p) for p in pts], fill=c, outline=OUT if o else None, width=self.lw)
    def ell(self, cx, cy, rx, ry, c, o=True):
        a, b = self.P(cx - rx, cy + ry), self.P(cx + rx, cy - ry); self.d.ellipse([a, b], fill=c, outline=OUT if o else None, width=self.lw)
    def rect(self, x0, y0, x1, y1, c, o=True):
        a, b = self.P(x0, y1), self.P(x1, y0); self.d.rectangle([a, b], fill=c, outline=OUT if o else None, width=self.lw)
    def line(self, p, q, w, c): self.d.line([self.P(*p), self.P(*q)], fill=c, width=max(1, int(w * self.k)))
    def out(self):
        return self.im.resize((self.W // SS, self.H // SS), Image.LANCZOS)

def hexc(s): s = s.lstrip("#"); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)

# ---------- palettes (ART choice; DES gives mood only). PROPOSED ----------
PAL = {
 "scout":     dict(skin="#C98E62", hair="#2B2118", top="#5E9A4B", pants="#9DB066", acc="#E0912B", boot="#5A4430", strap="#8A5A2B", tube="#E2C27A"),
 "angler":    dict(skin="#8A5A3C", hair="#9A9A98", top="#6FA7B8", pants="#D8C79A", acc="#3F7F93", boot="#2F5360", hat="#C9B27A", rod="#5C432B", net="#D8C79A"),
 "prospector":dict(skin="#C9A07A", hair="#CFCFCB", top="#7A5233", pants="#5A4430", acc="#C98B2B", boot="#3A2C20", glove="#3A2C20", pack="#5C3F27", cap="#6B4A2E", tool="#6B4A2E", lamp="#B07A2A"),
 "warden":    dict(skin="#9B6B4A", hair="#2A2A30", coat="#3A4650", mantle="#2B3239", pants="#2B3239", acc="#D5DDE2", boot="#1F2429", staff="#8C8F92", key="#D5DDE2"),
}

def scout(f):
    p = PAL["scout"]; lean = 3
    f.rect(-9, 0, -1, 40, p["pants"]); f.rect(1, 0, 9, 40, p["pants"])                  # legs
    f.rect(-10, 0, -0.5, 7, p["boot"]); f.rect(0.5, 0, 10, 7, p["boot"])
    f.poly([(-11+lean, 40), (11+lean, 40), (12+lean, 82), (-12+lean, 82)], p["top"])     # torso (rolled sleeves: forearms skin)
    f.rect(-17+lean, 52, -11+lean, 72, p["skin"]); f.rect(12+lean, 52, 18+lean, 72, p["skin"])
    f.line((-12+lean, 82), (12+lean, 42), 3, hexc(p["strap"]))                            # satchel strap
    f.rect(-24+lean, 38, -10+lean, 54, hexc(p["strap"]))                                  # satchel
    f.rect(-22+lean, 54, -18+lean, 74, hexc(p["tube"]))                                   # rolled route-map tube (unique accessory)
    f.poly([(-5+lean, 83), (5+lean, 83), (0+lean, 70)], hexc(p["acc"]))                    # neckerchief knot
    f.poly([(2+lean, 78), (9+lean, 74), (14+lean, 62), (7+lean, 70)], hexc(p["acc"]))      # trailing tail
    f.ell(1+lean+2, 96, 13, 14, p["skin"])                                                # head (forward)
    f.poly([(-12+lean+2, 98), (-8+lean+2, 111), (6+lean+2, 112), (14+lean+2, 100), (10+lean+2, 104), (2+lean+2, 100)], hexc(p["hair"]))  # short hair, loose lock
    f.poly([(11+lean+2, 100), (16+lean+2, 92), (12+lean+2, 94)], hexc(p["hair"]))

def angler(f):
    p = PAL["angler"]
    f.rect(-13, 0, -1, 34, p["pants"]); f.rect(1, 0, 13, 34, p["pants"])
    f.rect(-14, 0, -0.5, 14, p["boot"]); f.rect(0.5, 0, 14, 14, p["boot"])
    f.poly([(-17, 34), (17, 34), (19, 86), (-19, 86)], p["top"])                          # long-sleeved shirt
    f.poly([(-17, 38), (-4, 38), (-4, 84), (-18, 84)], hexc(p["acc"])); f.poly([(4, 38), (17, 38), (18, 84), (4, 84)], hexc(p["acc"]))  # layered vest
    f.rect(-24, 50, -17, 76, p["top"]); f.rect(18, 50, 25, 76, p["top"])
    f.ell(-21, 48, 4, 4, p["skin"]); f.ell(22, 48, 4, 4, p["skin"])
    f.ell(-23, 40, 6, 9, hexc(p["net"])); f.line((-23, 49), (-23, 56), 2, hexc(p["rod"]))  # folded landing net at belt (unique accessory)
    f.ell(0, 91, 12.5, 13, p["skin"]); f.poly([(-13, 94), (-12, 84), (-8, 88), (-9, 94)], hexc(p["hair"]))
    f.ell(0, 100, 30, 5, hexc(p["hat"])); f.ell(0, 104, 14, 8, hexc(p["hat"]))             # wide-brimmed hat
    f.line((22, 48), (50, 118), 2.5, hexc(p["rod"])); f.line((50, 118), (56, 112), 1, hexc(p["rod"]))  # long rod on a diagonal

def prospector(f):
    p = PAL["prospector"]
    f.rect(-10, 0, -1, 32, p["pants"]); f.rect(1, 0, 10, 32, p["pants"])
    f.rect(-11, 0, -0.5, 8, p["boot"]); f.rect(0.5, 0, 11, 8, p["boot"])
    f.ell(-12, 66, 15, 19, hexc(p["pack"]))                                               # rounded pack hump
    f.poly([(-13, 32), (13, 32), (15, 74), (-15, 74)], p["top"])                          # jacket
    f.poly([(-9, 32), (9, 32), (9, 56), (-9, 56)], hexc("#B58B5A"))                        # apron
    f.rect(-20, 44, -14, 68, p["top"]); f.rect(14, 44, 20, 68, p["top"])
    f.ell(-17, 42, 4.5, 4.5, hexc(p["glove"])); f.ell(17, 42, 4.5, 4.5, hexc(p["glove"]))
    f.line((18, 40), (30, 104), 2.6, hexc(p["tool"])); f.rect(24, 100, 40, 104, hexc("#6E7176"))   # tool handle past the shoulder + head
    f.rect(12, 33, 20, 45, hexc(p["lamp"])); f.poly([(12, 45), (20, 45), (16, 51)], hexc(p["lamp"])); f.line((16, 51), (16, 55), 1.2, hexc(p["glove"]))  # hooded hand lamp
    f.ell(4, 84, 12.5, 12.5, p["skin"]); f.poly([(-9, 88), (-8, 94), (4, 98), (16, 94), (17, 88), (10, 90), (0, 90)], hexc(p["cap"]))  # head forward + close cap
    f.poly([(-9, 82), (-14, 74), (-6, 78)], hexc(p["hair"]))

def warden(f):
    p = PAL["warden"]
    f.rect(-9, 0, -1, 26, p["pants"]); f.rect(1, 0, 9, 26, p["pants"])
    f.rect(-10, 0, -0.5, 8, p["boot"]); f.rect(0.5, 0, 10, 8, p["boot"])
    f.poly([(-17, 24), (17, 24), (15, 92), (-15, 92)], hexc(p["coat"]))                   # long plain-cut coat
    f.rect(-0.8, 24, 0.8, 92, hexc(p["acc"]), o=False); f.rect(-17, 24, 17, 27, hexc(p["acc"]), o=False)   # one pale accent: front trim + hem
    f.poly([(-26, 80), (26, 80), (22, 94), (-22, 94)], hexc(p["mantle"]))                  # short shoulder mantle
    f.rect(-7, 92, 7, 97, hexc(p["coat"]))                                                # high collar
    f.rect(-24, 52, -17, 82, hexc(p["coat"])); f.rect(17, 52, 24, 82, hexc(p["coat"]))
    f.ell(-20, 50, 4, 4, p["skin"]); f.ell(26, 50, 4, 4, p["skin"])
    f.line((26, 0), (26, 112), 2.2, hexc(p["staff"]))                                      # tall vertical staff
    f.ell(26, 117, 5, 5, hexc(p["key"])); f.ell(26, 117, 2.2, 2.2, (0, 0, 0, 0), o=False); f.rect(24.5, 107, 29.5, 109, hexc(p["key"])); f.rect(27.5, 103, 29.5, 107, hexc(p["key"]))  # plain key-shaped head
    f.ell(0, 105, 12.5, 13.5, p["skin"]); f.poly([(-13, 105), (-11, 117), (0, 120), (11, 117), (13, 105), (9, 110), (-9, 110)], hexc(p["hair"]))
    f.ell(0, 118, 5, 4, hexc(p["hair"]))                                                  # tied-back bun

FIGS = [("Trail Scout", "npc_ph_01", scout), ("River Angler", "npc_ph_02", angler),
        ("Cave Prospector", "npc_ph_03", prospector), ("Gate Warden", "npc_ph_04", warden)]

def render(k):
    ims = []
    for name, id_, fn in FIGS:
        f = Fig(k); fn(f); ims.append(f.out())
    return ims

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def sheet_full():
    k = 4; ims = render(k); W = ims[0].width * 4 + 200; H = ims[0].height + 260
    s = Image.new("RGB", (W, H), (226, 222, 212)); d = ImageDraw.Draw(s)
    notes = {"npc_ph_01": ["lean, forward lean", "neckerchief + satchel strap", "unique: route-map tube", "greens + warm ochre"],
             "npc_ph_02": ["broad, settled", "wide-brim hat + diagonal rod", "unique: folded landing net", "cool blue-teal + sand"],
             "npc_ph_03": ["compact, slightly stooped", "pack hump + tool handle", "unique: hooded hand lamp", "earth brown + amber"],
             "npc_ph_04": ["tallest, upright", "long coat + mantle + vertical staff", "unique: key-headed staff", "slate/charcoal + one pale accent"]}
    for i, ((name, id_, _), im) in enumerate(zip(FIGS, ims)):
        x = 50 + i * (im.width + 33); s.paste(im, (x, 40), im)
        d.line([(x, 40 + im.height - 6 * k), (x + im.width, 40 + im.height - 6 * k)], fill=(160, 150, 140), width=2)
        d.text((x + 10, im.height + 56), f"{name}  ({id_})", fill=(20, 20, 24), font=font(26))
        for j, t in enumerate(notes[id_]): d.text((x + 10, im.height + 96 + 30 * j), t, fill=(60, 60, 66), font=font(20))
    d.text((50, 10), "NPC Tamer concept sketches v1 - flat-colour construction drawings at 4x of the 112 px overworld Tamer. Test of the DES briefs, NOT painted art. PROPOSED.", fill=(20, 20, 24), font=font(20))
    s.save("npc_tamer_sketches_v1.png", optimize=True)

def sil(im, h_px):
    a = np.array(im)[..., 3] > 127
    return a
def silhouette_tests():
    res = {}
    out = Image.new("RGB", (2750, 760), (226, 222, 212)); d = ImageDraw.Draw(out)
    ims1 = render(1.0)   # design is in 1 px units: 112 px class
    sils = [np.array(im)[..., 3] > 127 for im in ims1]
    # crop to common frame (already common: same canvas, foot centre aligned)
    names = [n for n, _, _ in FIGS]
    ious = {}
    for (i, a), (j, b) in itertools.combinations(enumerate(sils), 2):
        ious[f"{names[i]}|{names[j]}"] = round(float((a & b).sum() / (a | b).sum()), 3)
    res["pairwise_silhouette_IoU_at_112px_aligned_at_feet"] = ious
    # hook-region test: bounding box and area share outside the common body column
    res["bbox_w_h_px"] = {n: [int(np.ptp(np.where(s.any(0))[0]) + 1), int(np.ptp(np.where(s.any(1))[0]) + 1)] for n, s in zip(names, sils)}
    # shrink test: at 0.75x, compare via area-resampled masks
    ious75 = {}
    sm = [cv2.resize(s.astype(np.uint8) * 255, None, fx=0.75, fy=0.75, interpolation=cv2.INTER_AREA) > 127 for s in sils]
    for (i, a), (j, b) in itertools.combinations(enumerate(sm), 2):
        ious75[f"{names[i]}|{names[j]}"] = round(float((a & b).sum() / (a | b).sum()), 3)
    res["pairwise_silhouette_IoU_at_84px"] = ious75
    col = 14  # common human body column (|x| <= 14 units about the foot centre, at 1 px per unit)
    ox = int(round(70)); hook = []
    for sg in sils:
        h = sg.copy(); h[:, ox - col:ox + col + 1] = False; hook.append(h)
    res["hook_area_px_outside_body_column"] = {n: int(h.sum()) for n, h in zip(names, hook)}
    hi = {}
    for (i, a), (j, b) in itertools.combinations(enumerate(hook), 2):
        hi[f"{names[i]}|{names[j]}"] = round(float((a & b).sum() / max(1, (a | b).sum())), 3)
    res["pairwise_hook_region_IoU_outside_body_column"] = hi
    # palette: mean Lab of opaque pixels and dominant 3 clusters
    labs = []
    for im in ims1:
        a = np.array(im); m = a[..., 3] > 127
        lab = cv2.cvtColor(np.ascontiguousarray(a[..., :3]).reshape(1, -1, 3), cv2.COLOR_RGB2LAB)[0].astype(float)[m.reshape(-1)]
        labs.append(lab.mean(0))
    dE = {}
    for (i, a), (j, b) in itertools.combinations(enumerate(labs), 2):
        L = np.array([a[0] * 100 / 255, a[1] - 128, a[2] - 128]); M = np.array([b[0] * 100 / 255, b[1] - 128, b[2] - 128])
        dE[f"{names[i]}|{names[j]}"] = round(float(np.linalg.norm(L - M)), 1)
    res["palette_mean_colour_deltaE76"] = dE
    res["note"] = "Procedural construction drawings; IoU tests the hook shapes of the briefs, not final painted art. No adopted threshold exists (DES gives a rule, not a number). Beast pairs at 64 px for comparison: 0.21 to 0.56."
    # review image: colour, silhouette-only, flat palette, for three scales
    y = 10
    for label, sc in [("112 px", 1.0), ("84 px", 0.75), ("168 px", 1.5)]:
        d.text((10, y), label + (" (silhouette only | colour | colour with silhouette removed = palette blocks)"), fill=(20, 20, 24), font=font(16)); y += 24
        x = 20; hmax = 0
        for tag in ("sil", "col", "pal"):
            for im in ims1:
                t = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS); a = np.array(t)
                if tag == "sil": a[..., :3] = 25
                if tag == "pal":
                    lab = np.array(im)[..., :3].reshape(-1, 3)[np.array(im)[..., 3].reshape(-1) > 127].mean(0)
                    a = np.zeros((int(110 * sc), int(110 * sc), 4), np.uint8); a[..., :3] = lab.astype(np.uint8); a[..., 3] = 255
                    t = Image.fromarray(a)
                    out.paste(t.convert("RGB"), (x, y)); x += t.width + 10; hmax = max(hmax, t.height); continue
                t = Image.fromarray(a); out.paste(t, (x, y), t); x += t.width + 10; hmax = max(hmax, t.height)
            x += 30
        y += hmax + 12
    out = out.crop((0, 0, 2750, min(y + 5, 760))); out.save("npc_silhouette_test_v1.png", optimize=True)
    json.dump(res, open("npc_silhouette_test_v1.json", "w"), indent=1)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    sheet_full(); silhouette_tests()
