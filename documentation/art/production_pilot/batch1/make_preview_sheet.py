#!/usr/bin/env python3
"""Batch 1 preview sheet (battlers on mid-grey, cards and portraits at 50 %)."""
import os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = ImageFont.load_default()
bat = [Image.open(f"beast_ph_0{n}/beast_ph_0{n}__battler_v2.png") for n in range(1, 9)]
W = 1900; sh = Image.new("RGB", (W, 2200), "#F5F3EA"); d = ImageDraw.Draw(sh)
d.text((10, 6), "Batch 1 preview: eight Beasts, production CANDIDATES (battler v2 at class height on mid-grey; card 512x720 and portrait 512 below at ~40 %). Card backgrounds are PLACEHOLDERS. Not imported, not integrated.", fill="black", font=F)
N = ["01 Sprigdeer S360", "02 Mudhorn M420", "03 Hoodfang M420", "04 Sailback S360", "05 Sparkeel M420", "06 Scalewall M420", "07 Glimmerbat L480", "08 Stinkbloom L480"]
x = 10; y = 26; rowh = 0
for i, im in enumerate(bat):
    if x+im.width+10 > W: x = 10; y += rowh+20; rowh = 0
    t = Image.new("RGBA", im.size, (128, 128, 128, 255)); t.alpha_composite(im); sh.paste(t.convert("RGB"), (x, y+14)); d.text((x, y), N[i]+f"  {im.width}x{im.height}", fill="black", font=F); x += im.width+10; rowh = max(rowh, im.height+14)
y += rowh+24
for k in range(8):
    b = f"beast_ph_0{k+1}"; c = Image.open(f"{b}/{b}__card_v2.png").convert("RGB").resize((200, 282)); sh.paste(c, (10+k*236, y))
    p = Image.open(f"{b}/{b}__portrait_v2.png"); t = Image.new("RGBA", (512, 512), "#C9D1C4"); t.alpha_composite(p); sh.paste(t.convert("RGB").resize((200, 200)), (10+k*236, y+290))
sh.crop((0, 0, W, y+500)).save("batch1_preview_sheet_v1.png")
