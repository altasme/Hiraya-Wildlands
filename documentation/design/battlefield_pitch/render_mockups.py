#!/usr/bin/env python3
"""DES model renderings (NOT client screenshots): before/after layout for chosen Back/Mid/Front species triples.
Run: python3 -I render_mockups.py --assets <repo>/client/assets/beasts --out mockups"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_model as pm, pitch_requirements as pr

TRIPLES = {"A_L_front_mid": ("beast_ph_04", "beast_ph_08", "beast_ph_07"),   # Sailback back, Stinkbloom mid, Glimmerbat front
           "B_hardest": ("beast_ph_08", "beast_ph_06", "beast_ph_07"),        # Stinkbloom back, Scalewall mid, Glimmerbat front
           "C_widest": ("beast_ph_02", "beast_ph_06", "beast_ph_04")}         # Mudhorn back, Scalewall mid, Sailback front
NAMES = {f"beast_ph_0{i}": n for i, n in enumerate(["Sprigdeer", "Mudhorn", "Hoodfang", "Sailback", "Sparkeel", "Scalewall", "Glimmerbat", "Stinkbloom"], 1)}

def font(n):
    try: return ImageFont.load_default(size=n)
    except TypeError: return ImageFont.load_default()

def draw_layout(assets, st, combo, cols, grounds, anchor, sw, title):
    w, h, L = int(st["w"]), st["h"], st["L"]
    H = int(h + 70)
    img = Image.new("RGBA", (w, H), (32, 38, 44, 255)); dr = ImageDraw.Draw(img)
    dr.line([(w // 2, 0), (w // 2, H)], fill=(70, 78, 86, 255), width=1)
    f = font(int(L * 0.8)); below = 28 + 2 * L
    for side in ("player", "enemy"):
        for sp, row in zip(combo, ("back", "mid", "front")):
            s = pm.ROW_SCALE[row]
            im = Image.open(f"{assets}/{sp}/{sp}__battler.png").convert("RGBA")
            nw, nh = round(im.width * s), round(im.height * s); im = im.resize((nw, nh), Image.LANCZOS)
            gx = (0.60 if sp == "beast_ph_07" else None)
            if gx is None:
                import numpy as np
                a = np.array(Image.open(f"{assets}/{sp}/{sp}__battler.png").convert("RGBA"))[:, :, 3] > 8
                rows = np.where(a.any(1))[0]; bot = rows[-1]; low = rows[rows >= bot - max(1, int(0.03 * (bot - rows[0])))]
                gx = float(np.mean([np.where(a[r])[0].mean() for r in low])) / a.shape[1]
            if anchor == "centre": gx = 0.5
            G = grounds[row] * h; yb = G - below - (pm.FLIER_HOVER * s if sp == "beast_ph_07" else 0)
            u = cols[row]
            if side == "player": cx = w / 2 - u; x0 = cx - gx * nw
            else:
                im = ImageOps.mirror(im); cx = w / 2 + u; x0 = cx - (1 - gx) * nw
            img.alpha_composite(im, (int(round(x0)), int(round(yb - nh))))
            d2 = ImageDraw.Draw(img)
            lx = cx - sw / 2
            d2.text((lx, yb + 6), f"{row.capitalize()} · {NAMES[sp]}", fill=(230, 230, 230, 255), font=f)
            d2.rectangle([lx, yb + 6 + L + 2, lx + sw, yb + 6 + L + 20], fill=(130, 130, 134, 255)); d2.rectangle([lx, yb + 6 + L + 2, lx + sw * 0.8, yb + 6 + L + 20], fill=(110, 190, 120, 255))
            d2.text((lx, yb + 6 + L + 22), "HP 82/82  AP 2", fill=(230, 230, 230, 255), font=f)
            d2.rectangle([lx, G + 2, lx + 30, G + 30], outline=(200, 180, 90, 255), width=2)    # first status badge slot
            top = G - (3 * L + 26 + 480 * pm.ROW_SCALE[row]); d2.polygon([(cx - 8, top + 4), (cx + 8, top + 4), (cx, top + 16)], fill=(255, 216, 106, 255)); d2.text((cx + 12, top), "Target", fill=(255, 216, 106, 255), font=f)
    ImageDraw.Draw(img).text((10, 6), title, fill=(255, 255, 255, 255), font=font(24))
    return img

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--assets", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); d = pm.load(a.assets)
    for name, st in pm.STAGES.items():
        sw = pr.LABEL_W[name]; geo = pr.Geo(st)
        for tn, combo in TRIPLES.items():
            cur = pm.CURRENT
            before = draw_layout(a.assets, st, combo, {r: cur["col"][r] * st["w"] for r in cur["col"]}, cur["ground"], "centre", sw, f"BEFORE: current layout, {name}, {tn} (model, not a client screenshot)")
            uf, um, ub = pr.need_party(d, geo, sw, combo)
            note = ""
            lim = st["w"] / 2 - sw / 2
            if ub > lim: ub = lim; note = "  (Back limited by the screen: residual overlap possible)"
            if name == "1640x720": uf, um, ub = 222, 671, 1059; note = "  (fixed envelope 222/671/1059)"
            after = draw_layout(a.assets, st, combo, {"front": uf, "mid": um, "back": ub}, pr.GROUND, "ground", sw, f"AFTER (proposed): ground-x anchors, feet lines .97/.90/.83, front/mid/back = {uf:.0f}/{um:.0f}/{ub:.0f} px{note}")
            out = Image.new("RGBA", (before.width, before.height * 2 + 6), (0, 0, 0, 255)); out.paste(before, (0, 0)); out.paste(after, (0, before.height + 6))
            out.convert("RGB").save(f"{a.out}/before_after_{name}_{tn}.jpg", quality=86)
            print("wrote", f"{a.out}/before_after_{name}_{tn}.jpg", note)
if __name__ == "__main__": main()
