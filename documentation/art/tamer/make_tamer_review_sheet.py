"""Review sheet of the Tamer placeholders that exist today (read-only inputs), plus measurements."""
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KIT = ROOT + "/client/assets/_pipeline/placeholder_kit/tamer"
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
Z = 4; dirs = ["down", "up", "left", "right"]
sh = Image.new("RGB", (1500, 740), (236, 234, 226)); d = ImageDraw.Draw(sh)
d.text((20, 12), "Tamer placeholders that exist today (review for H-ART-0124). Nothing here is final art.", fill=(30, 30, 36), font=font(22))
d.text((20, 50), "A. ART placeholder kit (56 x 112, body + outfit + hair layers, 4 directions) at 4x", fill=(30, 30, 36), font=font(17))
meas = {}
for i, dr in enumerate(dirs):
    im = Image.new("RGBA", (56, 112), (0, 0, 0, 0))
    for layer in ("body", "outfit", "hair"): im.alpha_composite(Image.open(f"{KIT}/{layer}/{layer}_ph_a__{dr}.png").convert("RGBA"))
    bb = im.getbbox(); meas[dr] = {"bbox": bb, "w": bb[2] - bb[0], "h": bb[3] - bb[1]}
    bg = Image.new("RGBA", (56 * Z, 112 * Z), (214, 220, 206, 255)); bg.alpha_composite(im.resize((56 * Z, 112 * Z), Image.NEAREST)); sh.paste(bg.convert("RGB"), (20 + i * (56 * Z + 16), 80)); d.text((20 + i * (56 * Z + 16), 80 + 112 * Z + 4), dr, fill=(30, 30, 36), font=font(15))
x0 = 20 + 4 * (56 * Z + 16) + 20
d.text((x0, 50), "B. What the game build shows today", fill=(30, 30, 36), font=font(17))
shot = Image.open(ROOT + "/documentation/review/web_m2/local_04_world.png").convert("RGB").crop((355, 195, 415, 250)).resize((240, 220), Image.NEAREST); sh.paste(shot, (x0, 80))
d.text((x0, 304), "ENG world view: a green box with the letter T", fill=(30, 30, 36), font=font(14)); d.text((x0, 324), "(world_scene.gd _mark). Not a character.", fill=(30, 30, 36), font=font(14))
d.text((x0, 370), "C. ART world stand-in (H-ART-0122), 96 x 128", fill=(30, 30, 36), font=font(17))
st = Image.open(ROOT + "/client/assets/world/placeholder/world_ph__npc_player.png").convert("RGBA"); bg = Image.new("RGBA", (96 * 2, 128 * 2), (214, 220, 206, 255)); bg.alpha_composite(st.resize((192, 256), Image.LANCZOS)); sh.paste(bg.convert("RGB"), (x0, 400))
d.text((x0, 664), "invented last turn (yellow, purple hair);", fill=(30, 30, 36), font=font(14)); d.text((x0, 684), "NOT the established identity", fill=(30, 30, 36), font=font(14))
d.text((20, 590), "Kit measurements (px, in the 56 x 112 frame): body %dx%d (down), head about 24 px (ellipse 24x24), torso 28x50, legs 30 px, outline 2 px." % (meas["down"]["w"], meas["down"]["h"]), fill=(30, 30, 36), font=font(14))
d.text((20, 614), "Colours: skin (170,170,170) grey, outfit (90,130,170) blue with a white direction letter, hair (60,60,60) dark grey cap. No face, no hands, no feet, no accessories.", fill=(30, 30, 36), font=font(14))
d.text((20, 638), "Frame 56 px = 0.875 tile, 112 px = 1.75 tiles at 64 px/tile. Nominal Redmi 14C (153.7 px/cm, NOT measured): 0.36 cm wide, 0.73 cm tall.", fill=(30, 30, 36), font=font(14))
d.text((20, 662), "Animation today: none. Each direction is one static image; walking is a one-tile jump of a marker.", fill=(30, 30, 36), font=font(14))
d.text((20, 686), "Kit is not referenced by any game scene (only by ART's own build and check scripts).", fill=(30, 30, 36), font=font(14))
sh.save(HERE + "/tamer_placeholder_review_sheet_v1.png", optimize=True); json.dump(meas, open(HERE + "/tamer_placeholder_measurements_v1.json", "w"), indent=1); print(meas)
