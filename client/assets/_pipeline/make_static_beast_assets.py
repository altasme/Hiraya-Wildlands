#!/usr/bin/env python3
"""Static-battler pipeline (D-ART-015): approved master -> <id>__battler.png, <id>__portrait.png, <id>__card.png. No slicing, no rig, 0 credits.
Usage: python3 make_static_beast_assets.py <beast_id> <master.png> <height_px> [card_bg.png] [portrait_box x0,y0,x1,y1]"""
import sys, os
from PIL import Image, ImageFilter
import numpy as np
bid, master, H = sys.argv[1], sys.argv[2], int(sys.argv[3])
bg = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
box = tuple(int(v) for v in sys.argv[5].split(",")) if len(sys.argv) > 5 else None
out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "beasts", bid)); os.makedirs(out, exist_ok=True)
im = Image.open(master).convert("RGBA"); bb = im.getbbox(); c = im.crop(bb)
s = H / c.height; b = c.resize((round(c.width * s), H), Image.LANCZOS); pad = 8
bat = Image.new("RGBA", (b.width + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); bat.alpha_composite(b, (pad, pad)); bat.save(os.path.join(out, bid + "__battler.png"))
x0, y0, x1, y1 = box if box else (bb[0], bb[1], bb[2], bb[1] + (bb[2] - bb[0]))
por = im.crop((x0, y0, x1, y1)); side = max(por.size); sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.alpha_composite(por, ((side - por.width) // 2, 0))
pt = sq.resize((512, 512), Image.LANCZOS).convert("RGBA"); al = pt.getchannel("A"); al.paste(0, (0, 0, 512, 4)); al.paste(0, (0, 508, 512, 512)); al.paste(0, (0, 0, 4, 512)); al.paste(0, (508, 0, 512, 512)); pt.putalpha(al); pt.save(os.path.join(out, bid + "__portrait.png"))  # asset_spec §1: 4 px transparent edge
card = Image.new("RGBA", (512, 720), (60, 90, 50, 255))
if bg and os.path.exists(bg):
    g = Image.open(bg).convert("RGBA"); gw, gh = g.size; cw = int(gh * 512 / 720); card = g.crop(((gw - cw) // 2, 0, (gw - cw) // 2 + cw, gh)).resize((512, 720), Image.LANCZOS)
ch = min(470, int(c.height * min(1.0, 460 / c.width) * 460 / c.height)) if False else None
sc = min(470 / c.height, 480 / c.width); cb = c.resize((round(c.width * sc), round(c.height * sc)), Image.LANCZOS)
# soft ground shadow under the creature (composited, not generated)
sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); ax = (512 - cb.width) // 2; ay = 40 + (470 - cb.height) + 10
a = np.zeros((720, 512), np.uint8); a[ay + cb.height - 14: ay + cb.height + 14, ax + cb.width // 8: ax + cb.width * 7 // 8] = 110
shadow = Image.fromarray(a, "L").filter(ImageFilter.GaussianBlur(10)); sh.putalpha(shadow); card.alpha_composite(sh)
card.alpha_composite(cb, (ax, ay)); card.convert("RGBA").save(os.path.join(out, bid + "__card.png"))
print(bid, "battler", bat.size, "portrait 512x512, card 512x720")
