#!/usr/bin/env python3
"""ART-003 placeholder generator (step 1 of 2): writes PNGs and layout.json.

Step 2 is build_rigs.gd (Godot headless), which builds the .tscn rigs from layout.json.
Placeholders only: flat-colour shapes labelled with the ID, correct names, sizes, origins.
Run from the repo root:  python3 client/assets/_placeholder/_build/make_pngs.py
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))  # .../_placeholder
HEIGHT = {"S": 360, "M": 420, "L": 480}  # asset_spec §3, battle height at 1080p
PAD = 4
ATLAS_MAX = 2048

def font(size):
    return ImageFont.load_default(size=size)

# element accent colours: style_guide §5 (PROPOSED)
ELEM = {"flora": "#5FA83A", "terra": "#9A6B3F", "venom": "#8BC34A", "aqua": "#2FA3B8",
        "volt": "#8FC8FF", "mecha": "#8E98A3", "arcane": "#6A4FD0"}
HAB = {"hab_forest": "#4C7A3A", "hab_river": "#3F9AA6", "hab_cave": "#5A5160"}  # style_guide §4

# Part layouts in nominal units (y up from the feet, x to the right; the Beast faces right).
# part: (name, w, h, cx, cy, shape). List order = draw order, back to front.
# Part names and counts follow each DES brief's "Rig part notes" (6-14 parts).
BEASTS = {
 "beast_ph_01": dict(size="S", elem="flora", hab="hab_forest", main="torso", head="head", parts=[
    ("tail_fan", 26, 30, -30, 62, "e"), ("hind_legs", 12, 40, -14, 20, "r"), ("torso", 46, 26, 0, 52, "e"),
    ("front_legs", 12, 40, 14, 20, "r"), ("head", 22, 18, 30, 70, "e"), ("ears", 12, 14, 24, 84, "e"),
    ("crest", 28, 28, 12, 86, "e")]),
 "beast_ph_02": dict(size="M", elem="terra", hab="hab_forest", main="torso", head="head", parts=[
    ("tail", 8, 24, -42, 40, "r"), ("hind_legs", 18, 34, -22, 17, "r"), ("torso", 72, 34, 0, 46, "e"),
    ("shoulder_hump", 34, 24, 12, 68, "e"), ("front_legs", 18, 34, 22, 17, "r"), ("head", 28, 24, 46, 50, "e"),
    ("ears", 10, 8, 38, 64, "e"), ("horns", 26, 16, 48, 70, "e")]),
 "beast_ph_03": dict(size="M", elem="venom", hab="hab_forest", main="mid_body", head="head", parts=[
    ("tail_tip", 14, 16, -10, 8, "e"), ("lower_body", 28, 22, -4, 20, "e"), ("mid_body", 22, 26, 0, 40, "e"),
    ("neck", 14, 26, 4, 60, "r"), ("hood", 36, 22, 8, 76, "e"), ("jaw", 16, 8, 16, 84, "r"), ("head", 20, 14, 14, 92, "e")]),
 "beast_ph_04": dict(size="S", elem="aqua", hab="hab_river", main="torso", head="head", parts=[
    ("tail_tip", 30, 8, -68, 16, "r"), ("tail_base", 30, 12, -40, 22, "r"), ("hind_legs", 12, 22, -16, 11, "r"),
    ("sail", 38, 36, -2, 56, "e"), ("torso", 60, 20, 0, 26, "e"), ("front_legs", 12, 22, 16, 11, "r"),
    ("jaw", 18, 8, 40, 22, "r"), ("head", 24, 18, 38, 32, "e")]),
 "beast_ph_05": dict(size="M", elem="volt", hab="hab_river", main="body_2", head="head", parts=[
    ("tail", 26, 10, -58, 20, "r"), ("body_1", 24, 22, -36, 30, "e"), ("body_2", 24, 22, -14, 52, "e"),
    ("body_3", 24, 22, 14, 52, "e"), ("body_4", 24, 22, 36, 30, "e"), ("dorsal_fin", 32, 14, 0, 68, "e"),
    ("pectoral_fins", 16, 10, 42, 40, "e"), ("jaw", 14, 6, 58, 14, "r"), ("head", 20, 16, 56, 24, "e")]),
 "beast_ph_06": dict(size="M", elem="mecha", hab="hab_cave", main="torso_dome", head="head", parts=[
    ("tail_tip", 24, 10, -64, 12, "r"), ("tail_base", 26, 12, -42, 16, "r"), ("hind_legs", 16, 26, -20, 13, "r"),
    ("torso_dome", 66, 44, 0, 46, "e"), ("plates_back", 26, 30, -16, 58, "e"), ("plates_front", 26, 30, 16, 58, "e"),
    ("front_legs", 16, 26, 20, 13, "r"), ("head", 20, 16, 42, 28, "e")]),
 "beast_ph_07": dict(size="L", elem="arcane", hab="hab_cave", main="torso", head="head", parts=[
    ("wing_upper_l", 44, 20, -34, 74, "e"), ("wing_lower_l", 36, 26, -30, 50, "e"), ("tail_membrane", 26, 14, 0, 36, "e"),
    ("torso", 24, 30, 0, 62, "e"), ("feet", 14, 8, 0, 44, "r"), ("head", 18, 16, 2, 84, "e"), ("ears", 14, 12, -4, 96, "e"),
    ("crystal_crest", 12, 20, 8, 98, "e"), ("wing_upper_r", 44, 20, 34, 74, "e"), ("wing_lower_r", 36, 26, 30, 50, "e")]),
 "beast_ph_08": dict(size="L", elem="flora", hab="hab_forest", main="stalk", head="bloom_front_petals", parts=[
    ("root_legs_back", 22, 24, -10, 12, "r"), ("vine_arm_l", 10, 28, -24, 40, "r"), ("stalk", 16, 40, 0, 52, "r"),
    ("leaf_collar", 34, 12, 0, 32, "e"), ("root_legs_front", 22, 24, 10, 12, "r"), ("vine_arm_r", 10, 28, 24, 40, "r"),
    ("bloom_back_petals", 60, 40, 0, 86, "e"), ("bloom_front_petals", 56, 36, 0, 80, "e"), ("bloom_center", 24, 16, 2, 78, "e")]),
}

def shade(hex_color, f):
    h = hex_color.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return tuple(max(0, min(255, int(c * f))) for c in (r, g, b)) + (255,)

def draw_shape(d, box, shape, fill, outline):
    if shape == "e":
        d.ellipse(box, fill=fill, outline=outline, width=3)
    else:
        d.rounded_rectangle(box, radius=min(12, (box[2]-box[0])//3), fill=fill, outline=outline, width=3)

def layout_for(bid, spec):
    parts = spec["parts"]
    top = max(p[4] + p[2] / 2 for p in parts)  # max(cy + h/2)
    s = HEIGHT[spec["size"]] / top
    out = []
    for i, (name, w, h, cx, cy, shape) in enumerate(parts):
        out.append(dict(name=name, w=max(8, round(w * s)), h=max(8, round(h * s)),
                        x=round(cx * s), y=-round(cy * s), shape=shape, z=i))
    return out, s

def pack(parts):
    """Shelf-pack parts into one atlas with 4 px padding. Returns (atlas_w, atlas_h)."""
    x = y = PAD; row_h = 0; width = 1024
    for p in sorted(range(len(parts)), key=lambda i: -parts[i]["h"]):
        q = parts[p]
        if x + q["w"] + PAD > width:
            x = PAD; y += row_h + PAD; row_h = 0
        q["ax"], q["ay"] = x, y
        x += q["w"] + PAD; row_h = max(row_h, q["h"])
    height = y + row_h + PAD
    assert width <= ATLAS_MAX and height <= ATLAS_MAX
    return width, height

def make_beast(bid, spec, layout_out):
    parts, scale = layout_for(bid, spec)
    aw, ah = pack(parts)
    base = ELEM[spec["elem"]]
    atlas = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
    d = ImageDraw.Draw(atlas)
    for i, q in enumerate(parts):
        box = (q["ax"], q["ay"], q["ax"] + q["w"] - 1, q["ay"] + q["h"] - 1)
        draw_shape(d, box, q["shape"], shade(base, 0.75 + 0.05 * (i % 5)), (20, 20, 20, 255))
        f = font(max(10, min(18, q["h"] // 3)))
        d.text((q["ax"] + q["w"] // 2, q["ay"] + q["h"] // 2), q["name"][:14], fill=(255, 255, 255, 255), font=f, anchor="mm")
    folder = os.path.join(ROOT, "beasts", bid); os.makedirs(folder, exist_ok=True)
    atlas.save(os.path.join(folder, f"{bid}__parts.png"))
    # portrait 512x512 (head and upper body, facing right, transparent)
    pimg = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); pd = ImageDraw.Draw(pimg)
    pd.ellipse((96, 120, 416, 440), fill=shade(base, 0.85), outline=(20, 20, 20, 255), width=6)
    pd.ellipse((300, 190, 380, 270), fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=4)
    pd.text((256, 290), bid, fill=(255, 255, 255, 255), font=font(34), anchor="mm")
    pd.text((256, 340), "PLACEHOLDER portrait", fill=(255, 255, 255, 255), font=font(24), anchor="mm")
    pimg.save(os.path.join(folder, f"{bid}__portrait.png"))
    # card art 512x720: habitat background, subject in the top 512x520 (safe area, asset_spec §4)
    cimg = Image.new("RGBA", (512, 720), shade(HAB[spec["hab"]], 0.9)); cd = ImageDraw.Draw(cimg)
    cd.ellipse((106, 90, 406, 430), fill=shade(base, 0.85), outline=(20, 20, 20, 255), width=6)
    cd.text((256, 250), bid, fill=(255, 255, 255, 255), font=font(34), anchor="mm")
    cd.text((256, 300), "PLACEHOLDER card", fill=(255, 255, 255, 255), font=font(24), anchor="mm")
    cd.text((256, 600), spec["hab"], fill=(255, 255, 255, 255), font=font(22), anchor="mm")
    cimg.save(os.path.join(folder, f"{bid}__card.png"))
    layout_out["beasts"][bid] = dict(size=spec["size"], height=HEIGHT[spec["size"]], main=spec["main"], head=spec["head"],
                                     atlas=f"res://assets/_placeholder/beasts/{bid}/{bid}__parts.png", parts=parts)

TAMER_W, TAMER_H = 56, 112
DIRS = ["down", "up", "left", "right"]

def make_tamer(layout_out):
    skin, cloth, hair = (170, 170, 170, 255), (90, 130, 170, 255), (60, 60, 60, 255)
    for layer in ("body", "outfit", "hair"):
        os.makedirs(os.path.join(ROOT, "tamer", layer), exist_ok=True)
        for dr in DIRS:
            im = Image.new("RGBA", (TAMER_W, TAMER_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            nudge = {"left": -4, "right": 4}.get(dr, 0)
            if layer == "body":
                d.ellipse((16 + nudge, 6, 40 + nudge, 30), fill=skin, outline=(20, 20, 20, 255), width=2)
                d.rounded_rectangle((14, 30, 42, 80), radius=6, fill=skin, outline=(20, 20, 20, 255), width=2)
                d.rectangle((16, 80, 26, 110), fill=skin, outline=(20, 20, 20, 255), width=2)
                d.rectangle((30, 80, 40, 110), fill=skin, outline=(20, 20, 20, 255), width=2)
            elif layer == "outfit":
                d.rounded_rectangle((12, 32, 44, 84), radius=6, fill=cloth, outline=(20, 20, 20, 255), width=2)
                d.text((28, 56), dr[0].upper(), fill=(255, 255, 255, 255), font=font(20), anchor="mm")
            else:
                d.pieslice((14 + nudge, 2, 42 + nudge, 30), 180, 360, fill=hair, outline=(20, 20, 20, 255), width=2)
                if dr == "up": d.ellipse((14, 4, 42, 30), fill=hair)
            im.save(os.path.join(ROOT, "tamer", layer, f"{layer}_ph_a__{dr}.png"))
    layout_out["tamer"] = dict(w=TAMER_W, h=TAMER_H, layers=["body", "outfit", "hair"], dirs=DIRS, layer_id="ph_a")

def make_ground():
    for hab, color in HAB.items():
        folder = os.path.join(ROOT, "world", hab); os.makedirs(folder, exist_ok=True)
        for v, f in (("a", 0.95), ("b", 0.8)):
            im = Image.new("RGBA", (512, 512), shade(color, f)); d = ImageDraw.Draw(im)
            for k in range(0, 512, 64):  # 64 px logic grid; lines sit on the edge so the tile repeats cleanly
                d.line((k, 0, k, 511), fill=(0, 0, 0, 60), width=2); d.line((0, k, 511, k), fill=(0, 0, 0, 60), width=2)
            d.text((256, 256), f"{hab}__ground_{v}", fill=(255, 255, 255, 255), font=font(28), anchor="mm")
            d.text((256, 296), "PLACEHOLDER 512x512 = 8x8 tiles", fill=(255, 255, 255, 255), font=font(18), anchor="mm")
            im.save(os.path.join(folder, f"{hab}__ground_{v}.png"))

def main():
    layout = {"beasts": {}}
    for bid, spec in BEASTS.items():
        make_beast(bid, spec, layout)
    make_tamer(layout); make_ground()
    with open(os.path.join(os.path.dirname(__file__), "layout.json"), "w") as f:
        json.dump(layout, f, indent=1)
    print("ok", len(layout["beasts"]), "beasts")

if __name__ == "__main__":
    sys.exit(main())
