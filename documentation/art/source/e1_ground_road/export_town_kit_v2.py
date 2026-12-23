"""ART zero-credit kit export (H-ART-0178): ground decal sprites, lamp shadow, Tamer Center sign layer -> client/assets/world/town/. Offline."""
import sys, os; sys.path.insert(0, "../../placement"); sys.path.insert(0, "../../masterplan")
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
import compose_e1 as C
OUT = os.path.abspath("../../../../client/assets/world/town"); os.makedirs(OUT + "/decals", exist_ok=True)
def fit(im, m=96):
    im = im.convert("RGBA"); s = m/max(im.size)
    if s < 1: im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    p = Image.new("RGBA", (im.width+8, im.height+8), (0, 0, 0, 0)); p.alpha_composite(im, (4, 4)); return p
groups = [("flower", C.DA[0:5]), ("clover", C.DA[5:9]), ("tuft", C.DA[9:]), ("stone", C.DB[0:8]), ("leaf", C.DB[8:14]), ("twig", C.DB[14:18]), ("moss", C.DB[18:]), ("kerbtuft", C.KT)]
n = 0
for g, ims in groups:
    for i, im in enumerate(ims): fit(im).save(f"{OUT}/decals/town_decal__{g}_{i:02d}.png"); n += 1
print("decals", n)
# lamp shadow (ground decal, drawn under the lamp, light from the upper left): soft ellipse cast to the lower right + contact patch
W, H = 160, 64; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([34, 18, 150, 50], fill=(30, 22, 44, 120)); d.ellipse([22, 24, 70, 48], fill=(30, 22, 44, 90)); im = im.filter(ImageFilter.GaussianBlur(5)); im.save(f"{OUT}/town_lamp__shadow.png")
# Tamer Center sign layer: text engraved into the stone slab above the door (slab face in sprite px x 447-897, y 545-605); same size as the slab crop, offset (447, 545) from the base top-left
SW, SH = 450, 60; f = ImageFont.truetype("DejaVuSerif-Bold.ttf", 40); txt = "TAMER CENTER"
def layer(fill, off, blur=0):
    t = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); dd = ImageDraw.Draw(t); w = dd.textlength(txt, font=f)
    dd.text(((SW-w)/2+off[0], 8+off[1]), txt, font=f, fill=fill); return t.filter(ImageFilter.GaussianBlur(blur)) if blur else t
sign = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sign.alpha_composite(layer((255, 240, 215, 150), (1.5, 1.5), 0.6)); sign.alpha_composite(layer((70, 48, 36, 235), (0, 0), 0.4)); sign.alpha_composite(layer((40, 26, 20, 120), (-1, -1), 0.8))
p = Image.new("RGBA", (SW+8, SH+8), (0, 0, 0, 0)); p.alpha_composite(sign, (4, 4)); p.save(f"{OUT}/town_tamer_center__sign.png")
base = Image.open(f"{OUT}/town_tamer_center__base_graded.png").convert("RGBA"); prev = base.copy(); prev.alpha_composite(p, (447-4, 545-4)); prev.crop((380, 480, 980, 700)).save("/tmp/claude-0/s/831887272466/scratchpad/sign_prev.png")
